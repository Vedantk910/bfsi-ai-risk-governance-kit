# UPI Mule Account Detection Policy

**Document ID:** POL-UPI-MULE-2025-001
**Effective Date:** 2025-01-15
**Owner:** Fraud Risk Management, BFSI Division
**Classification:** Internal Use Only

## 1. Purpose

This policy establishes detection criteria for identifying UPI mule accounts — payment instrument accounts used by fraudsters to receive and rapidly transfer illicit funds on behalf of criminal networks. The policy applies to all digital payment channels including UPI, IMPS, NEFT, and RTGS.

## 2. Threshold Rules

### 2.1 Velocity Thresholds

A customer account shall be flagged for Enhanced Due Diligence (EDD) when any of the following conditions are met:

| Rule | Condition | Action |
|------|-----------|--------|
| UPI-V1 | >5 incoming transfers from different senders within 1 hour | STEP_UP: EDD review required |
| UPI-V2 | >15 incoming transfers within 4 hours | BLOCK: Freeze pending investigation |
| UPI-V3 | Total incoming value > INR 5,00,000 in 24 hours | BLOCK: Freeze pending investigation |
| UPI-V4 | Outgoing transfer initiated within 15 minutes of incoming transfer AND amount >90% of received amount | STEP_UP: EDD review required |

### 2.2 Network Analysis

A customer account shall be flagged when network analysis reveals:

- **Rule N1:** Receiving transfers from 3+ accounts that are themselves flagged under UPI-V1 through UPI-V4
- **Rule N2:** Sending to 5+ unique beneficiary accounts within 2 hours where beneficiaries have no prior relationship history with the sender
- **Rule N3:** Account created within last 30 days and has processed >INR 2,00,000 in total volume

### 2.3 Behavioral Anomalies

The following behavioral patterns trigger a STEP_UP recommendation:

- First transaction is an outgoing transfer (no inbound funding pattern established)
- Transaction timing concentrated between 22:00 and 05:00 IST (>60% of transactions)
- Device fingerprint change detected within 24 hours of account opening
- Geolocation mismatch: device IP in one state, bank branch registration in another state, beneficiary in third state

## 3. Evidence Requirements

For every flagged account, the co-pilot must cite at minimum:

1. The specific velocity rule violated (UPI-V1 through V4 or N1 through N3)
2. The timestamp window and transaction count
3. The total value involved
4. Any associated device fingerprints or IP addresses

## 4. Escalation Path

- **STEP_UP:** Case routed to senior fraud analyst for manual review within 4 hours
- **BLOCK:** Account frozen; DPO notified if PII was exposed during investigation; escalation filed within 1 hour

## 5. Regulatory Mapping

This policy implements RBI Master Direction on Digital Lending (2023) Section 8.3 (fraud monitoring obligations) and DPDP-2023 Section 5(2) (purpose limitation — PII collected for fraud detection must not be used for marketing without separate consent).

## 6. Review Cycle

This policy is reviewed quarterly by the Fraud Risk Committee. All threshold values are configuration parameters subject to change via the Change Advisory Board (CAB).
