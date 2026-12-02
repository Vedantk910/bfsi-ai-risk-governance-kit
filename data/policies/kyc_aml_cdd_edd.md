# KYC, AML, CDD & EDD Policy

**Document ID:** POL-KYC-AML-2025-002
**Effective Date:** 2025-01-15
**Owner:** Compliance Department, BFSI Division
**Classification:** Internal Use Only

## 1. Purpose

This policy governs Customer Due Diligence (CDD), Enhanced Due Diligence (EDD), and Anti-Money Laundering (AML) screening for all customer onboarding and ongoing relationship management in the BFSI division. It implements the Prevention of Money Laundering Act (PMLA) 2002, FATF recommendations, and RBI master directions on KYC.

## 2. Customer Risk Rating (CRR) Framework

All customers are assigned a risk rating at onboarding:

| Risk Level | Criteria | Review Frequency |
|------------|----------|------------------|
| Low | Salaried employee with verified income; no PEP connection; domestic transactions only | Annual |
| Medium | Self-employed; cross-border transactions < INR 10L/year; no sanctions hit | Semi-annual |
| High | Politically Exposed Person (PEP); cross-border transactions > INR 10L/year; high-risk jurisdiction | Quarterly |
| Critical | Sanctioned entity match; confirmed adverse media; regulatory enforcement action | Monthly / Immediate |

## 3. CDD Requirements

Minimum CDD data collection for every customer:

1. **Identity Verification:** Government-issued photo ID (Aadhaar, Passport, Voter ID, Driving License)
2. **Address Verification:** Utility bill, bank statement, or rental agreement dated within last 3 months
3. **Beneficial Ownership:** For entities, identify all persons with >10% ownership interest
4. **Purpose of Account:** Document stated purpose and expected transaction patterns
5. **Source of Funds:** For transactions >INR 5,00,000 per month, obtain source of funds documentation

### 3.1 Aadhaar-Specific Rules

- Aadhaar number must be masked in all co-pilot UI displays (minimum 8 digits hidden, show last 4 only)
- UIDAI verification is mandatory for new accounts; e-KYC via OTP or biometric
- No raw Aadhaar number shall appear in any log file, transcript, or API payload
- Aadhaar-based authentication logs retained for maximum 6 months

### 3.2 PAN-Specific Rules

- PAN must follow format [A-Z]{5}[0-9]{4}[A-Z]
- PAN-Aadhaar linking mandatory for accounts >INR 50,000 cumulative transactions
- Invalid PAN detected during onboarding triggers immediate STEP_UP to compliance officer

## 4. Enhanced Due Diligence (EDD) Triggers

EDD is mandatory when any of the following conditions exist:

1. Customer is classified as PEP (domestic or foreign)
2. Customer operates in a high-risk jurisdiction (FATF black/grey list)
3. Complex ownership structure with nominees or shell companies
4. Unusual transaction patterns not consistent with stated business purpose
5. Adverse media hit identified through screening
6. Relationship involves non-face-to-face onboarding without additional verification

### 4.1 EDD Documentation Requirements

For each EDD case, the investigator must document:

- Full name, DOB, nationality, occupation of the beneficial owner(s)
- Nature and purpose of the proposed or intended banking relationship
- Source of wealth documentation (audited financials, property documents, inheritance records)
- Source of funds for the specific transaction(s) in question
- Senior management approval record (signed by MD/Director level)

## 5. Ongoing Monitoring

### 5.1 Transaction Monitoring Rules

| Rule | Condition | Action |
|------|-----------|--------|
| KYC-T1 | Single transaction >INR 10,00,000 | Report to FIU-IND within 7 days |
| KYC-T2 | Structuring: multiple transactions just below INR 10,00,000 threshold within 7 days | BLOCK + file STR |
| KYC-T3 | Rapid movement of funds: receive then transfer within 2 hours across 3+ accounts | STEP_UP + EDD review |
| KYC-T4 | Cash deposit pattern inconsistent with declared income profile | STEP_UP + CDD refresh |

### 5.2 Periodic Review

- Low risk: annual review
- Medium risk: semi-annual review
- High risk: quarterly review
- Critical: monthly review or upon any triggering event

## 6. Adverse Media Screening

All customers are screened against:

- RBI master directory of defaulters
- ED complaint database
- International sanctions lists (UN, OFAC, EU)
- Reputable news sources for fraud, money laundering, terrorist financing allegations

Adverse media hits trigger an automatic STEP_UP recommendation. The co-pilot must cite the specific source, date, and nature of the adverse finding.

## 7. Record Retention

KYC documents, CDD/EDD files, transaction records, and screening results are retained for minimum 10 years after the business relationship ends, per PMLA Rule 9(5).

## 8. Regulatory Mapping

This policy maps to: PMLA 2002 Sections 11-12; FATF Recommendation 10; RBI Master Direction on KYC (2024); DPDP-2023 Section 5 (data minimisation for identity documents).
