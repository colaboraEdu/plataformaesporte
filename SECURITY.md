# Security Policy

## Reporting a Vulnerability

**Do not open public issues for security vulnerabilities.**

Email: `security@betvision.ai`
Encrypted: [PGP Key](https://keys.openpgp.org/security@betvision.ai)

### What to Include
- Description of the vulnerability
- Steps to reproduce
- Affected versions
- Potential impact
- Suggested fix (if any)

### Response Timeline
| Severity | Acknowledgment | Fix |
|---|---|---|
| Critical | < 4 hours | < 24 hours |
| High | < 24 hours | < 7 days |
| Medium | < 48 hours | < 30 days |
| Low | < 1 week | Next release |

### Disclosure Policy
- We follow responsible disclosure
- Fix is released before public disclosure
- Credit given to reporter (unless anonymity requested)
- CVE requested for critical vulnerabilities

## Supported Versions

| Version | Supported |
|---|---|
| 1.0.x | ✅ Full support |
| 0.x | ❌ End of life |

## Security Measures

See our [Security Whitepaper](docs/security/whitepaper.md) for details:
- TLS 1.3 encryption
- AES-256 at rest
- JWT + MFA authentication
- RBAC (5 tiers)
- Rate limiting
- CSP, CSRF, XSS protection
- Annual penetration testing

## Bug Bounty

We offer rewards for valid security reports:
- Critical: $1,000+
- High: $500
- Medium: $200
- Low: $50

Eligibility: Must follow responsible disclosure. No automated scanning without permission.
