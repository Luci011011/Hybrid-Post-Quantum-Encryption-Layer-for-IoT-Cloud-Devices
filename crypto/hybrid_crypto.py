"""
Hybrid Cryptographic Engine

Combines classical (AES-256-GCM, ECC, RSA) and post-quantum
(CRYSTALS-Kyber, CRYSTALS-Dilithium) cryptography.
"""

import os
import hashlib
from typing import Tuple, Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.backends import default_backend
import structlog

logger = structlog.get_logger(__name__)


class HybridCrypto:
    """
    Hybrid cryptographic engine combining classical and post-quantum algorithms.
    
    Uses:
    - AES-256-GCM for symmetric encryption
    - Hybrid key derivation from both classical and PQ keys
    """
    
    AES_KEY_SIZE = 32  # 256 bits
    AES_NONCE_SIZE = 12  # 96 bits for GCM
    TAG_SIZE = 16  # 128-bit authentication tag
    
    def __init__(self):
        """Initialize the hybrid crypto engine."""
        self.backend = default_backend()
    
    def derive_session_key(
        self,
        classical_key: bytes,
        pq_key: bytes,
        salt: Optional[bytes] = None,
        info: Optional[bytes] = None
    ) -> Tuple[bytes, bytes]:
        """
        Derive a session key from both classical and post-quantum keys.
        
        Uses HKDF to combine both keys securely.
        
        Args:
            classical_key: Classical ECC shared secret
            pq_key: Post-quantum Kyber shared secret
            salt: Optional salt for key derivation
            info: Optional context information
            
        Returns:
            Tuple of (session_key, derived_nonce)
        """
        if salt is None:
            salt = os.urandom(32)
        
        if info is None:
            info = b"hybrid-pq-session-key"
        
        # Combine both keys
        combined_key = self._combine_keys(classical_key, pq_key)
        
        # Derive session key using HKDF
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=self.AES_KEY_SIZE + self.AES_NONCE_SIZE,
            salt=salt,
            info=info,
            backend=self.backend
        )
        
        derived = hkdf.derive(combined_key)
        session_key = derived[:self.AES_KEY_SIZE]
        nonce = derived[self.AES_KEY_SIZE:]
        
        logger.info("session_key_derived", key_length=len(session_key))
        return session_key, nonce
    
    def _combine_keys(self, key1: bytes, key2: bytes) -> bytes:
        """
        Securely combine two keys using XOR and hash.
        
        Args:
            key1: First key (classical)
            key2: Second key (post-quantum)
            
        Returns:
            Combined key material
        """
        # Pad keys to same length
        max_len = max(len(key1), len(key2))
        key1_padded = key1.ljust(max_len, b'\x00')
        key2_padded = key2.ljust(max_len, b'\x00')
        
        # XOR and hash
        xored = bytes(a ^ b for a, b in zip(key1_padded, key2_padded))
        combined = hashlib.sha256(xored).digest()
        
        return combined
    
    def encrypt(
        self,
        plaintext: bytes,
        session_key: bytes,
        nonce: Optional[bytes] = None,
        associated_data: Optional[bytes] = None
    ) -> Tuple[bytes, bytes]:
        """
        Encrypt plaintext using AES-256-GCM.
        
        Args:
            plaintext: Data to encrypt
            session_key: Derived session key
            nonce: Optional nonce (generated if not provided)
            associated_data: Optional authenticated associated data
            
        Returns:
            Tuple of (ciphertext, nonce)
        """
        if len(session_key) != self.AES_KEY_SIZE:
            raise ValueError(f"Session key must be {self.AES_KEY_SIZE} bytes")
        
        if nonce is None:
            nonce = os.urandom(self.AES_NONCE_SIZE)
        
        aesgcm = AESGCM(session_key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data)
        
        logger.debug("encryption_complete", plaintext_len=len(plaintext), ciphertext_len=len(ciphertext))
        return ciphertext, nonce
    
    def decrypt(
        self,
        ciphertext: bytes,
        session_key: bytes,
        nonce: bytes,
        associated_data: Optional[bytes] = None
    ) -> bytes:
        """
        Decrypt ciphertext using AES-256-GCM.
        
        Args:
            ciphertext: Encrypted data
            session_key: Derived session key
            nonce: Nonce used for encryption
            associated_data: Optional authenticated associated data
            
        Returns:
            Decrypted plaintext
        """
        if len(session_key) != self.AES_KEY_SIZE:
            raise ValueError(f"Session key must be {self.AES_KEY_SIZE} bytes")
        
        if len(nonce) != self.AES_NONCE_SIZE:
            raise ValueError(f"Nonce must be {self.AES_NONCE_SIZE} bytes")
        
        aesgcm = AESGCM(session_key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, associated_data)
        
        logger.debug("decryption_complete", ciphertext_len=len(ciphertext), plaintext_len=len(plaintext))
        return plaintext
    
    def generate_key_material(self) -> bytes:
        """
        Generate random key material for key derivation.
        
        Returns:
            Random bytes suitable for key material
        """
        return os.urandom(32)

