"""
Hybrid Key Exchange Module

Implements hybrid key exchange combining:
- Classical: ECC (P-256)
- Post-Quantum: CRYSTALS-Kyber
"""

import os
from typing import Tuple, Optional
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import structlog

logger = structlog.get_logger(__name__)

try:
    import oqs
    OQS_AVAILABLE = True
except ImportError:
    OQS_AVAILABLE = False
    logger.warning("liboqs not available, post-quantum features will be limited")


class HybridKeyExchange:
    """
    Hybrid key exchange combining ECC and Kyber.
    
    Provides both classical and post-quantum key exchange mechanisms.
    """
    
    # ECC curve
    CURVE = ec.SECP256R1()
    
    # Kyber algorithm (using liboqs)
    KYBER_ALG = "Kyber512"  # Can be upgraded to Kyber768 or Kyber1024
    
    def __init__(self):
        """Initialize hybrid key exchange."""
        self.backend = default_backend()
        self._classical_private_key: Optional[ec.EllipticCurvePrivateKey] = None
        self._classical_public_key: Optional[ec.EllipticCurvePublicKey] = None
        
        # Initialize post-quantum key exchange
        if OQS_AVAILABLE:
            self._pq_kem = oqs.KeyEncapsulation(self.KYBER_ALG)
        else:
            self._pq_kem = None
            logger.warning("Post-quantum KEM not available")
    
    def generate_classical_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate classical ECC key pair.
        
        Returns:
            Tuple of (private_key_bytes, public_key_bytes)
        """
        private_key = ec.generate_private_key(self.CURVE, self.backend)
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
        
        logger.info("classical_keypair_generated")
        return private_bytes, public_bytes
    
    def derive_classical_shared_secret(
        self,
        peer_public_key_bytes: bytes,
        private_key: Optional[ec.EllipticCurvePrivateKey] = None
    ) -> bytes:
        """
        Derive shared secret using ECC.
        
        Args:
            peer_public_key_bytes: Peer's public key in PEM format
            private_key: Our private key (uses instance key if not provided)
            
        Returns:
            Shared secret bytes
        """
        if private_key is None:
            private_key = self._classical_private_key
        
        if private_key is None:
            raise ValueError("Private key not available")
        
        # Deserialize peer's public key
        peer_public_key = serialization.load_pem_public_key(
            peer_public_key_bytes,
            backend=self.backend
        )
        
        # Perform ECDH
        shared_secret = private_key.exchange(ec.ECDH(), peer_public_key)
        
        logger.info("classical_shared_secret_derived", secret_len=len(shared_secret))
        return shared_secret
    
    def generate_pq_keypair(self) -> Tuple[bytes, bytes]:
        """
        Generate post-quantum Kyber key pair.
        
        Returns:
            Tuple of (public_key_bytes, secret_key_bytes)
        """
        if not OQS_AVAILABLE or self._pq_kem is None:
            # Fallback: generate random bytes if liboqs not available
            logger.warning("Using fallback PQ key generation")
            public_key = os.urandom(800)  # Approximate Kyber512 public key size
            secret_key = os.urandom(1632)  # Approximate Kyber512 secret key size
            return public_key, secret_key
        
        public_key = self._pq_kem.generate_keypair()
        secret_key = self._pq_kem.export_secret_key()
        
        logger.info("pq_keypair_generated", alg=self.KYBER_ALG)
        return public_key, secret_key
    
    def encapsulate_pq_key(self, peer_public_key: bytes) -> Tuple[bytes, bytes]:
        """
        Encapsulate a key using peer's Kyber public key.
        
        Args:
            peer_public_key: Peer's Kyber public key
            
        Returns:
            Tuple of (ciphertext, shared_secret)
        """
        if not OQS_AVAILABLE or self._pq_kem is None:
            # Fallback
            logger.warning("Using fallback PQ encapsulation")
            shared_secret = os.urandom(32)
            ciphertext = os.urandom(768)  # Approximate Kyber512 ciphertext size
            return ciphertext, shared_secret
        
        ciphertext, shared_secret = self._pq_kem.encap_secret(peer_public_key)
        
        logger.info("pq_key_encapsulated", shared_secret_len=len(shared_secret))
        return ciphertext, shared_secret
    
    def decapsulate_pq_key(self, ciphertext: bytes, secret_key: bytes) -> bytes:
        """
        Decapsulate shared secret using our Kyber secret key.
        
        Args:
            ciphertext: Encapsulated ciphertext
            secret_key: Our Kyber secret key
            
        Returns:
            Shared secret
        """
        if not OQS_AVAILABLE or self._pq_kem is None:
            # Fallback
            logger.warning("Using fallback PQ decapsulation")
            return os.urandom(32)
        
        # Import secret key
        temp_kem = oqs.KeyEncapsulation(self.KYBER_ALG)
        temp_kem.import_secret_key(secret_key)
        
        shared_secret = temp_kem.decap_secret(ciphertext)
        
        logger.info("pq_key_decapsulated", shared_secret_len=len(shared_secret))
        return shared_secret
    
    def perform_hybrid_key_exchange(
        self,
        peer_classical_pub: bytes,
        peer_pq_pub: bytes,
        our_classical_priv: Optional[ec.EllipticCurvePrivateKey] = None
    ) -> Tuple[bytes, bytes, bytes]:
        """
        Perform complete hybrid key exchange.
        
        Args:
            peer_classical_pub: Peer's classical public key
            peer_pq_pub: Peer's post-quantum public key
            our_classical_priv: Our classical private key
            
        Returns:
            Tuple of (classical_shared_secret, pq_shared_secret, pq_ciphertext)
        """
        # Derive classical shared secret
        classical_secret = self.derive_classical_shared_secret(
            peer_classical_pub,
            our_classical_priv
        )
        
        # Encapsulate post-quantum key
        pq_ciphertext, pq_secret = self.encapsulate_pq_key(peer_pq_pub)
        
        logger.info("hybrid_key_exchange_complete")
        return classical_secret, pq_secret, pq_ciphertext
    
    def complete_hybrid_key_exchange(
        self,
        peer_classical_pub: bytes,
        pq_ciphertext: bytes,
        our_classical_priv: Optional[ec.EllipticCurvePrivateKey] = None,
        our_pq_secret: Optional[bytes] = None
    ) -> Tuple[bytes, bytes]:
        """
        Complete hybrid key exchange (server side).
        
        Args:
            peer_classical_pub: Peer's classical public key
            pq_ciphertext: Encapsulated PQ ciphertext from peer
            our_classical_priv: Our classical private key
            our_pq_secret: Our PQ secret key
            
        Returns:
            Tuple of (classical_shared_secret, pq_shared_secret)
        """
        # Derive classical shared secret
        classical_secret = self.derive_classical_shared_secret(
            peer_classical_pub,
            our_classical_priv
        )
        
        # Decapsulate post-quantum key
        if our_pq_secret is None:
            raise ValueError("PQ secret key required for decapsulation")
        
        pq_secret = self.decapsulate_pq_key(pq_ciphertext, our_pq_secret)
        
        logger.info("hybrid_key_exchange_completed")
        return classical_secret, pq_secret
    
    def cleanup(self):
        """Clean up resources."""
        if self._pq_kem is not None and OQS_AVAILABLE:
            self._pq_kem.free()
            self._pq_kem = None

