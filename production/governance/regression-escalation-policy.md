# Regression Escalation Policy

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Escalation Tiers

### Tier 1: Warning (Automated)
**Trigger**: One or more quality gates in "warn" status in staging.
**Action**:
- Automated PR comment with warn details
- No human action required, but reviewer must acknowledge
- Drift metric recorded for trend analysis

### Tier 2: Staging Failure (Automated)
**Trigger**: One or more quality gates in "fail" status in staging.
**Action**:
- CI pipeline fails (exit code 1)
- PR merge blocked
- Notification to AI Quality channel
- Required: root cause analysis within the PR

### Tier 3: Production Degradation (On-call)
**Trigger**: Production benchmark shows regression vs active baseline.
**Severity**: Sev-2 (within business hours) if isolated to one gate; Sev-1 (immediate) if multiple gates fail.
**Action**:
- Page AI Quality on-call
- Assess whether to rollback (decision within 30 minutes)
- If regression delta > 5%: automatic rollback recommended
- Create incident ticket

### Tier 4: Baseline Drift Alarm (Scheduled)
**Trigger**: 3 consecutive drift analyses show DEGRADING trend for any metric.
**Action**:
- Weekly review with ML Engineering
- Investigate root cause: model drift? tool regression? data quality?
- Decision: recalibrate thresholds, update golden cases, or tune model

## Auto-Rollback Triggers

Automatic rollback is triggered when ALL of:
1. Production quality gate "fail" status
2. Regression delta > 5% vs active baseline
3. Degradation confirmed by second benchmark run (reproducibility check)

Rollback process:
1. Deploy previous known-good version
2. Rollback baseline to previous active: `python -m evaluation.baselines.manager rollback --id <previous>`
3. Notify stakeholders
4. Incident post-mortem

## Escalation Contacts

| Role | Contact | Response Time |
|------|---------|--------------|
| AI Quality Lead | [TBD] | Sev-1: 15 min, Sev-2: 2 hours |
| Release Manager | [TBD] | Sev-1: 30 min |
| ML Engineering | [TBD] | Sev-2: 4 hours |
| Platform On-call | [TBD] | Sev-1: 15 min |

## Communication Template

```
RCA QUALITY ALERT — [SEVERITY] [GATE NAME]

Baseline: [snapshot_id]
Current: [report_id]
Delta: [metric change]

Status: [PASS/WARN/FAIL]
Action: [ROLLBACK/INVESTIGATE/ACKNOWLEDGE]
Owner: [name]
```
