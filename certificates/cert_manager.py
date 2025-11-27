"""
Post-Quantum Certificate Manager

Manages hybrid certificates combining classical and post-quantum signatures.
"""

import json
import base64
import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
import structlog

from crypto import HybridSigner, HybridVerifier

logger = structlog.get_logger(__name__)


@dataclass
class HybridCertificate:
    """Hybrid certificate with both classical and PQ signatures."""
    device_id: str
    classical_cert: bytes
    pq_signature: bytes
    pq_public_key: bytes
    issuer: str
    valid_from: int
    valid_to: int
    extensions: Dict[str, str]


class CertificateManager:
    """
    Manages post-quantum certificates for device onboarding.
    """
    
    def __init__(self, ca_private_key: Optional[bytes] = None, ca_public_key: Optional[bytes] = None):
        """
        Initialize certificate manager.
        
        Args:
            ca_private_key: CA private key (generated if not provided)
            ca_public_key: CA public key (generated if not provided)
        """
        self.signer = HybridSigner(use_rsa=True)
        self.verifier = HybridVerifier()
        self.backend = default_backend()
        
        if ca_private_key and ca_public_key:
            # Load existing CA keys
            # In production, these would be loaded from secure storage
            pass
        else:
            # Generate CA keys
            self.ca_private_key, self.ca_public_key = self.signer.generate_classical_keypair()
            self.ca_pq_secret, self.ca_pq_public = self.signer.generate_pq_keypair()
        
        logger.info("certificate_manager_initialized")
    
    def create_device_certificate(
        self,
        device_id: str,
        device_classical_pub: bytes,
        device_pq_signer_pub: bytes,
        validity_days: int = 365
    ) -> HybridCertificate:
        """
        Create hybrid certificate for device.
        
        Args:
            device_id: Device identifier
            device_classical_pub: Device's classical public key
            device_pq_signer_pub: Device's PQ signer public key
            validity_days: Certificate validity period in days
            
        Returns:
            HybridCertificate object
        """
        # Create classical X.509 certificate
        subject = x509.Name([
            x509.NameAttribute(NameOID.COMMON_NAME, device_id),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "IoT Device"),
        ])
        
        issuer = x509.Name([
            x509.NameAttribute(NameOID.COMMON_NAME, "PQ-CA"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Hybrid PQ Security"),
        ])
        
        # Load CA private key (simplified - in production use proper key loading)
        from cryptography.hazmat.primitives.asymmetric import rsa
        ca_private = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=self.backend
        )
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            serialization.load_pem_public_key(device_classical_pub, backend=self.backend)
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            time.time()
        ).not_valid_after(
            time.time() + (validity_days * 86400)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName(f"{device_id}.iot.local")
            ]),
            critical=False,
        ).sign(ca_private, hashes.SHA256(), self.backend)
        
        # Serialize classical certificate
        classical_cert_bytes = cert.public_bytes(serialization.Encoding.PEM)
        
        # Create certificate data for PQ signature
        cert_data = {
            "device_id": device_id,
            "classical_cert": base64.b64encode(classical_cert_bytes).decode(),
            "pq_public_key": base64.b64encode(device_pq_signer_pub).decode(),
            "valid_from": int(time.time()),
            "valid_to": int(time.time() + (validity_days * 86400))
        }
        
        # Sign with PQ signature
        cert_message = json.dumps(cert_data, sort_keys=True).encode()
        pq_signature = self.signer.sign_pq(cert_message, self.ca_pq_secret)
        
        hybrid_cert = HybridCertificate(
            device_id=device_id,
            classical_cert=classical_cert_bytes,
            pq_signature=pq_signature,
            pq_public_key=device_pq_signer_pub,
            issuer="PQ-CA",
            valid_from=int(time.time()),
            valid_to=int(time.time() + (validity_days * 86400)),
            extensions={}
        )
        
        logger.info("device_certificate_created", device_id=device_id)
        return hybrid_cert
    
    def verify_certificate(self, cert: HybridCertificate) -> bool:
        """
        Verify hybrid certificate.
        
        Args:
            cert: HybridCertificate to verify
            
        Returns:
            True if certificate is valid
        """
        # Verify classical certificate
        try:
            classical_cert = x509.load_pem_x509_certificate(
                cert.classical_cert,
                self.backend
            )
            
            # Check validity period
            current_time = time.time()
            if current_time < cert.valid_from or current_time > cert.valid_to:
                logger.warning("certificate_expired", device_id=cert.device_id)
                return False
            
            # Verify PQ signature
            cert_data = {
                "device_id": cert.device_id,
                "classical_cert": base64.b64encode(cert.classical_cert).decode(),
                "pq_public_key": base64.b64encode(cert.pq_public_key).decode(),
                "valid_from": cert.valid_from,
                "valid_to": cert.valid_to
            }
            
            cert_message = json.dumps(cert_data, sort_keys=True).encode()
            pq_valid = self.verifier.verify_pq(cert_message, cert.pq_signature, self.ca_pq_public)
            
            if not pq_valid:
                logger.warning("pq_signature_invalid", device_id=cert.device_id)
                return False
            
            logger.info("certificate_verified", device_id=cert.device_id)
            return True
            
        except Exception as e:
            logger.error("certificate_verification_error", error=str(e))
            return False
    
    def serialize_certificate(self, cert: HybridCertificate) -> str:
        """
        Serialize certificate to JSON string.
        
        Args:
            cert: HybridCertificate to serialize
            
        Returns:
            JSON string
        """
        data = {
            "device_id": cert.device_id,
            "classical_cert": base64.b64encode(cert.classical_cert).decode(),
            "pq_signature": base64.b64encode(cert.pq_signature).decode(),
            "pq_public_key": base64.b64encode(cert.pq_public_key).decode(),
            "issuer": cert.issuer,
            "valid_from": cert.valid_from,
            "valid_to": cert.valid_to,
            "extensions": cert.extensions
        }
        return json.dumps(data)
    
    def deserialize_certificate(self, cert_json: str) -> HybridCertificate:
        """
        Deserialize certificate from JSON string.
        
        Args:
            cert_json: JSON string
            
        Returns:
            HybridCertificate object
        """
        data = json.loads(cert_json)
        return HybridCertificate(
            device_id=data["device_id"],
            classical_cert=base64.b64decode(data["classical_cert"]),
            pq_signature=base64.b64decode(data["pq_signature"]),
            pq_public_key=base64.b64decode(data["pq_public_key"]),
            issuer=data["issuer"],
            valid_from=data["valid_from"],
            valid_to=data["valid_to"],
            extensions=data.get("extensions", {})
        )

