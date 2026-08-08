# Data Processing Agreement (DPA)

**Between**: BetVision AI ("Processor") and Customer ("Controller")
**Effective**: Upon service activation
**Governing Law**: LGPD (Brazil) / GDPR (EU)

## 1. Definitions
- **Personal Data**: Any information relating to an identified or identifiable natural person
- **Processing**: Any operation performed on personal data
- **Sub-processor**: Third party engaged by Processor to process Personal Data

## 2. Processing Details

| Category | Detail |
|---|---|
| **Subject matter** | Provision of sports analytics platform |
| **Duration** | Term of service agreement + 30 days |
| **Nature** | Storage, retrieval, analysis, transmission |
| **Data types** | Email, name, usage data, preferences |
| **Data subjects** | Platform users |

## 3. Processor Obligations

### 3.1 Compliance
- Process Personal Data only on documented instructions from Controller
- Ensure personnel are bound by confidentiality obligations
- Implement appropriate technical and organizational measures (TOMs)

### 3.2 Security Measures
- Encryption at rest (AES-256) and in transit (TLS 1.3)
- Access controls (RBAC, MFA, audit logging)
- Regular security assessments and penetration testing
- Incident response plan (see `docs/runbook/operations.md`)

### 3.3 Sub-processing
- Controller authorizes use of sub-processors listed in `docs/legal/subprocessors.md`
- Processor will notify Controller of any changes to sub-processors
- Sub-processors are bound by equivalent data protection obligations

### 3.4 Data Subject Rights
- Assist Controller in responding to data subject requests (access, rectification, erasure, portability)
- Notify Controller within 48 hours of receiving a data subject request

### 3.5 Breach Notification
- Notify Controller without undue delay (max 48 hours) upon becoming aware of a data breach
- Provide details: nature, categories, approximate number of data subjects, likely consequences, measures taken

## 4. Controller Obligations
- Ensure lawful basis for processing
- Provide privacy notice to data subjects
- Respond to data subject requests

## 5. Audit Rights
- Controller may audit Processor's compliance once per year with 30 days notice
- Processor will provide necessary information to demonstrate compliance

## 6. Data Return/Deletion
- Upon termination, Processor will delete or return all Personal Data within 30 days
- Existing backups will be deleted in accordance with retention schedule

## 7. Liability
- Each party's liability is capped at 12 months of fees paid
- Limitations do not apply to: gross negligence, willful misconduct, breach of confidentiality

## Signatures
```
Controller: _____________________  Date: __________
Processor:  BetVision AI          Date: __________
```
