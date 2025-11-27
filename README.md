# 🔐 Hybrid Post-Quantum Encryption Layer for IoT & Cloud Devices

[![CI](https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices/actions/workflows/ci.yml/badge.svg)](https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A comprehensive security solution combining classical and post-quantum cryptography to protect IoT-to-cloud communications against both classical and quantum computing attacks.

## 🎯 Overview

This project implements a hybrid encryption layer that combines:
- **Classical Cryptography**: AES-256-GCM, ECC (P-256), RSA-2048
- **Post-Quantum Cryptography**: CRYSTALS-Kyber (key exchange), CRYSTALS-Dilithium (digital signatures)

The system provides quantum-safe communication between IoT devices and cloud servers, ensuring protection against both current threats and future quantum computing attacks.

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────┐
│  IoT Device │◄───────►│  Security Gateway │◄───────►│ Cloud Server│
│  (ESP32/RPi)│         │   (AWS/Azure)     │         │             │
└─────────────┘         └──────────────────┘         └─────────────┘
      │                          │                          │
      └────────── Hybrid PQ Crypto ─────────────────────────┘
```

### Key Components

1. **IoT Client Module**: Lightweight client for resource-constrained devices
2. **Cloud Security Gateway**: Scalable gateway handling secure connections
3. **Hybrid Crypto Engine**: Combines classical and post-quantum algorithms
4. **Certificate Authority**: Post-quantum certificate management
5. **Key Management**: Hybrid key exchange with perfect forward secrecy

## 🔐 Security Features

- ✅ Hybrid key exchange (ECC + Kyber)
- ✅ Post-quantum digital signatures (Dilithium)
- ✅ AES-256-GCM encryption
- ✅ Mutual authentication
- ✅ Perfect forward secrecy
- ✅ Key rotation mechanisms
- ✅ Quantum-resistant TLS-like handshake
- ✅ Secure device onboarding

## 📁 Project Structure

```
.
├── iot_client/          # IoT device client implementation
├── cloud_gateway/       # Cloud security gateway
├── crypto/              # Cryptographic modules
├── certificates/        # Certificate management
├── docker/              # Docker configurations
├── k8s/                 # Kubernetes deployments
├── docs/                # Documentation and diagrams
├── tests/               # Test suites
├── benchmarks/          # Performance benchmarks
└── monitoring/          # Monitoring configurations
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- OpenSSL 3.0+
- liboqs (Post-Quantum Crypto Library)
- Docker & Kubernetes (for cloud deployment)

### Installation

```bash
# Clone the repository
git clone https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices.git
cd Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices

# Install Python dependencies
pip install -r requirements.txt

# Build liboqs (if not installed)
# See docs/INSTALLATION.md for detailed instructions
```

### Running the Cloud Gateway

```bash
cd cloud_gateway
python gateway.py --config config.yaml
```

### Running the IoT Client

```bash
cd iot_client
python client.py --device-id <device-id> --gateway-url <gateway-url>
```

## 🔧 Configuration

See `docs/CONFIGURATION.md` for detailed configuration options.

## 📊 Performance

- **Session Establishment**: < 500ms
- **Encryption Overhead**: < 10% additional latency
- **Memory Footprint (IoT)**: < 2MB
- **Success Rate**: 99.9%+

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run benchmarks
python benchmarks/run_benchmarks.py
```

## 📚 Documentation

- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Threat Model](docs/THREAT_MODEL.md)
- [API Reference](docs/API.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## 🔬 Research

See `docs/RESEARCH_PAPER.md` for the complete research paper and security analysis.

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please see CONTRIBUTING.md for guidelines.

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- NIST for post-quantum cryptography standards
- Open Quantum Safe project for liboqs
- Cryptography community for continuous improvements

## 📧 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices/issues)
- **Security**: See [SECURITY.md](SECURITY.md) for security vulnerability reporting
- **Discussions**: [GitHub Discussions](https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices/discussions)

## ⭐ Star History

If you find this project useful, please consider giving it a star!

---

**Made with ❤️ for quantum-safe IoT security**

