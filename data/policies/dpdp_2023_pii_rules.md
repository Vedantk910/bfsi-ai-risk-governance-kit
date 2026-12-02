# DPDP-2023 PII Handling & Data Protection Policy

**Document ID:** POL-DPDP-PII-2025-004
**Effective Date:** 2025-01-15
**Owner:** Data Protection Officer (DPO), BFSI Division
**Classification:** Internal Use Only

## 1. Purpose

This policy operationalizes the Digital Personal Data Protection Act, 2023 (DPDP-2023) for all systems processing personal data in the BFSI division. It covers data collection, processing, storage, transfer, and erasure obligations under Sections 4 through 13 of the Act and the DPDP Rules, 2025.

## 2. Definitions

| Term | Definition |
|------|------------|
| Data Principal | The individual to whom personal data relates (customer, prospect, employee) |
| Data Fiduciary | The entity that determines the purpose and means of processing (the Bank/Fintech) |
| Data Processor | The entity that processes data on behalf of the fiduciary (co-pilot vendor, cloud provider) |
| Personal Data | Any data that can identify a Data Principal directly or indirectly |
| Sensitive Personal Data | Aadhaar number, financial account details, health information, biometric data, geolocation |

## 3. Lawful Basis for Processing

Personal data may be processed only when at least one of these conditions is met:

1. **Consent:** Free, specific, informed, unconditional, and revocable consent obtained via clear affirmative action
2. **Contractual Necessity:** Processing is necessary for fulfilling a contractual obligation
3. **Legal Obligation:** Processing is required to comply with a legal obligation under Indian law
4. **Legitimate Interests:** Processing is necessary for the purposes under which an individual voluntarily provides personal data, subject to Section 7(5) restrictions

### 3.1 Consent Requirements

- Consent must be obtained using a plain-language notice in English and the regional language
- Consent artifacts must include: timestamp, version of notice presented, method of capture, Data Principal identifier (masked)
- Consent withdrawal requests must be fulfilled within 30 days (DPDP Rules, Regulation 6)
- No denial of service for withdrawing consent unless processing is contractually necessary

## 4. PII Masking Standards

All co-pilot interfaces, logs, transcripts, and API payloads must apply the following masking:

### 4.1 Aadhaar (UIDAI)

- **Full mask:** `XXXX XXXX ####` (show last 4 digits only)
- **Never transmit raw Aadhaar** over any API, log file, or co-pilot transcript
- e-KYC verification logs: retain only the verification token, not the Aadhaar number
- UIDAI authentication failure logs: mask the Aadhaar; retain only the failure reason code

### 4.2 PAN (Permanent Account Number)

- **Mask format:** `AAAAA####A` (show first 5 letters, last letter; hide middle 4 digits)
- Raw PAN permitted only in encrypted fields with AES-256 encryption at rest
- PAN-Aadhaar linking operations: both values masked in audit trail

### 4.3 Mobile Numbers

- **Mask format:** `#####XXXX` (hide first 5 digits, show last 4)
- OTP delivery logs: mobile number fully masked
- Customer callback numbers: accessible only to authorized ops staff with role-based access

### 4.4 Email Addresses

- **Mask format:** `u***@domain.com` (hide everything before @ except first character)
- Marketing email lists: never contain unmasked transaction-related email addresses

### 4.5 Bank Account / IFSC

- **Mask format:** `XXXXXX####XXXX` (show last 6 digits + IFSC)
- NEFT/RTGS settlement files: full account number permitted (encrypted transport)

## 5. Data Minisation Principles

### 5.1 Collection Limitation

Only collect personal data that is:
- Adequate for the stated purpose
- Relevant to the stated purpose
- Not excessive for the stated purpose

Maximum bulk export threshold: **300 records per request**. Exports above 300 require DPO pre-approval and must include a documented purpose statement.

### 5.2 Storage Limitation

| Data Type | Retention Period | Disposal Method |
|-----------|------------------|-----------------|
| KYC documents | 10 years after relationship ends | Secure shredding / cryptographic erase |
| Transaction logs | 7 years | Append-only archive, read-only access |
| Co-pilot transcripts | 90 days (supplemental files) | Automated purge after retention period |
| Consent artifacts | Duration of relationship + 3 years | Anonymize after retention expires |
| Audit ledger | Indefinite (tamper-evident chain) | Immutable; backup RPO <= 24h |

## 6. Data Principal Rights

The co-pilot system must support automated handling of:

| Right | DPDP Section | SLA | Implementation |
|-------|-------------|-----|----------------|
| Erasure | Section 7(4) | 30 days | Automated purge flag + confirmation receipt |
| Correction | Section 7(3) | 30 days | Update workflow with approval gate |
| Nomination | Section 7(2) | 15 days | Update beneficiary records |
| Grievance Redressal | Section 13 | 30 days | Ticket creation + status tracking |

## 7. Breach Notification (Section 8)

In the event of a personal data breach:

1. **Containment:** Immediate isolation of affected systems
2. **Assessment:** DPO assesses breach severity within 4 hours
3. **Notification:** Report to Data Protection Board of India within 72 hours
4. **Customer Notification:** Affected Data Principals notified within 72 hours if breach involves sensitive personal data
5. **Remediation:** Root cause analysis and corrective action plan within 30 days

### 7.1 Breach Classification

| Severity | Criteria | Notification Timeline |
|----------|----------|----------------------|
| Critical | >10,000 Data Principals affected OR Aadhaar/financial data exposed | Immediate (2 hours) |
| High | 1,000-10,000 Data Principals OR sensitive data exposure | 24 hours |
| Medium | <1,000 Data Principals, non-sensitive data | 72 hours |
| Low | System error without actual data exposure | Internal log only |

## 8. Cross-Border Data Transfer

Personal data may be transferred outside India only to jurisdictions notified by the Central Government under Section 17. Currently, transfers are restricted to approved jurisdictions only. All cross-border transfers require:

- Written contract with processor containing DPDP-compliant clauses
- Annual compliance audit of the processor
- Data Principal notification of cross-border transfer

## 9. Penalties and Accountability

Non-compliance with this policy may result in:

- Financial penalties up to INR 250 crore (DPDP-2023, Section 27)
- Regulatory enforcement action by RBI
- Reputational damage and customer trust erosion
- Criminal liability for willful disclosure of personal data

## 10. Regulatory Mapping

This policy implements: DPDP-2023 Sections 4, 5, 6, 7, 8, 12, 13; DPDP Rules 2025 Regulations 3-8; RBI Master Direction on KYC (2024); PMLA 2002 record-keeping requirements.

## 11. Review Cycle

This policy is reviewed annually by the DPO and approved by the Board Risk Committee. All masking rules are tested monthly against the golden eval set to ensure zero false negatives in PII detection.
