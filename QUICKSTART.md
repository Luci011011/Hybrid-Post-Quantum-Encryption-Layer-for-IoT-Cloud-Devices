# Quick Start Guide

Get up and running with the Hybrid Post-Quantum Encryption Layer in 5 minutes!

## Prerequisites

- Python 3.9+
- pip
- OpenSSL (usually pre-installed)

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: If `liboqs` is not available, the system will use fallback implementations. For full post-quantum support, install liboqs (see `docs/INSTALLATION.md`).

### 2. Setup Certificates

```bash
chmod +x scripts/setup_certificates.sh
./scripts/setup_certificates.sh
```

## Running the System

### Terminal 1: Start Gateway

```bash
cd cloud_gateway
python gateway.py --port 8080
```

You should see:
```
INFO: gateway_running host=0.0.0.0 port=8080
```

### Terminal 2: Run IoT Client

```bash
cd iot_client
python client.py --device-id test-device-001 --gateway-url http://localhost:8080
```

You should see:
```
Handshake successful!
Data sent successfully!
```

## Verify It Works

### Check Gateway Health

```bash
curl http://localhost:8080/health
```

Expected response:
```json
{
  "status": "healthy",
  "sessions": 1,
  "devices": 1,
  "timestamp": 1699123456
}
```

## Next Steps

1. **Read the Documentation**
   - [Architecture](docs/ARCHITECTURE.md) - Understand the system design
   - [API Reference](docs/API.md) - Learn the API
   - [Deployment Guide](docs/DEPLOYMENT.md) - Deploy to production

2. **Run Tests**
   ```bash
   pytest tests/
   ```

3. **Run Benchmarks**
   ```bash
   python benchmarks/run_benchmarks.py
   ```

4. **Explore the Code**
   - `crypto/` - Cryptographic modules
   - `iot_client/` - IoT device client
   - `cloud_gateway/` - Cloud security gateway

## Docker Quick Start

```bash
cd docker
docker-compose up -d
```

Access:
- Gateway: http://localhost:8080
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)

## Troubleshooting

### Port Already in Use
Change the port:
```bash
python gateway.py --port 8081
```

### Import Errors
Ensure dependencies are installed:
```bash
pip install -r requirements.txt
```

### Certificate Errors
Regenerate certificates:
```bash
./scripts/setup_certificates.sh
```

## Need Help?

- Check [INSTALLATION.md](docs/INSTALLATION.md) for detailed setup
- Check [DEPLOYMENT.md](docs/DEPLOYMENT.md) for deployment options
- Check [API.md](docs/API.md) for API usage
- Open an issue on GitHub

## What's Next?

- Deploy to AWS/Azure
- Integrate with your IoT devices
- Customize security settings
- Add monitoring and alerts
- Scale with Kubernetes

Happy coding! 🚀

