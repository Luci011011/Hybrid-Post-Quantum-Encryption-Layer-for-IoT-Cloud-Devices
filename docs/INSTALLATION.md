# Installation Guide

## System Requirements

### Minimum Requirements
- **CPU**: 1 GHz processor
- **RAM**: 512 MB (IoT client), 2 GB (Gateway)
- **Storage**: 100 MB free space
- **OS**: Linux, macOS, or Windows

### Recommended Requirements
- **CPU**: 2+ GHz multi-core processor
- **RAM**: 1 GB (IoT client), 4 GB (Gateway)
- **Storage**: 500 MB free space
- **OS**: Ubuntu 22.04 LTS or later

## Installation Steps

### 1. Install System Dependencies

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y \
    python3.9 \
    python3-pip \
    build-essential \
    libssl-dev \
    libffi-dev \
    cmake \
    git
```

#### macOS
```bash
brew install python3 openssl cmake git
```

#### Windows
- Install Python 3.9+ from [python.org](https://www.python.org/downloads/)
- Install OpenSSL from [openssl.org](https://slproweb.com/products/Win32OpenSSL.html)
- Install Git from [git-scm.com](https://git-scm.com/download/win)

### 2. Install liboqs (Post-Quantum Library)

#### Linux
```bash
# Clone liboqs
git clone https://github.com/open-quantum-safe/liboqs.git
cd liboqs

# Build and install
mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=/usr/local
make -j$(nproc)
sudo make install
sudo ldconfig
```

#### macOS
```bash
brew install liboqs
```

#### Windows
Follow instructions at: https://github.com/open-quantum-safe/liboqs

### 3. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
# Test Python imports
python3 -c "from crypto import HybridCrypto; print('Crypto module OK')"
python3 -c "import oqs; print('liboqs OK')" || echo "liboqs not available (fallback mode)"
```

### 5. Setup Certificates

```bash
# Run certificate setup script
chmod +x scripts/setup_certificates.sh
./scripts/setup_certificates.sh
```

## Docker Installation

### 1. Install Docker

Follow instructions at: https://docs.docker.com/get-docker/

### 2. Build Images

```bash
docker build -f docker/Dockerfile.gateway -t pq-gateway:latest .
docker build -f docker/Dockerfile.client -t pq-client:latest .
```

### 3. Run with Docker Compose

```bash
cd docker
docker-compose up -d
```

## Troubleshooting

### Issue: liboqs not found

**Solution**:
```bash
export LD_LIBRARY_PATH=/usr/local/lib:$LD_LIBRARY_PATH
# Or add to ~/.bashrc
```

### Issue: Import errors

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Certificate errors

**Solution**:
```bash
# Regenerate certificates
rm -rf certificates/*
./scripts/setup_certificates.sh
```

## Next Steps

1. Read [DEPLOYMENT.md](DEPLOYMENT.md) for deployment instructions
2. Read [API.md](API.md) for API usage
3. Run tests: `pytest tests/`
4. Run benchmarks: `python benchmarks/run_benchmarks.py`

