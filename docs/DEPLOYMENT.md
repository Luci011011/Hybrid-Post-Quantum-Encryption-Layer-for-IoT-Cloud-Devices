# Deployment Guide

## Prerequisites

- Python 3.9+
- Docker and Docker Compose (for containerized deployment)
- Kubernetes cluster (for K8s deployment)
- OpenSSL 3.0+
- liboqs library (for post-quantum cryptography)

## Installation

### 1. System Dependencies

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip build-essential libssl-dev libffi-dev
```

#### macOS
```bash
brew install python3 openssl
```

#### Windows
Install Python 3.9+ from python.org and OpenSSL from openssl.org

### 2. Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Post-Quantum Library (liboqs)

#### Linux
```bash
git clone https://github.com/open-quantum-safe/liboqs.git
cd liboqs
mkdir build && cd build
cmake .. -DCMAKE_INSTALL_PREFIX=/usr/local
make -j$(nproc)
sudo make install
```

#### macOS
```bash
brew install liboqs
```

#### Python Bindings
```bash
pip install oqs-python
```

## Local Development Setup

### 1. Generate Certificates

```bash
mkdir -p certificates
cd certificates
# Generate CA certificate (see certificates/README.md)
```

### 2. Configure Gateway

Edit `cloud_gateway/config.yaml`:
```yaml
gateway:
  host: "0.0.0.0"
  port: 8080
  session_timeout: 3600

security:
  enable_rate_limiting: true
  rate_limit_per_minute: 60
```

### 3. Run Gateway

```bash
cd cloud_gateway
python gateway.py --config config.yaml
```

### 4. Run IoT Client

```bash
cd iot_client
python client.py --device-id test-device-001 --gateway-url http://localhost:8080
```

## Docker Deployment

### 1. Build Images

```bash
docker build -f docker/Dockerfile.gateway -t pq-gateway:latest .
docker build -f docker/Dockerfile.client -t pq-client:latest .
```

### 2. Run with Docker Compose

```bash
cd docker
docker-compose up -d
```

### 3. Verify Deployment

```bash
curl http://localhost:8080/health
```

## Kubernetes Deployment

### 1. Create Namespace

```bash
kubectl create namespace pq-security
```

### 2. Apply ConfigMap

```bash
kubectl apply -f k8s/configmap.yaml -n pq-security
```

### 3. Deploy Gateway

```bash
kubectl apply -f k8s/gateway-deployment.yaml -n pq-security
```

### 4. Verify Deployment

```bash
kubectl get pods -n pq-security
kubectl get services -n pq-security
```

### 5. Access Gateway

```bash
# Get service URL
kubectl get service pq-gateway-service -n pq-security

# Port forward for testing
kubectl port-forward -n pq-security service/pq-gateway-service 8080:80
```

## AWS Deployment

### 1. EC2 Instance Setup

```bash
# Launch EC2 instance (Ubuntu 22.04)
# Install dependencies
sudo apt-get update
sudo apt-get install -y python3 python3-pip docker.io docker-compose

# Clone repository
git clone <repository-url>
cd "Hybrid Post-Quantum Encryption Layer for IoT & Cloud Devices"
```

### 2. Configure Security Groups

- Allow inbound traffic on port 8080 (HTTP)
- Allow inbound traffic on port 8883 (MQTT over TLS)

### 3. Deploy with Docker

```bash
cd docker
docker-compose up -d
```

### 4. AWS IoT Integration

```bash
# Install AWS IoT SDK
pip install aws-iot-device-sdk-python-v2

# Configure AWS credentials
aws configure
```

## Azure Deployment

### 1. Azure Container Instances

```bash
# Create resource group
az group create --name pq-security-rg --location eastus

# Deploy container
az container create \
  --resource-group pq-security-rg \
  --name pq-gateway \
  --image pq-gateway:latest \
  --dns-name-label pq-gateway \
  --ports 8080
```

### 2. Azure IoT Hub Integration

```bash
# Install Azure IoT SDK
pip install azure-iot-device azure-iot-hub

# Configure connection string
export IOT_HUB_CONNECTION_STRING="<your-connection-string>"
```

## Monitoring Setup

### 1. Prometheus

```bash
# Prometheus is included in docker-compose.yml
# Access at http://localhost:9090
```

### 2. Grafana

```bash
# Grafana is included in docker-compose.yml
# Access at http://localhost:3000
# Default credentials: admin/admin
```

### 3. Custom Metrics

The gateway exposes metrics at `/metrics` endpoint (Prometheus format).

## Production Considerations

### 1. Security

- Use HSM for key storage
- Enable TLS for all connections
- Implement rate limiting
- Regular security audits
- Key rotation policies

### 2. Scalability

- Use load balancer (Kubernetes Service)
- Horizontal pod autoscaling
- Database for session storage (Redis)
- Message queue for async processing

### 3. High Availability

- Multiple gateway replicas
- Database replication
- Backup and recovery procedures
- Health checks and auto-restart

### 4. Monitoring

- Application logs (ELK stack)
- Metrics (Prometheus)
- Alerting (Alertmanager)
- Tracing (Jaeger)

## Troubleshooting

### Common Issues

1. **liboqs not found**
   - Ensure liboqs is installed system-wide
   - Check LD_LIBRARY_PATH environment variable

2. **Port already in use**
   - Change port in config.yaml
   - Check for existing processes: `lsof -i :8080`

3. **Certificate errors**
   - Verify certificate paths in config
   - Check certificate validity dates

4. **Connection timeouts**
   - Verify network connectivity
   - Check firewall rules
   - Verify gateway is running

## Performance Tuning

### Gateway

- Increase worker threads
- Tune session timeout
- Optimize database queries
- Use connection pooling

### IoT Client

- Reduce key generation frequency
- Cache session keys
- Optimize encryption operations

## Backup and Recovery

### Backup

```bash
# Backup certificates
tar -czf certificates-backup.tar.gz certificates/

# Backup configuration
cp cloud_gateway/config.yaml config-backup.yaml
```

### Recovery

```bash
# Restore certificates
tar -xzf certificates-backup.tar.gz

# Restore configuration
cp config-backup.yaml cloud_gateway/config.yaml
```

