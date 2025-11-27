# API Reference

## Gateway API

### Base URL
```
http://gateway-host:8080
```

### Endpoints

#### 1. Health Check

**GET** `/health`

Check gateway health status.

**Response:**
```json
{
  "status": "healthy",
  "sessions": 42,
  "devices": 10,
  "timestamp": 1699123456
}
```

---

#### 2. Client Hello (Handshake)

**POST** `/handshake/hello`

Initiate secure handshake with gateway.

**Request Body:**
```json
{
  "device_id": "device-001",
  "classical_public_key": "<base64-encoded-pem>",
  "pq_public_key": "<base64-encoded-bytes>",
  "signer_public_key": "<base64-encoded-pem>",
  "pq_signer_public": "<base64-encoded-bytes>",
  "classical_signature": "<base64-encoded-bytes>",
  "pq_signature": "<base64-encoded-bytes>",
  "timestamp": 1699123456
}
```

**Response:**
```json
{
  "classical_public_key": "<base64-encoded-pem>",
  "pq_public_key": "<base64-encoded-bytes>",
  "signer_public_key": "<base64-encoded-pem>",
  "pq_signer_public": "<base64-encoded-bytes>",
  "pq_ciphertext": "<base64-encoded-bytes>",
  "session_id": "uuid-string",
  "classical_signature": "<base64-encoded-bytes>",
  "pq_signature": "<base64-encoded-bytes>",
  "timestamp": 1699123456
}
```

**Status Codes:**
- `200`: Handshake successful
- `401`: Invalid signature
- `500`: Server error

---

#### 3. Send Data

**POST** `/data`

Send encrypted data to gateway.

**Request Body:**
```json
{
  "session_id": "uuid-string",
  "device_id": "device-001",
  "ciphertext": "<base64-encoded-bytes>",
  "nonce": "<base64-encoded-bytes>"
}
```

**Response:**
```json
{
  "status": "received",
  "session_id": "uuid-string"
}
```

**Status Codes:**
- `200`: Data received successfully
- `401`: Invalid session or expired
- `500`: Processing error

---

#### 4. Key Rotation

**POST** `/rotate`

Request key rotation for perfect forward secrecy.

**Request Body:**
Same as `/handshake/hello`

**Response:**
Same as `/handshake/hello`

---

## IoT Client API

### Python API

#### `IoTClient`

Main client class for IoT devices.

**Initialization:**
```python
from iot_client import IoTClient

client = IoTClient(
    device_id="device-001",
    gateway_url="http://gateway:8080",
    use_mqtt=False,
    mqtt_broker=None,
    mqtt_port=8883
)
```

**Methods:**

##### `generate_device_keys() -> DeviceCredentials`
Generate cryptographic keys for device.

##### `perform_handshake() -> bool`
Perform secure handshake with gateway. Returns `True` if successful.

##### `encrypt_message(message: bytes) -> Dict[str, str]`
Encrypt message using session key.

##### `send_data(data: Dict[str, Any]) -> bool`
Send encrypted data to gateway.

##### `rotate_keys() -> bool`
Rotate session keys for perfect forward secrecy.

##### `cleanup()`
Clean up resources.

---

## Cryptographic API

### `HybridCrypto`

Symmetric encryption using AES-256-GCM.

**Methods:**

##### `derive_session_key(classical_key: bytes, pq_key: bytes, salt: Optional[bytes] = None, info: Optional[bytes] = None) -> Tuple[bytes, bytes]`
Derive session key from hybrid keys.

##### `encrypt(plaintext: bytes, session_key: bytes, nonce: Optional[bytes] = None, associated_data: Optional[bytes] = None) -> Tuple[bytes, bytes]`
Encrypt plaintext using AES-256-GCM.

##### `decrypt(ciphertext: bytes, session_key: bytes, nonce: bytes, associated_data: Optional[bytes] = None) -> bytes`
Decrypt ciphertext using AES-256-GCM.

---

### `HybridKeyExchange`

Hybrid key exchange (ECC + Kyber).

**Methods:**

##### `generate_classical_keypair() -> Tuple[bytes, bytes]`
Generate ECC key pair.

##### `generate_pq_keypair() -> Tuple[bytes, bytes]`
Generate Kyber key pair.

##### `perform_hybrid_key_exchange(peer_classical_pub: bytes, peer_pq_pub: bytes, our_classical_priv: Optional[ec.EllipticCurvePrivateKey] = None) -> Tuple[bytes, bytes, bytes]`
Perform complete hybrid key exchange.

##### `complete_hybrid_key_exchange(peer_classical_pub: bytes, pq_ciphertext: bytes, our_classical_priv: Optional[ec.EllipticCurvePrivateKey] = None, our_pq_secret: Optional[bytes] = None) -> Tuple[bytes, bytes]`
Complete hybrid key exchange (server side).

---

### `HybridSigner` / `HybridVerifier`

Hybrid digital signatures (RSA/ECDSA + Dilithium).

**Methods:**

##### `generate_classical_keypair() -> Tuple[bytes, bytes]`
Generate classical signature key pair.

##### `generate_pq_keypair() -> Tuple[bytes, bytes]`
Generate Dilithium key pair.

##### `sign_hybrid(message: bytes, pq_secret_key: Optional[bytes] = None) -> Tuple[bytes, bytes]`
Create hybrid signature.

##### `verify_hybrid(message: bytes, classical_sig: bytes, pq_sig: bytes, classical_pub: bytes, pq_pub: bytes, use_rsa: bool = True) -> bool`
Verify hybrid signature.

---

## Error Handling

All API methods may raise exceptions:

- `ValueError`: Invalid parameters
- `ConnectionError`: Network errors
- `TimeoutError`: Request timeout
- `AuthenticationError`: Authentication failure

## Rate Limiting

Gateway implements rate limiting:
- Default: 60 requests per minute per device
- Configurable via `config.yaml`

## Security Considerations

1. **TLS**: Use HTTPS in production
2. **Certificates**: Validate certificates
3. **Nonces**: Never reuse nonces
4. **Keys**: Store keys securely (HSM recommended)
5. **Sessions**: Implement session expiry

## Examples

### Complete Workflow

```python
from iot_client import IoTClient
import asyncio

async def main():
    # Initialize client
    client = IoTClient(
        device_id="sensor-001",
        gateway_url="https://gateway.example.com"
    )
    
    # Generate keys
    client.generate_device_keys()
    
    # Perform handshake
    if await client.perform_handshake():
        print("Connected!")
        
        # Send sensor data
        sensor_data = {
            "sensor": "temperature",
            "value": 25.5,
            "timestamp": int(time.time())
        }
        
        if await client.send_data(sensor_data):
            print("Data sent!")
    
    # Cleanup
    client.cleanup()

asyncio.run(main())
```

