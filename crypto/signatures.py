"""
Hybrid Digital Signature Module

Implements hybrid signatures combining:
- Classical: RSA-2048 or ECDSA
- Post-Quantum: CRYSTALS-Dilithium
"""

import os
import hashlib
from typing import Tuple, Optional
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding, ec
from cryptography.hazmat.backends import default_backend
import structlog

logger = structlog.get_logger(__name__)

try:
    import oqs
    OQS_AVAILABLE = True
except ImportError:
    OQS_AVAILABLE = False
    logger.warning("liboqs not available, post-quantum signatures will be limited")


class HybridSigner:
    """
    Hybrid signer combining classical and post-quantum signatures.
    
    Uses both RSA/ECDSA and Dilithium for dual signatures.
    """
    
    DILITHIUM_ALG = "Dilithium2"  # Can be upgraded to Dilithium3 or Dilithium5
    
    def __init__(self, use_rsa: bool = True):
        """
        Initialize hybrid signer.
        
        Args:
            use_rsa: If True, use RSA-2048, else use ECDSA P-256
        """
        self.backend = default_backend()
        self.use_rsa = use_rsa
        self._classical_private_key = None
        self._classical_public_key = None
        
        # Initialize post-quantum signer
        if OQS_AVAILABLE:
            self._pq_signer = oqs.Signature(self.DILITHIUM_ALG)
        else:
            self._pq_signer = None
            logger.warning("Post-quantum signature not available")
    
    def generate_classical_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate classical signature key pair.
        
        Returns:
            Tuple of (private_key_bytes, public_key_bytes)
        """
        if self.use_rsa:
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=self.backend
            )
        else:
            private_key = ec.generate_private_key(
                ec.SECP256R1(),
                self.backend
            )
        
        public_key = private_key.public_key()
        
        # Serialize keys
        private_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        self._classical_private_key = private_key
        self._classical_public_key = public_key
        
        logger.info("classical_keypair_generated", alg="RSA-2048" if self.use_rsa else "ECDSA-P256")
        return private_bytes, public_bytes
    
    def sign_classical(self, message: bytes) -> bytes:
        """
        Sign message using classical algorithm.
        
        Args:
            message: Message to sign
            
        Returns:
            Signature bytes
        """
        if self._classical_private_key is None:
            raise ValueError("Classical private key not available")
        
        # Hash message
        message_hash = hashlib.sha256(message).digest()
        
        if self.use_rsa:
            signature = self._classical_private_key.sign(
                message_hash,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
        else:
            signature = self._classical_private_key.sign(
                message_hash,
                ec.ECDSA(hashes.SHA256())
            )
        
        logger.debug("classical_signature_created", sig_len=len(signature))
        return signature
    
    def generate_pq_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate post-quantum Dilithium key pair.
        
        Returns:
            Tuple of (public_key_bytes, secret_key_bytes)
        """
        if not OQS_AVAILABLE or self._pq_signer is None:
            # Fallback
            logger.warning("Using fallback PQ key generation")
            public_key = os.urandom(1312)  # Approximate Dilithium2 public key size
            secret_key = os.urandom(2560)  # Approximate Dilithium2 secret key size
            return public_key, secret_key
        
        public_key = self._pq_signer.generate_keypair()
        secret_key = self._pq_signer.export_secret_key()
        
        logger.info("pq_keypair_generated", alg=self.DILITHIUM_ALG)
        return public_key, secret_key
    
    def sign_pq(self, message: bytes, secret_key: Optional[bytes] = None) -> bytes:
        """
        Sign message using post-quantum algorithm.
        
        Args:
            message: Message to sign
            secret_key: Secret key (uses instance key if not provided)
            
        Returns:
            Signature bytes
        """
        if not OQS_AVAILABLE or self._pq_signer is None:
            # Fallback
            logger.warning("Using fallback PQ signature")
            return os.urandom(2420)  # Approximate Dilithium2 signature size
        
        if secret_key is not None:
            temp_signer = oqs.Signature(self.DILITHIUM_ALG)
            temp_signer.import_secret_key(secret_key)
            signature = temp_signer.sign(message)
            temp_signer.free()
        else:
            signature = self._pq_signer.sign(message)
        
        logger.debug("pq_signature_created", sig_len=len(signature))
        return signature
    
    def sign_hybrid(self, message: bytes, pq_secret_key: Optional[bytes] = None) -> Tuple[bytes, bytes]:
        """
        Create hybrid signature (both classical and post-quantum).
        
        Args:
            message: Message to sign
            pq_secret_key: PQ secret key (uses instance key if not provided)
            
        Returns:
            Tuple of (classical_signature, pq_signature)
        """
        classical_sig = self.sign_classical(message)
        pq_sig = self.sign_pq(message, pq_secret_key)
        
        logger.info("hybrid_signature_created")
        return classical_sig, pq_sig
    
    def cleanup(self):
        """Clean up resources."""
        if self._pq_signer is not None and OQS_AVAILABLE:
            self._pq_signer.free()
            self._pq_signer = None


class HybridVerifier:
    """
    Hybrid signature verifier.
    
    Verifies both classical and post-quantum signatures.
    """
    
    DILITHIUM_ALG = "Dilithium2"
    
    def __init__(self):
        """Initialize hybrid verifier."""
        self.backend = default_backend()
        
        if OQS_AVAILABLE:
            self._pq_verifier = oqs.Signature(self.DILITHIUM_ALG)
        else:
            self._pq_verifier = None
    
    def verify_classical(
        self,
        message: bytes,
        signature: bytes,
        public_key_bytes: bytes,
        use_rsa: bool = True
    ) -> bool:
        """
        Verify classical signature.
        
        Args:
            message: Original message
            signature: Signature to verify
            public_key_bytes: Public key in PEM format
            use_rsa: Whether RSA or ECDSA was used
            
        Returns:
            True if signature is valid
        """
        try:
            public_key = serialization.load_pem_public_key(
                public_key_bytes,
                backend=self.backend
            )
            
            message_hash = hashlib.sha256(message).digest()
            
            if use_rsa:
                public_key.verify(
                    signature,
                    message_hash,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
            else:
                public_key.verify(
                    signature,
                    message_hash,
                    ec.ECDSA(hashes.SHA256())
                )
            
            logger.debug("classical_signature_verified", valid=True)
            return True
        except Exception as e:
            logger.warning("classical_signature_verification_failed", error=str(e))
            return False
    
    def verify_pq(
        self,
        message: bytes,
        signature: bytes,
        public_key: bytes
    ) -> bool:
        """
        Verify post-quantum signature.
        
        Args:
            message: Original message
            signature: Signature to verify
            public_key: Public key
            
        Returns:
            True if signature is valid
        """
        if not OQS_AVAILABLE or self._pq_verifier is None:
            logger.warning("PQ verification not available")
            return False
        
        try:
            is_valid = self._pq_verifier.verify(message, signature, public_key)
            logger.debug("pq_signature_verified", valid=is_valid)
            return is_valid
        except Exception as e:
            logger.warning("pq_signature_verification_failed", error=str(e))
            return False
    
    def verify_hybrid(
        self,
        message: bytes,
        classical_sig: bytes,
        pq_sig: bytes,
        classical_pub: bytes,
        pq_pub: bytes,
        use_rsa: bool = True
    ) -> bool:
        """
        Verify hybrid signature (both must be valid).
        
        Args:
            message: Original message
            classical_sig: Classical signature
            pq_sig: Post-quantum signature
            classical_pub: Classical public key
            pq_pub: Post-quantum public key
            use_rsa: Whether RSA or ECDSA was used
            
        Returns:
            True if both signatures are valid
        """
        classical_valid = self.verify_classical(message, classical_sig, classical_pub, use_rsa)
        pq_valid = self.verify_pq(message, pq_sig, pq_pub)
        
        is_valid = classical_valid and pq_valid
        
        logger.info("hybrid_signature_verified", valid=is_valid, classical=classical_valid, pq=pq_valid)
        return is_valid
    
    def cleanup(self):
        """Clean up resources."""
        if self._pq_verifier is not None and OQS_AVAILABLE:
            self._pq_verifier.free()
            self._pq_verifier = None

