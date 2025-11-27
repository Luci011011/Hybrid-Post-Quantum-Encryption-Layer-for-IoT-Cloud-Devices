#!/bin/bash
# Certificate Setup Script

set -e

CERT_DIR="certificates"
CA_KEY="$CERT_DIR/ca.key"
CA_CERT="$CERT_DIR/ca.crt"

echo "Setting up certificates..."

# Create certificates directory
mkdir -p "$CERT_DIR"

# Generate CA private key
if [ ! -f "$CA_KEY" ]; then
    echo "Generating CA private key..."
    openssl genrsa -out "$CA_KEY" 2048
fi

# Generate CA certificate
if [ ! -f "$CA_CERT" ]; then
    echo "Generating CA certificate..."
    openssl req -new -x509 -days 3650 -key "$CA_KEY" -out "$CA_CERT" \
        -subj "/CN=PQ-CA/O=Hybrid PQ Security/C=US"
fi

echo "Certificates setup complete!"
echo "CA Certificate: $CA_CERT"
echo "CA Private Key: $CA_KEY"

