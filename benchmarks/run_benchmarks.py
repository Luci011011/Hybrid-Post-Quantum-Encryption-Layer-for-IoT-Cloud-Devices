"""
Performance Benchmarking Script

Measures performance metrics for the hybrid post-quantum encryption system.
"""

import time
import statistics
import json
from typing import List, Dict
import asyncio
import structlog

from crypto import HybridCrypto, HybridKeyExchange, HybridSigner, HybridVerifier

logger = structlog.get_logger(__name__)


class BenchmarkSuite:
    """Benchmark suite for cryptographic operations."""
    
    def __init__(self):
        self.results: Dict[str, List[float]] = {}
    
    def measure_time(self, func, *args, **kwargs) -> float:
        """Measure execution time of a function."""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        return (end - start) * 1000  # Convert to milliseconds
    
    def benchmark_key_generation(self, iterations: int = 100):
        """Benchmark key generation operations."""
        logger.info("benchmarking_key_generation", iterations=iterations)
        
        key_exchange = HybridKeyExchange()
        signer = HybridSigner()
        
        times = {
            "classical_keypair": [],
            "pq_keypair": [],
            "signer_keypair": [],
            "pq_signer_keypair": []
        }
        
        for _ in range(iterations):
            # Classical key exchange
            t = self.measure_time(key_exchange.generate_classical_keypair)
            times["classical_keypair"].append(t)
            
            # PQ key exchange
            t = self.measure_time(key_exchange.generate_pq_keypair)
            times["pq_keypair"].append(t)
            
            # Classical signer
            t = self.measure_time(signer.generate_classical_keypair)
            times["signer_keypair"].append(t)
            
            # PQ signer
            t = self.measure_time(signer.generate_pq_keypair)
            times["pq_signer_keypair"].append(t)
        
        self.results.update(times)
        key_exchange.cleanup()
        signer.cleanup()
    
    def benchmark_key_exchange(self, iterations: int = 100):
        """Benchmark key exchange operations."""
        logger.info("benchmarking_key_exchange", iterations=iterations)
        
        key_exchange = HybridKeyExchange()
        
        times = {
            "classical_ecdh": [],
            "pq_encapsulation": [],
            "pq_decapsulation": [],
            "hybrid_key_exchange": []
        }
        
        for _ in range(iterations):
            # Setup keys
            alice_priv, alice_pub = key_exchange.generate_classical_keypair()
            bob_priv, bob_pub = key_exchange.generate_classical_keypair()
            
            alice_pq_pub, alice_pq_sec = key_exchange.generate_pq_keypair()
            bob_pq_pub, bob_pq_sec = key_exchange.generate_pq_keypair()
            
            # Classical ECDH
            t = self.measure_time(
                key_exchange.derive_classical_shared_secret,
                bob_pub,
                key_exchange._classical_private_key
            )
            times["classical_ecdh"].append(t)
            
            # PQ encapsulation
            t = self.measure_time(
                key_exchange.encapsulate_pq_key,
                bob_pq_pub
            )
            times["pq_encapsulation"].append(t)
            
            # PQ decapsulation
            ciphertext, _ = key_exchange.encapsulate_pq_key(bob_pq_pub)
            t = self.measure_time(
                key_exchange.decapsulate_pq_key,
                ciphertext,
                bob_pq_sec
            )
            times["pq_decapsulation"].append(t)
            
            # Full hybrid exchange
            t = self.measure_time(
                key_exchange.perform_hybrid_key_exchange,
                bob_pub,
                bob_pq_pub
            )
            times["hybrid_key_exchange"].append(t)
        
        self.results.update(times)
        key_exchange.cleanup()
    
    def benchmark_encryption(self, iterations: int = 100, data_sizes: List[int] = None):
        """Benchmark encryption/decryption operations."""
        if data_sizes is None:
            data_sizes = [64, 256, 1024, 4096, 16384]  # bytes
        
        logger.info("benchmarking_encryption", iterations=iterations, data_sizes=data_sizes)
        
        crypto = HybridCrypto()
        
        for size in data_sizes:
            times_encrypt = []
            times_decrypt = []
            
            for _ in range(iterations):
                # Generate test data
                test_data = b"x" * size
                session_key = crypto.generate_key_material()
                session_key = session_key[:32]  # Ensure 32 bytes
                
                # Encryption
                t = self.measure_time(
                    crypto.encrypt,
                    test_data,
                    session_key
                )
                times_encrypt.append(t)
                
                # Decryption
                ciphertext, nonce = crypto.encrypt(test_data, session_key)
                t = self.measure_time(
                    crypto.decrypt,
                    ciphertext,
                    session_key,
                    nonce
                )
                times_decrypt.append(t)
            
            self.results[f"encrypt_{size}B"] = times_encrypt
            self.results[f"decrypt_{size}B"] = times_decrypt
    
    def benchmark_signatures(self, iterations: int = 100):
        """Benchmark signature operations."""
        logger.info("benchmarking_signatures", iterations=iterations)
        
        signer = HybridSigner()
        verifier = HybridVerifier()
        
        # Generate keys
        signer_priv, signer_pub = signer.generate_classical_keypair()
        pq_signer_pub, pq_signer_sec = signer.generate_pq_keypair()
        
        test_message = b"Test message for signature benchmarking"
        
        times = {
            "classical_sign": [],
            "pq_sign": [],
            "hybrid_sign": [],
            "classical_verify": [],
            "pq_verify": [],
            "hybrid_verify": []
        }
        
        for _ in range(iterations):
            # Classical sign
            t = self.measure_time(signer.sign_classical, test_message)
            times["classical_sign"].append(t)
            
            # PQ sign
            t = self.measure_time(signer.sign_pq, test_message, pq_signer_sec)
            times["pq_sign"].append(t)
            
            # Hybrid sign
            t = self.measure_time(signer.sign_hybrid, test_message, pq_signer_sec)
            times["hybrid_sign"].append(t)
            
            # Classical verify
            sig = signer.sign_classical(test_message)
            t = self.measure_time(
                verifier.verify_classical,
                test_message,
                sig,
                signer_pub,
                use_rsa=False
            )
            times["classical_verify"].append(t)
            
            # PQ verify
            pq_sig = signer.sign_pq(test_message, pq_signer_sec)
            t = self.measure_time(
                verifier.verify_pq,
                test_message,
                pq_sig,
                pq_signer_pub
            )
            times["pq_verify"].append(t)
            
            # Hybrid verify
            classical_sig, pq_sig = signer.sign_hybrid(test_message, pq_signer_sec)
            t = self.measure_time(
                verifier.verify_hybrid,
                test_message,
                classical_sig,
                pq_sig,
                signer_pub,
                pq_signer_pub,
                use_rsa=False
            )
            times["hybrid_verify"].append(t)
        
        self.results.update(times)
        signer.cleanup()
        verifier.cleanup()
    
    def generate_report(self) -> Dict:
        """Generate benchmark report."""
        report = {
            "summary": {},
            "detailed": {}
        }
        
        for operation, times in self.results.items():
            if times:
                report["detailed"][operation] = {
                    "mean": statistics.mean(times),
                    "median": statistics.median(times),
                    "stdev": statistics.stdev(times) if len(times) > 1 else 0,
                    "min": min(times),
                    "max": max(times),
                    "p95": statistics.quantiles(times, n=20)[18] if len(times) > 1 else times[0],
                    "samples": len(times)
                }
        
        # Summary statistics
        report["summary"] = {
            "total_operations": len(self.results),
            "total_samples": sum(len(times) for times in self.results.values())
        }
        
        return report
    
    def save_report(self, filename: str = "benchmark_results.json"):
        """Save benchmark report to file."""
        report = self.generate_report()
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        logger.info("benchmark_report_saved", filename=filename)


def main():
    """Run benchmark suite."""
    suite = BenchmarkSuite()
    
    print("Running benchmarks...")
    print("=" * 50)
    
    print("\n1. Key Generation Benchmarks")
    suite.benchmark_key_generation(iterations=100)
    
    print("\n2. Key Exchange Benchmarks")
    suite.benchmark_key_exchange(iterations=100)
    
    print("\n3. Encryption Benchmarks")
    suite.benchmark_encryption(iterations=100)
    
    print("\n4. Signature Benchmarks")
    suite.benchmark_signatures(iterations=100)
    
    print("\n" + "=" * 50)
    print("\nGenerating report...")
    
    report = suite.generate_report()
    
    # Print summary
    print("\nBenchmark Summary:")
    print("-" * 50)
    for operation, stats in report["detailed"].items():
        print(f"{operation:30s} | Mean: {stats['mean']:8.2f} ms | "
              f"Median: {stats['median']:8.2f} ms | "
              f"P95: {stats['p95']:8.2f} ms")
    
    # Save report
    suite.save_report("benchmarks/results/benchmark_results.json")
    print(f"\nDetailed report saved to: benchmarks/results/benchmark_results.json")


if __name__ == "__main__":
    main()

