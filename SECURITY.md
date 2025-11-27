# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Which versions are eligible for receiving such patches depends on the CVSS v3.0 Rating:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following methods:

1. **Email**: Send details to [security@yourdomain.com]
2. **GitHub Security Advisory**: Use the [GitHub Security Advisory](https://github.com/Luci011011/Hybrid-Post-Quantum-Encryption-Layer-for-IoT-Cloud-Devices/security/advisories/new) feature
3. **Private Communication**: Contact the maintainers directly

### What to Include

When reporting a vulnerability, please include:

- Type of vulnerability (e.g., buffer overflow, SQL injection, etc.)
- Full paths of source file(s) related to the manifestation of the issue
- The location of the affected source code (tag/branch/commit or direct URL)
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue, including how an attacker might exploit the issue

### Response Timeline

- **Initial Response**: Within 48 hours
- **Status Update**: Within 7 days
- **Resolution**: Depends on severity and complexity

### Severity Levels

- **Critical**: Remote code execution, authentication bypass
- **High**: Privilege escalation, sensitive data exposure
- **Medium**: Information disclosure, denial of service
- **Low**: Minor security improvements

## Security Best Practices

When using this project:

1. **Keep Dependencies Updated**: Regularly update all dependencies
2. **Use Strong Keys**: Generate strong cryptographic keys
3. **Secure Storage**: Store keys in secure storage (HSM recommended)
4. **Network Security**: Use TLS/HTTPS for all connections
5. **Regular Audits**: Perform regular security audits
6. **Monitor Logs**: Monitor logs for suspicious activity

## Security Features

This project implements:

- ✅ Hybrid post-quantum cryptography
- ✅ Perfect forward secrecy
- ✅ Mutual authentication
- ✅ Key rotation mechanisms
- ✅ Secure key derivation
- ✅ Authenticated encryption

## Known Limitations

- liboqs library required for full post-quantum support (fallback available)
- HSM integration is optional
- Some features marked as "optional" in requirements

## Acknowledgments

We thank security researchers who responsibly disclose vulnerabilities. Contributors will be credited (if desired) in security advisories.

