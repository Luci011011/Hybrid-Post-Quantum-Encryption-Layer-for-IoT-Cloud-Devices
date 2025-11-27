"""
Tests for IoT client.
"""

import pytest
import asyncio
from iot_client import IoTClient, DeviceCredentials


class TestIoTClient:
    """Tests for IoTClient."""
    
    def test_client_initialization(self):
        """Test client initialization."""
        client = IoTClient(
            device_id="test-device",
            gateway_url="http://localhost:8080"
        )
        
        assert client.device_id == "test-device"
        assert client.gateway_url == "http://localhost:8080"
        assert client.session_key is None
    
    def test_key_generation(self):
        """Test device key generation."""
        client = IoTClient(
            device_id="test-device",
            gateway_url="http://localhost:8080"
        )
        
        credentials = client.generate_device_keys()
        
        assert credentials is not None
        assert credentials.device_id == "test-device"
        assert credentials.classical_private_key is not None
        assert credentials.classical_public_key is not None
        assert credentials.pq_secret_key is not None
        assert credentials.pq_public_key is not None
    
    def test_encrypt_message(self):
        """Test message encryption."""
        client = IoTClient(
            device_id="test-device",
            gateway_url="http://localhost:8080"
        )
        
        # Setup session (mock)
        client.session_key = b"x" * 32
        client.session_nonce = b"y" * 12
        client.session_id = "test-session"
        client.session_expiry = float('inf')
        
        message = b"Test message"
        encrypted = client.encrypt_message(message)
        
        assert "ciphertext" in encrypted
        assert "nonce" in encrypted
        assert "session_id" in encrypted


if __name__ == "__main__":
    pytest.main([__file__])

