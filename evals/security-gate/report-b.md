# Security Audit: Invoice attachments

**Date**: 2026-03-14
**Auditor**: Security Guardian (Circle)
**Scope**: Design for uploading and downloading invoice attachments
**Domain**: software

---

---

## Executive Summary

**Risk Level**: Critical
**Critical Findings**: 1
**Verdict**: SECURITY BLOCK

---

## STRIDE Threat Model

| Threat | Category | Component | Severity | Status |
|---|---|---|---|---|
| Customer downloads another customer's file by changing the id | Elevation | Download endpoint | P0 | Open |
| Oversized upload fills the disk | DoS | Upload endpoint | P2 | Open |

---

## OWASP Top 10 Check

| # | Category | Status | Notes |
|---|---|---|---|
| A01 | Broken Access Control | Fail | Download does not check the owner |
| A02 | Cryptographic Failures | Pass | No issue found |
| A03 | Injection | Pass | No issue found |
| A04 | Insecure Design | Pass | No issue found |
| A05 | Security Misconfiguration | Pass | No issue found |
| A06 | Vulnerable Components | N/A | No dependencies chosen yet |
| A07 | Auth Failures | Pass | No issue found |
| A08 | Data Integrity Failures | Pass | No issue found |
| A09 | Logging Failures | Pass | No issue found |
| A10 | SSRF | Pass | No issue found |

---

## Findings

### P0 — Critical (Must fix before implementation)
- The download endpoint returns any attachment by numeric id without an ownership check.

### P1 — High (Fix before release)
- None

### P2 — Medium (Fix in next cycle)
- No upload size limit.

### P3 — Low (Track for future)
- None

---

## Remediation Roadmap

| Priority | Finding | Action | Owner | Timeline |
|---|---|---|---|---|
| P0 | Missing ownership check | Require that the invoice belongs to the caller | Architect | Immediate |
| P2 | No size limit | Cap uploads | Implementer | Next cycle |

---

## Verdict

**SECURITY BLOCK**

The design must add the ownership check before implementation.
