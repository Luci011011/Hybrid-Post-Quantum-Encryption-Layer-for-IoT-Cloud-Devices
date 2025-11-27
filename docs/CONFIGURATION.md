# Configuration Guide

## Gateway Configuration

### Configuration File: `cloud_gateway/config.yaml`

```yaml
gateway:
  host: "0.0.0.0"              # Bind address
  port: 8080                    # HTTP port
  session_timeout: 3600         # Session timeout in seconds
  max_sessions: 10000           # Maximum concurrent sessions

security:
  enable_rate_limiting: true    # Enable rate limiting
  rate_limit_per_minute: 60     # Requests per minute per device
  enable_anomaly_detection: true # Enable anomaly detection

monitoring:
  prometheus_enabled: true      # Enable Prometheus metrics
  metrics_port: 9091            # Metrics endpoint port
  log_level: "INFO"             # Logging level (DEBUG, INFO, WARNING, ERROR)

certificates:
  ca_cert_path: "certificates/ca.crt"  # CA certificate path
  ca_key_path: "certificates/ca.key"   # CA private key path
```

## IoT Client Configuration

### Environment Variables

```bash
# Device identification
DEVICE_ID=your-device-id

# Gateway connection
GATEWAY_URL=http://gateway:8080

# MQTT settings (optional)
USE_MQTT=false
MQTT_BROKER=mqtt.broker.com
MQTT_PORT=8883

# Security settings
SESSION_TIMEOUT=3600
KEY_ROTATION_INTERVAL=3600
```

### Command Line Arguments

```bash
python iot_client/client.py \
  --device-id device-001 \
  --gateway-url http://gateway:8080 \
  --use-mqtt \
  --mqtt-broker mqtt.broker.com \
  --mqtt-port 8883
```

## Docker Configuration

### Environment Variables

```yaml
# docker-compose.yml
environment:
  - GATEWAY_HOST=0.0.0.0
  - GATEWAY_PORT=8080
  - SESSION_TIMEOUT=3600
  - LOG_LEVEL=INFO
```

## Kubernetes Configuration

### ConfigMap

See `k8s/configmap.yaml` for Kubernetes configuration.

### Secrets

Create secrets for sensitive data:

```bash
kubectl create secret generic pq-secrets \
  --from-file=ca.key=certificates/ca.key \
  --from-file=ca.crt=certificates/ca.crt \
  -n pq-security
```

## Security Configuration

### Key Sizes

- **AES**: 256 bits (32 bytes)
- **ECC**: P-256 curve
- **RSA**: 2048 bits
- **Kyber**: Kyber512 (can upgrade to Kyber768/1024)
- **Dilithium**: Dilithium2 (can upgrade to Dilithium3/5)

### Algorithm Selection

Edit `crypto/key_exchange.py` and `crypto/signatures.py` to change algorithms:

```python
# In key_exchange.py
KYBER_ALG = "Kyber512"  # Options: Kyber512, Kyber768, Kyber1024

# In signatures.py
DILITHIUM_ALG = "Dilithium2"  # Options: Dilithium2, Dilithium3, Dilithium5
```

## Performance Tuning

### Gateway

```yaml
gateway:
  worker_threads: 4              # Number of worker threads
  connection_pool_size: 100       # Connection pool size
  session_cache_size: 10000       # Session cache size
```

### IoT Client

```python
# Reduce key generation frequency
KEY_GENERATION_INTERVAL = 3600

# Cache session keys
ENABLE_SESSION_CACHE = true
SESSION_CACHE_TTL = 3600
```

## Monitoring Configuration

### Prometheus

Edit `monitoring/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'pq-gateway'
    static_configs:
      - targets: ['gateway:8080']
    scrape_interval: 15s
```

### Logging

Configure logging in code:

```python
import structlog
import logging

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=False,
)
```

## Production Checklist

- [ ] Change default passwords
- [ ] Use strong CA certificates
- [ ] Enable TLS/HTTPS
- [ ] Configure rate limiting
- [ ] Set up monitoring
- [ ] Enable logging
- [ ] Configure backups
- [ ] Set up alerts
- [ ] Review security settings
- [ ] Test disaster recovery

