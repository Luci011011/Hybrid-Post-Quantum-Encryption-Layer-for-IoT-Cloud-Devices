"""
IoT Client Implementation

Lightweight client for secure communication with cloud gateway.
Supports both REST and MQTT protocols.
"""

import asyncio
import json
import time
import base64
from typing import Optional, Dict, Any
from dataclasses import dataclass
import structlog

import aiohttp
import paho.mqtt.client as mqtt

from crypto import HybridCrypto, HybridKeyExchange, HybridSigner, HybridVerifier

logger = structlog.get_logger(__name__)


@dataclass
class DeviceCredentials:
    """Device credentials and keys."""
    device_id: str
    classical_private_key: bytes
    classical_public_key: bytes
    pq_secret_key: bytes
    pq_public_key: bytes
    signer_private_key: bytes
    signer_public_key: bytes
    pq_signer_secret: bytes
    pq_signer_public: bytes


class IoTClient:
    """
    IoT client for secure communication with cloud gateway.
    
    Implements hybrid post-quantum encryption and secure handshake.
    """
    
    def __init__(
        self,
        device_id: str,
        gateway_url: str,
        use_mqtt: bool = False,
        mqtt_broker: Optional[str] = None,
        mqtt_port: int = 8883
    ):
        """
        Initialize IoT client.
        
        Args:
            device_id: Unique device identifier
            gateway_url: Cloud gateway URL
            use_mqtt: Whether to use MQTT protocol
            mqtt_broker: MQTT broker address
            mqtt_port: MQTT broker port
        """
        self.device_id = device_id
        self.gateway_url = gateway_url.rstrip('/')
        self.use_mqtt = use_mqtt
        self.mqtt_broker = mqtt_broker
        self.mqtt_port = mqtt_port
        
        # Cryptographic components
        self.crypto = HybridCrypto()
        self.key_exchange = HybridKeyExchange()
        self.signer = HybridSigner(use_rsa=False)  # Use ECDSA for IoT (lighter)
        self.verifier = HybridVerifier()
        
        # Device credentials
        self.credentials: Optional[DeviceCredentials] = None
        
        # Session state
        self.session_key: Optional[bytes] = None
        self.session_nonce: Optional[bytes] = None
        self.session_id: Optional[str] = None
        self.session_expiry: Optional[float] = None
        
        # MQTT client
        self.mqtt_client: Optional[mqtt.Client] = None
        
        logger.info("iot_client_initialized", device_id=device_id)
    
    def generate_device_keys(self) -> DeviceCredentials:
        """
        Generate device cryptographic keys.
        
        Returns:
            DeviceCredentials object
        """
        # Generate key exchange keys
        classical_priv, classical_pub = self.key_exchange.generate_classical_keypair()
        pq_secret, pq_pub = self.key_exchange.generate_pq_keypair()
        
        # Generate signature keys
        signer_priv, signer_pub = self.signer.generate_classical_keypair()
        pq_signer_secret, pq_signer_pub = self.signer.generate_pq_keypair()
        
        self.credentials = DeviceCredentials(
            device_id=self.device_id,
            classical_private_key=classical_priv,
            classical_public_key=classical_pub,
            pq_secret_key=pq_secret,
            pq_public_key=pq_pub,
            signer_private_key=signer_priv,
            signer_public_key=signer_pub,
            pq_signer_secret=pq_signer_secret,
            pq_signer_public=pq_signer_pub
        )
        
        logger.info("device_keys_generated")
        return self.credentials
    
    async def perform_handshake(self) -> bool:
        """
        Perform quantum-resistant TLS-like handshake with gateway.
        
        Returns:
            True if handshake successful
        """
        if self.credentials is None:
            self.generate_device_keys()
        
        try:
            # Step 1: Send client hello with public keys
            client_hello = {
                "device_id": self.device_id,
                "classical_public_key": base64.b64encode(
                    self.credentials.classical_public_key
                ).decode(),
                "pq_public_key": base64.b64encode(
                    self.credentials.pq_public_key
                ).decode(),
                "signer_public_key": base64.b64encode(
                    self.credentials.signer_public_key
                ).decode(),
                "pq_signer_public": base64.b64encode(
                    self.credentials.pq_signer_public
                ).decode(),
                "timestamp": int(time.time())
            }
            
            # Sign client hello
            hello_message = json.dumps(client_hello, sort_keys=True).encode()
            classical_sig, pq_sig = self.signer.sign_hybrid(
                hello_message,
                self.credentials.pq_signer_secret
            )
            
            client_hello["classical_signature"] = base64.b64encode(classical_sig).decode()
            client_hello["pq_signature"] = base64.b64encode(pq_sig).decode()
            
            # Send to gateway
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.gateway_url}/handshake/hello",
                    json=client_hello,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status != 200:
                        logger.error("handshake_failed", status=response.status)
                        return False
                    
                    server_hello = await response.json()
            
            # Step 2: Verify server hello and derive session key
            server_pub_classical = base64.b64decode(server_hello["classical_public_key"])
            server_pub_pq = base64.b64decode(server_hello["pq_public_key"])
            server_signer_pub = base64.b64decode(server_hello["signer_public_key"])
            server_pq_signer_pub = base64.b64decode(server_hello["pq_signer_public"])
            
            # Verify server signature
            server_hello_msg = json.dumps({
                "classical_public_key": server_hello["classical_public_key"],
                "pq_public_key": server_hello["pq_public_key"],
                "signer_public_key": server_hello["signer_public_key"],
                "pq_signer_public": server_hello["pq_signer_public"],
                "pq_ciphertext": server_hello["pq_ciphertext"],
                "session_id": server_hello["session_id"],
                "timestamp": server_hello["timestamp"]
            }, sort_keys=True).encode()
            
            server_classical_sig = base64.b64decode(server_hello["classical_signature"])
            server_pq_sig = base64.b64decode(server_hello["pq_signature"])
            
            if not self.verifier.verify_hybrid(
                server_hello_msg,
                server_classical_sig,
                server_pq_sig,
                server_signer_pub,
                server_pq_signer_pub,
                use_rsa=False
            ):
                logger.error("server_signature_verification_failed")
                return False
            
            # Step 3: Perform hybrid key exchange
            pq_ciphertext = base64.b64decode(server_hello["pq_ciphertext"])
            classical_secret, pq_secret = self.key_exchange.complete_hybrid_key_exchange(
                server_pub_classical,
                pq_ciphertext,
                self.key_exchange._classical_private_key,
                self.credentials.pq_secret_key
            )
            
            # Derive session key
            self.session_key, self.session_nonce = self.crypto.derive_session_key(
                classical_secret,
                pq_secret
            )
            
            self.session_id = server_hello["session_id"]
            self.session_expiry = time.time() + 3600  # 1 hour expiry
            
            logger.info("handshake_complete", session_id=self.session_id)
            return True
            
        except Exception as e:
            logger.error("handshake_error", error=str(e))
            return False
    
    def encrypt_message(self, message: bytes) -> Dict[str, str]:
        """
        Encrypt message using session key.
        
        Args:
            message: Plaintext message
            
        Returns:
            Encrypted message dictionary
        """
        if self.session_key is None or self.session_nonce is None:
            raise ValueError("Session not established")
        
        if time.time() > self.session_expiry:
            raise ValueError("Session expired")
        
        ciphertext, nonce = self.crypto.encrypt(
            message,
            self.session_key,
            self.session_nonce
        )
        
        return {
            "session_id": self.session_id,
            "ciphertext": base64.b64encode(ciphertext).decode(),
            "nonce": base64.b64encode(nonce).decode(),
            "device_id": self.device_id
        }
    
    async def send_data(self, data: Dict[str, Any]) -> bool:
        """
        Send encrypted data to gateway.
        
        Args:
            data: Data dictionary to send
            
        Returns:
            True if successful
        """
        if self.session_key is None:
            # Perform handshake if needed
            if not await self.perform_handshake():
                return False
        
        try:
            message = json.dumps(data).encode()
            encrypted = self.encrypt_message(message)
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.gateway_url}/data",
                    json=encrypted,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    return response.status == 200
                    
        except Exception as e:
            logger.error("send_data_error", error=str(e))
            return False
    
    def setup_mqtt(self):
        """Setup MQTT client for secure communication."""
        if not self.use_mqtt:
            return
        
        self.mqtt_client = mqtt.Client(client_id=self.device_id)
        # Configure TLS for MQTT
        self.mqtt_client.tls_set()
        
        def on_connect(client, userdata, flags, rc):
            if rc == 0:
                logger.info("mqtt_connected")
            else:
                logger.error("mqtt_connection_failed", rc=rc)
        
        def on_message(client, userdata, msg):
            logger.info("mqtt_message_received", topic=msg.topic)
            # Handle encrypted message
        
        self.mqtt_client.on_connect = on_connect
        self.mqtt_client.on_message = on_message
        
        if self.mqtt_broker:
            self.mqtt_client.connect(self.mqtt_broker, self.mqtt_port, 60)
            self.mqtt_client.loop_start()
    
    async def rotate_keys(self) -> bool:
        """
        Rotate session keys for perfect forward secrecy.
        
        Returns:
            True if rotation successful
        """
        logger.info("rotating_keys")
        return await self.perform_handshake()
    
    def cleanup(self):
        """Clean up resources."""
        if self.mqtt_client:
            self.mqtt_client.loop_stop()
            self.mqtt_client.disconnect()
        
        self.key_exchange.cleanup()
        self.signer.cleanup()
        self.verifier.cleanup()


def main():
    """Main entry point for IoT client."""
    import argparse
    
    parser = argparse.ArgumentParser(description="IoT Client for Hybrid PQ Encryption")
    parser.add_argument("--device-id", required=True, help="Device ID")
    parser.add_argument("--gateway-url", required=True, help="Gateway URL")
    parser.add_argument("--use-mqtt", action="store_true", help="Use MQTT protocol")
    parser.add_argument("--mqtt-broker", help="MQTT broker address")
    parser.add_argument("--mqtt-port", type=int, default=8883, help="MQTT broker port")
    
    args = parser.parse_args()
    
    client = IoTClient(
        device_id=args.device_id,
        gateway_url=args.gateway_url,
        use_mqtt=args.use_mqtt,
        mqtt_broker=args.mqtt_broker,
        mqtt_port=args.mqtt_port
    )
    
    # Generate keys and perform handshake
    client.generate_device_keys()
    
    async def run():
        if await client.perform_handshake():
            print("Handshake successful!")
            
            # Send test data
            test_data = {
                "sensor": "temperature",
                "value": 25.5,
                "timestamp": int(time.time())
            }
            
            if await client.send_data(test_data):
                print("Data sent successfully!")
        else:
            print("Handshake failed!")
        
        client.cleanup()
    
    asyncio.run(run())


if __name__ == "__main__":
    main()

