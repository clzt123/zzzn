# Evaluation Governance Policy

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27
> Owner: AI Quality Team | Review: Quarterly

## Purpose

This policy establishes the governance framework for the RCA Evaluation Framework, ensuring that every change to the AI copilot is systematically evaluated for quality regression before reaching production.

## Scope

- All changes to `orchestrators/rca_orchestrator/`, `services/llm_service.py`, `services/model_router.py`, `tools/`, and prompt templates
- All LLM model version changes or vendor switches
- All schema changes that affect RCA output structure
- All tool additions or modifications

## Governance Principles

1. **Every Change Gets Evaluated** — CI must run the evaluation benchmark on every PR affecting the scope above
2. **No Regression Without Review** — Quality gate failures in production block deployment
3. **Baseline Before Change** — Every significant change creates a baseline snapshot before merge
4. **Drift Is Actionable** — Drift trends that degrade for 3 consecutive runs trigger investigation
5. **Isolation Is Mandatory** — The evaluation framework must remain importable from zero production code

## Quality Gates

| Gate | Staging Threshold | Production Threshold | Comparison |
|------|-------------------|----------------------|------------|
| Hallucination Rate | warn > 0.25, critical > 0.35 | warn > 0.20, critical > 0.30 | GT (lower is better) |
| Citation Verification | warn < 0.60, critical < 0.45 | warn < 0.70, critical < 0.55 | LT (higher is better) |
| Regression Score | warn > 3.0%, critical > 5.0% | warn > 1.0%, critical > 3.0% | GT |
| Synthetic Robustness | warn < 0.75, critical < 0.60 | warn < 0.80, critical < 0.70 | LT (higher is better) |
| Tenant Isolation | must pass (1.0) | must pass (1.0) | LT (lower fails) |

## Roles

| Role | Responsibility |
|------|---------------|
| AI Quality Lead | Approves quality gate overrides, sets thresholds |
| Release Manager | Executes go/no-go based on gate status |
| ML Engineer | Investigates degradations, tunes models |
| Platform Engineer | Maintains CI integration, dashboard health |

## Reporting Cadence

- **Per-PR**: Automated gate comment on PR
- **Weekly**: Drift analysis report to AI Quality channel
- **Monthly**: Baseline review and threshold calibration
- **Quarterly**: Full governance policy review

## Isolation Verification

Before every release, verify:
```bash
grep -r "from evaluation" apps/ orchestrators/ services/ tools/ common/ api/ worker/ || echo "ISOLATION VERIFIED"
```

Any production import from `evaluation/` is a blocking violation.
