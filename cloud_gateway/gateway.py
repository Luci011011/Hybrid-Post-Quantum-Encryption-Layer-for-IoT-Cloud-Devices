"""
Cloud Security Gateway Implementation

Handles secure connections from IoT devices with hybrid post-quantum encryption.
"""

import asyncio
import json
import time
import base64
import uuid
from typing import Dict, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import structlog

from aiohttp import web, ClientSession
from aiohttp.web import Request, Response

from crypto import HybridCrypto, HybridKeyExchange, HybridSigner, HybridVerifier

logger = structlog.get_logger(__name__)


@dataclass
class Session:
    """Active session information."""
    session_id: str
    device_id: str
    session_key: bytes
    session_nonce: bytes
    created_at: float
    expires_at: float
    last_activity: float = field(default_factory=time.time)


@dataclass
class Device:
    """Registered device information."""
    device_id: str
    classical_public_key: bytes
    pq_public_key: bytes
    signer_public_key: bytes
    pq_signer_public: bytes
    registered_at: float
    last_seen: float = field(default_factory=time.time)


class SecurityGateway:
    """
    Cloud security gateway for IoT device connections.
    
    Implements hybrid post-quantum encryption and secure handshake.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize security gateway.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.port = self.config.get("port", 8080)
        self.host = self.config.get("host", "0.0.0.0")
        
        # Cryptographic components
        self.crypto = HybridCrypto()
        self.key_exchange = HybridKeyExchange()
        self.signer = HybridSigner(use_rsa=True)  # Use RSA for cloud (more secure)
        self.verifier = HybridVerifier()
        
        # Generate gateway keys
        self._generate_gateway_keys()
        
        # Session and device management
        self.sessions: Dict[str, Session] = {}
        self.devices: Dict[str, Device] = {}
        self.session_timeout = self.config.get("session_timeout", 3600)
        
        # Web application
        self.app = web.Application()
        self._setup_routes()
        
        logger.info("gateway_initialized", host=self.host, port=self.port)
    
    def _generate_gateway_keys(self):
        """Generate gateway cryptographic keys."""
        # Key exchange keys
        self.classical_priv, self.classical_pub = self.key_exchange.generate_classical_keypair()
        self.pq_secret, self.pq_pub = self.key_exchange.generate_pq_keypair()
        
        # Signature keys
        self.signer_priv, self.signer_pub = self.signer.generate_classical_keypair()
        self.pq_signer_secret, self.pq_signer_public = self.signer.generate_pq_keypair()
        
        logger.info("gateway_keys_generated")
    
    def _setup_routes(self):
        """Setup HTTP routes."""
        self.app.router.add_post("/handshake/hello", self.handle_client_hello)
        self.app.router.add_post("/data", self.handle_data)
        self.app.router.add_post("/rotate", self.handle_key_rotation)
        self.app.router.add_get("/health", self.handle_health)
    
    async def handle_client_hello(self, request: Request) -> Response:
        """
        Handle client hello during handshake.
        
        Args:
            request: HTTP request
            
        Returns:
            HTTP response with server hello
        """
        try:
            data = await request.json()
            
            device_id = data["device_id"]
            client_classical_pub = base64.b64decode(data["classical_public_key"])
            client_pq_pub = base64.b64decode(data["pq_public_key"])
            client_signer_pub = base64.b64decode(data["signer_public_key"])
            client_pq_signer_pub = base64.b64decode(data["pq_signer_public"])
            client_classical_sig = base64.b64decode(data["classical_signature"])
            client_pq_sig = base64.b64decode(data["pq_signature"])
            
            # Verify client signature
            hello_message = json.dumps({
                "device_id": device_id,
                "classical_public_key": data["classical_public_key"],
                "pq_public_key": data["pq_public_key"],
                "signer_public_key": data["signer_public_key"],
                "pq_signer_public": data["pq_signer_public"],
                "timestamp": data["timestamp"]
            }, sort_keys=True).encode()
            
            if not self.verifier.verify_hybrid(
                hello_message,
                client_classical_sig,
                client_pq_sig,
                client_signer_pub,
                client_pq_signer_pub,
                use_rsa=False
            ):
                logger.warning("client_signature_verification_failed", device_id=device_id)
                return web.json_response({"error": "Invalid signature"}, status=401)
            
            # Register or update device
            self.devices[device_id] = Device(
                device_id=device_id,
                classical_public_key=client_classical_pub,
                pq_public_key=client_pq_pub,
                signer_public_key=client_signer_pub,
                pq_signer_public=client_pq_signer_pub,
                registered_at=time.time()
            )
            
            # Perform hybrid key exchange
            classical_secret, pq_secret, pq_ciphertext = self.key_exchange.perform_hybrid_key_exchange(
                client_classical_pub,
                client_pq_pub,
                self.key_exchange._classical_private_key
            )
            
            # Derive session key
            session_key, session_nonce = self.crypto.derive_session_key(
                classical_secret,
                pq_secret
            )
            
            # Create session
            session_id = str(uuid.uuid4())
            session = Session(
                session_id=session_id,
                device_id=device_id,
                session_key=session_key,
                session_nonce=session_nonce,
                created_at=time.time(),
                expires_at=time.time() + self.session_timeout
            )
            self.sessions[session_id] = session
            
            # Create server hello
            server_hello = {
                "classical_public_key": base64.b64encode(self.classical_pub).decode(),
                "pq_public_key": base64.b64encode(self.pq_pub).decode(),
                "signer_public_key": base64.b64encode(self.signer_pub).decode(),
                "pq_signer_public": base64.b64encode(self.pq_signer_public).decode(),
                "pq_ciphertext": base64.b64encode(pq_ciphertext).decode(),
                "session_id": session_id,
                "timestamp": int(time.time())
            }
            
            # Sign server hello
            hello_msg = json.dumps({
                "classical_public_key": server_hello["classical_public_key"],
                "pq_public_key": server_hello["pq_public_key"],
                "signer_public_key": server_hello["signer_public_key"],
                "pq_signer_public": server_hello["pq_signer_public"],
                "pq_ciphertext": server_hello["pq_ciphertext"],
                "session_id": server_hello["session_id"],
                "timestamp": server_hello["timestamp"]
            }, sort_keys=True).encode()
            
            classical_sig, pq_sig = self.signer.sign_hybrid(hello_msg, self.pq_signer_secret)
            
            server_hello["classical_signature"] = base64.b64encode(classical_sig).decode()
            server_hello["pq_signature"] = base64.b64encode(pq_sig).decode()
            
            logger.info("handshake_complete", device_id=device_id, session_id=session_id)
            return web.json_response(server_hello)
            
        except Exception as e:
            logger.error("handshake_error", error=str(e))
            return web.json_response({"error": "Handshake failed"}, status=500)
    
    async def handle_data(self, request: Request) -> Response:
        """
        Handle encrypted data from device.
        
        Args:
            request: HTTP request with encrypted data
            
        Returns:
            HTTP response
        """
        try:
            data = await request.json()
            
            session_id = data["session_id"]
            ciphertext = base64.b64decode(data["ciphertext"])
            nonce = base64.b64decode(data["nonce"])
            device_id = data["device_id"]
            
            # Get session
            session = self.sessions.get(session_id)
            if not session:
                return web.json_response({"error": "Invalid session"}, status=401)
            
            if session.device_id != device_id:
                return web.json_response({"error": "Device mismatch"}, status=401)
            
            if time.time() > session.expires_at:
                del self.sessions[session_id]
                return web.json_response({"error": "Session expired"}, status=401)
            
            # Decrypt message
            plaintext = self.crypto.decrypt(
                ciphertext,
                session.session_key,
                nonce
            )
            
            # Update session activity
            session.last_activity = time.time()
            
            # Parse and process data
            message = json.loads(plaintext.decode())
            logger.info("data_received", device_id=device_id, message_type=message.get("sensor"))
            
            # Here you would process the data (store in database, forward to services, etc.)
            
            return web.json_response({"status": "received", "session_id": session_id})
            
        except Exception as e:
            logger.error("data_handling_error", error=str(e))
            return web.json_response({"error": "Data processing failed"}, status=500)
    
    async def handle_key_rotation(self, request: Request) -> Response:
        """
        Handle key rotation request.
        
        Args:
            request: HTTP request
            
        Returns:
            HTTP response
        """
        # Key rotation triggers a new handshake
        # This ensures perfect forward secrecy
        return await self.handle_client_hello(request)
    
    async def handle_health(self, request: Request) -> Response:
        """
        Health check endpoint.
        
        Args:
            request: HTTP request
            
        Returns:
            HTTP response with health status
        """
        return web.json_response({
            "status": "healthy",
            "sessions": len(self.sessions),
            "devices": len(self.devices),
            "timestamp": int(time.time())
        })
    
    def cleanup_expired_sessions(self):
        """Clean up expired sessions."""
        current_time = time.time()
        expired = [
            sid for sid, session in self.sessions.items()
            if current_time > session.expires_at
        ]
        for sid in expired:
            del self.sessions[sid]
        if expired:
            logger.info("sessions_cleaned", count=len(expired))
    
    async def run(self):
        """Run the gateway server."""
        # Setup periodic cleanup
        async def periodic_cleanup():
            while True:
                await asyncio.sleep(60)  # Cleanup every minute
                self.cleanup_expired_sessions()
        
        asyncio.create_task(periodic_cleanup())
        
        runner = web.AppRunner(self.app)
        await runner.setup()
        site = web.TCPSite(runner, self.host, self.port)
        await site.start()
        
        logger.info("gateway_running", host=self.host, port=self.port)
        
        # Keep running
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("gateway_shutting_down")
        finally:
            await runner.cleanup()
            self.key_exchange.cleanup()
            self.signer.cleanup()
            self.verifier.cleanup()


def main():
    """Main entry point for gateway."""
    import argparse
    import yaml
    
    parser = argparse.ArgumentParser(description="Cloud Security Gateway")
    parser.add_argument("--config", help="Configuration file path")
    parser.add_argument("--port", type=int, default=8080, help="Port to listen on")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    
    args = parser.parse_args()
    
    config = {}
    if args.config:
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
    
    config["port"] = args.port
    config["host"] = args.host
    
    gateway = SecurityGateway(config)
    asyncio.run(gateway.run())


if __name__ == "__main__":
    main()

