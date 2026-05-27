# Quality Gate Report

**Report ID**: GATE-RCA-EVAL-test  
**Environment**: staging  
**Overall Status**: **PASS**  

## Gates

| Gate | Value | Warning | Critical | Status |
|---|---|---|---|---|
| hallucination_rate | 0.100 | 0.25 | 0.35 | OK |
| citation_verification_rate | 0.750 | 0.6 | 0.45 | OK |
| regression_score | 0.000 | 3.0 | 5.0 | OK |
| synthetic_robustness_score | 0.880 | 0.75 | 0.6 | OK |
| tenant_isolation_verification | 1.000 | 1.0 | 1.0 | OK |

## Details

- **hallucination_rate**: Hallucination score 0.100 (critical=0.35, warning=0.25): PASS
- **citation_verification_rate**: Citation verification score 0.750 (critical=0.45, warning=0.6): PASS
- **regression_score**: Regression score 0.0% (critical=5.0%, warning=3.0%): PASS
- **synthetic_robustness_score**: Synthetic robustness score 0.880 (critical=0.6, warning=0.75): PASS
- **tenant_isolation_verification**: Tenant isolation passed: PASS

---

Quality Gates [staging]: PASS (5 passed, 0 warned, 0 failed)