# BetVision AI — Security Whitepaper

## 1. Security Architecture

### Authentication & Authorization
- **JWT**: RS256 (prod), short-lived access tokens (30 min), refresh tokens (7 days)
- **MFA**: TOTP (RFC 6238) with backup codes
- **RBAC**: 5-tier role hierarchy (visitor, free, premium, analyst, admin)
- **API Keys**: SHA-256 hashed, revocable, scope-limited
- **OAuth 2.0**: Google OAuth for social login

### Transport Security
- **TLS 1.3**: All communications encrypted in transit
- **HSTS**: max-age=31536000, includeSubDomains
- **Certificate**: Let's Encrypt (auto-renewal via cert-manager)

### Application Security
- **CSP**: Content-Security-Policy with strict directives
- **CORS**: Whitelist-based origin validation
- **CSRF**: SameSite cookies, token-based protection
- **XSS**: Output encoding, React's auto-escaping
- **SQL Injection**: Parameterized queries via SQLAlchemy
- **Rate Limiting**: 100 req/min (public), tiered by plan

### Data Security
- **Encryption at Rest**: PostgreSQL TDE, S3 SSE
- **Encryption in Transit**: TLS 1.3
- **Secrets Management**: Environment variables → AWS Secrets Manager (prod)
- **Key Rotation**: Automated via cloud provider

### Infrastructure Security
- **Network**: VPC with public/private subnets, security groups
- **Container**: Non-root users, minimal base images (Alpine)
- **CDN**: CloudFront with geo-restrictions
- **WAF**: AWS WAF for OWASP Top 10 protection

## 2. Compliance Readiness

### LGPD (Brazil)
- ✅ Consent management
- ✅ Data export (JSON)
- ✅ Data deletion
- ✅ Anonymization for non-production
- ✅ Privacy policy (`/termos`)
- ✅ Cookie consent banner

### SOC 2 Readiness
| Trust Criteria | Status |
|---|---|
| Security | ✅ Encryption, auth, firewalls |
| Availability | ✅ HPA, multi-AZ, backups |
| Confidentiality | ✅ RBAC, encryption |
| Privacy | ✅ LGPD, anonymization |

## 3. Vulnerability Management

### Scanning Schedule
- **SAST**: Every commit (pre-commit hooks)
- **Dependency Scan**: Weekly (`make security-audit`)
- **Container Scan**: Per build (Docker Scout / Snyk)
- **DAST**: Monthly (OWASP ZAP)

### Responsible Disclosure
Report vulnerabilities to: `security@betvision.ai`
Response time: 48 hours (critical: 4 hours)

## 4. Incident Response

See `docs/runbook/operations.md` §3 for full IR plan.

## 5. Penetration Testing

- Annual external pentest by certified firm
- Continuous automated scanning via OWASP ZAP
- Bug bounty program (future)
