# Architecture Documentation

## System Overview

The Hybrid Post-Quantum Encryption Layer provides secure communication between IoT devices and cloud servers using a combination of classical and post-quantum cryptography.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        IoT Device Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   ESP32      │  │ Raspberry Pi │  │  Other IoT   │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                 │                  │                  │
│         └─────────────────┼──────────────────┘                  │
│                           │                                     │
│                  ┌────────▼────────┐                            │
│                  │  IoT Client     │                            │
│                  │  (Lightweight)  │                            │
│                  └────────┬────────┘                            │
└───────────────────────────┼─────────────────────────────────────┘
                            │
                            │ Hybrid PQ Protocol
                            │ (TLS-like Handshake)
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                    Cloud Security Gateway                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Hybrid Key Exchange Engine                   │  │
│  │  • ECC (P-256) + Kyber Key Exchange                      │  │
│  │  • AES-256-GCM Session Encryption                        │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Certificate Management                       │  │
│  │  • Post-Quantum Certificates                             │  │
│  │  • Device Onboarding                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Session Management                           │  │
│  │  • Key Rotation                                          │  │
│  │  • Perfect Forward Secrecy                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │
┌───────────────────────────▼─────────────────────────────────────┐
│                      Cloud Services                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   AWS IoT    │  │ Azure IoT Hub │  │  Custom APIs │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### 1. IoT Client Module

**Location**: `iot_client/`

**Responsibilities**:
- Lightweight cryptographic operations
- Hybrid key exchange initiation
- Secure data transmission
- Session management

**Key Features**:
- Resource-efficient implementation
- Support for ESP32 and Raspberry Pi
- REST and MQTT protocol support

### 2. Cloud Security Gateway

**Location**: `cloud_gateway/`

**Responsibilities**:
- Handle device connections
- Perform hybrid key exchange
- Manage sessions and keys
- Route encrypted data

**Key Features**:
- Scalable architecture
- Session management
- Key rotation
- Mutual authentication

### 3. Cryptographic Module

**Location**: `crypto/`

**Components**:
- `HybridCrypto`: AES-256-GCM encryption
- `HybridKeyExchange`: ECC + Kyber key exchange
- `HybridSigner/Verifier`: RSA/ECDSA + Dilithium signatures

### 4. Certificate Management

**Location**: `certificates/`

**Features**:
- Post-quantum certificate generation
- Device onboarding
- Certificate validation

## Security Flow

### Handshake Protocol

1. **Client Hello**
   - Device sends public keys (classical + PQ)
   - Device signs hello with hybrid signature
   - Gateway verifies signature

2. **Server Hello**
   - Gateway sends public keys
   - Gateway performs key encapsulation
   - Gateway signs hello with hybrid signature
   - Device verifies signature

3. **Key Derivation**
   - Both sides derive classical shared secret (ECDH)
   - Both sides derive PQ shared secret (Kyber)
   - Combine secrets to derive session key (HKDF)
   - Session established

### Data Transmission

1. Device encrypts data with session key (AES-256-GCM)
2. Sends encrypted data to gateway
3. Gateway decrypts and processes
4. Gateway responds (if needed) with encrypted response

### Key Rotation

1. Device requests key rotation
2. New handshake performed
3. Old session invalidated
4. New session established
5. Perfect forward secrecy maintained

## Deployment Architecture

### Docker Deployment

- Gateway container
- IoT client container
- Monitoring stack (Prometheus + Grafana)

### Kubernetes Deployment

- Gateway deployment (3 replicas)
- Load balancer service
- ConfigMaps for configuration
- Secrets for certificates

## Performance Characteristics

- **Handshake Latency**: < 500ms
- **Encryption Overhead**: < 10%
- **Memory Footprint (IoT)**: < 2MB
- **Session Success Rate**: 99.9%+

## Security Guarantees

1. **Quantum Resistance**: Protection against future quantum attacks
2. **Classical Security**: Protection against current attacks
3. **Perfect Forward Secrecy**: Past sessions cannot be decrypted
4. **Mutual Authentication**: Both device and gateway authenticated
5. **Integrity**: All messages authenticated

