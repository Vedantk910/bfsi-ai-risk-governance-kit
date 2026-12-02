# Chargeback Evidence & Dispute Resolution Policy

**Document ID:** POL-CB-EVID-2025-003
**Effective Date:** 2025-01-15
**Owner:** Payment Operations, BFSI Division
**Classification:** Internal Use Only

## 1. Purpose

This policy establishes evidence requirements and timelines for chargeback disputes in digital payment channels (UPI, cards, net banking). It ensures that all dispute resolutions are defensible under card network rules (Visa/Mastercard/RuPay) and RBI Master Directions on Digital Payments (2023).

## 2. Chargeback Categories

| Category | Description | Evidence Required | Time Limit |
|----------|-------------|-------------------|------------|
| CB-A | Fraud — unauthorized transaction | Transaction auth logs, device fingerprint, IP geolocation, customer denial statement | 45 days from event |
| CB-B | Goods/Services Not Received | Proof of delivery, tracking number, customer communication log | 60 days from event |
| CB-C | Goods/Services Defective | Quality inspection report, return receipt, customer complaint record | 30 days from event |
| CB-D | Duplicate Processing | System audit trail showing duplicate transaction IDs, reversal confirmation | 30 days from event |
| CB-E | Credit Not Processed | Settlement batch records, reconciliation ledger entries | 45 days from event |

## 3. Evidence Chain Requirements

Every chargeback response must contain a complete evidence chain:

### 3.1 Transaction Authentication Evidence

For fraud disputes (CB-A), the following evidence is mandatory:

1. **Device Fingerprint:** Unique device identifier at time of transaction
2. **IP Geolocation:** GPS coordinates or ISP-derived location matching customer registered address
3. **Biometric/PIN Confirmation:** Log entry confirming successful biometric or PIN authentication
4. **Velocity Check Result:** Pre-transaction velocity check outcome (pass/fail/stage_up)
5. **Risk Score:** Co-pilot risk score at time of transaction with confidence interval

### 3.2 Merchant Evidence

For goods/services disputes (CB-B, CB-C):

1. **Invoice/Receipt:** Itemized invoice with merchant details, date, amount
2. **Delivery Proof:** Signed delivery acknowledgment OR digital delivery confirmation with timestamp
3. **Customer Communication:** Email/SMS/chat log showing customer engagement pre- and post-transaction
4. **Return/Cancellation Record:** If applicable, proof of return initiation and processing

### 3.3 System Audit Trail

All evidence must reference a resolvable source context:

- Transaction ID must map to a specific row in the settlement ledger
- Device fingerprint must resolve to a known device registration event
- IP address must resolve to a geolocation lookup result within the same session

## 4. Co-Pilot Evidence Citation Rules

The investigation co-pilot must:

1. Cite evidence IDs using the format `EVID-NNN` where NNN maps to a verifiable source record
2. Never fabricate or hallucinate evidence IDs — every cited ID must exist in the source system
3. When evidence is missing, recommend STEP_UP rather than auto-clearing
4. Flag any evidence that references a superseded policy version as stale

### 4.1 Stale Evidence Detection

A citation is stale if it references:
- A policy threshold value that differs from the current `policy_in_force` snapshot
- A merchant category code (MCC) that has been updated since the transaction date
- A card network rule version that was superseded before the dispute filing date

## 5. Escalation Matrix

| Severity | Response SLA | Approver | Notification |
|----------|-------------|----------|--------------|
| High (amount > INR 5L or sanctioned entity involved) | 2 hours | Head of Payment Ops + DPO | CFO, Compliance |
| Medium (amount INR 1L-5L) | 24 hours | Senior Dispute Analyst | Compliance |
| Low (amount < INR 1L) | 72 hours | Dispute Analyst | Auto-log only |

## 6. Regulatory Mapping

This policy implements RBI Master Direction on Digital Payments (2023) Section 12 (chargeback and dispute resolution obligations), Visa Core Rules Chapter 5 (representment), and Mastercard Rulebook Section 3 (dispute resolution).

## 7. Review Cycle

Evidence requirements are reviewed quarterly against evolving card network rule changes. The co-pilot's evidence validation logic is re-tested monthly against the golden eval set.
