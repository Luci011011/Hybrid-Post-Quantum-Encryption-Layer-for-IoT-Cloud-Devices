"""
Tests for cryptographic modules.
"""

import pytest
from cryptography.hazmat.primitives import serialization
from crypto import HybridCrypto, HybridKeyExchange, HybridSigner, HybridVerifier


class TestHybridCrypto:
    """Tests for HybridCrypto."""
    
    def test_encrypt_decrypt(self):
        """Test encryption and decryption."""
        crypto = HybridCrypto()
        plaintext = b"Hello, World!"
        session_key = crypto.generate_key_material()
        session_key = session_key[:32]  # Ensure 32 bytes
        
        ciphertext, nonce = crypto.encrypt(plaintext, session_key)
        decrypted = crypto.decrypt(ciphertext, session_key, nonce)
        
        assert decrypted == plaintext
    
    def test_key_derivation(self):
        """Test session key derivation."""
        crypto = HybridCrypto()
        classical_key = b"classical_key_32_bytes_long_here"
        pq_key = b"post_quantum_key_32_bytes_"
        
        session_key, nonce = crypto.derive_session_key(classical_key, pq_key)
        
        assert len(session_key) == 32
        assert len(nonce) == 12


class TestHybridKeyExchange:
    """Tests for HybridKeyExchange."""
    
    def test_classical_keypair_generation(self):
        """Test classical key pair generation."""
        key_exchange = HybridKeyExchange()
        priv, pub = key_exchange.generate_classical_keypair()
        
        assert priv is not None
        assert pub is not None
        assert len(priv) > 0
        assert len(pub) > 0
    
    def test_pq_keypair_generation(self):
        """Test post-quantum key pair generation."""
        key_exchange = HybridKeyExchange()
        pub, sec = key_exchange.generate_pq_keypair()
        
        assert pub is not None
        assert sec is not None
        assert len(pub) > 0
        assert len(sec) > 0
    
    def test_hybrid_key_exchange(self):
        """Test hybrid key exchange."""
        alice = HybridKeyExchange()
        bob = HybridKeyExchange()
        
        # Generate keys
        alice.generate_classical_keypair()
        bob.generate_classical_keypair()
        alice_pq_pub, alice_pq_sec = alice.generate_pq_keypair()
        bob_pq_pub, bob_pq_sec = bob.generate_pq_keypair()
        
        # Get public keys
        from cryptography.hazmat.primitives import serialization
        bob_classical_pub_bytes = bob._classical_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        alice_classical_pub_bytes = alice._classical_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        # Perform key exchange
        classical_secret, pq_secret, pq_ciphertext = alice.perform_hybrid_key_exchange(
            bob_classical_pub_bytes,
            bob_pq_pub
        )
        
        # Bob completes exchange
        bob_classical_secret, bob_pq_secret = bob.complete_hybrid_key_exchange(
            alice_classical_pub_bytes,
            pq_ciphertext,
            bob._classical_private_key,
            bob_pq_sec
        )
        
        # Secrets should match
        assert classical_secret == bob_classical_secret
        assert pq_secret == bob_pq_secret


class TestHybridSignatures:
    """Tests for hybrid signatures."""
    
    def test_signature_generation(self):
        """Test signature generation."""
        signer = HybridSigner(use_rsa=False)
        signer.generate_classical_keypair()
        pq_pub, pq_sec = signer.generate_pq_keypair()
        
        message = b"Test message"
        classical_sig, pq_sig = signer.sign_hybrid(message, pq_sec)
        
        assert classical_sig is not None
        assert pq_sig is not None
    
    def test_signature_verification(self):
        """Test signature verification."""
        signer = HybridSigner(use_rsa=False)
        verifier = HybridVerifier()
        
        signer_priv, signer_pub = signer.generate_classical_keypair()
        pq_pub, pq_sec = signer.generate_pq_keypair()
        
        message = b"Test message"
        classical_sig, pq_sig = signer.sign_hybrid(message, pq_sec)
        
        # Verify
        is_valid = verifier.verify_hybrid(
            message,
            classical_sig,
            pq_sig,
            signer_pub,
            pq_pub,
            use_rsa=False
        )
        
        assert is_valid


if __name__ == "__main__":
    pytest.main([__file__])

