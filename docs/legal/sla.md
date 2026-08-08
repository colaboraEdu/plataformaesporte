# Service Level Agreement (SLA)

**Effective**: Upon subscription activation
**Version**: 1.0 — August 2026

## 1. Service Availability

| Tier | Availability SLA | Credit if Not Met |
|---|---|---|
| **Free** | Best effort | None |
| **Premium** | 99.5% | 5% monthly credit per 0.1% below |
| **Enterprise** | 99.9% | 10% monthly credit per 0.1% below |

**Measurement**: `(total_minutes - downtime_minutes) / total_minutes × 100`
**Window**: Calendar month
**Exclusions**: Planned maintenance (announced 48h prior), force majeure, customer-caused issues

## 2. Support Response Times

| Severity | Premium | Enterprise |
|---|---|---|
| **P0** (Platform down) | < 4 business hours | < 1 hour (24/7) |
| **P1** (Major feature broken) | < 8 business hours | < 2 hours |
| **P2** (Partial degradation) | < 24 business hours | < 8 hours |
| **P3** (Minor issue) | < 72 hours | < 24 hours |

**Business Hours**: Mon-Fri, 9:00-18:00 BRT (UTC-3)
**Enterprise 24/7**: Includes weekends and holidays

## 3. Support Channels

| Channel | Premium | Enterprise |
|---|---|---|
| Email | ✅ support@betvision.ai | ✅ |
| Chat (in-app) | ✅ | ✅ |
| Phone | ❌ | ✅ |
| Dedicated Slack | ❌ | ✅ |

## 4. Service Credits

Credits are calculated as percentage of monthly fee:
- **Availability**: Per table above
- **Response time**: 5% credit per missed SLA per incident
- **Max credit**: 100% of monthly fee

To claim: Email `billing@betvision.ai` within 30 days of incident.

## 5. Maintenance Windows

- **Routine**: Sundays 02:00-04:00 BRT (announced)
- **Emergency**: As needed (notified immediately)
- **Database**: Monthly, Sunday 03:00-04:00 BRT (< 15 min downtime)

## 6. Data Backup & Recovery

- **Backup frequency**: Daily (automated)
- **RPO**: < 24 hours
- **RTO**: < 4 hours
- **Backup retention**: 30 days

## 7. Termination

- **By Customer**: Cancel anytime via dashboard. No refunds for partial months.
- **By BetVision**: 30 days notice for breach of terms.
- **Immediate**: For illegal activity, security threat, non-payment.

## 8. Limitation of Liability

- Total liability capped at 12 months of fees
- Excludes: gross negligence, willful misconduct, IP infringement
- Consequential damages excluded (lost profits, data loss beyond RPO)
