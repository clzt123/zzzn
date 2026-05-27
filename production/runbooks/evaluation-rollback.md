# RCA Evaluation Framework — Rollback Procedure

**Version:** 1.0.0  
**Last Updated:** 2026-05-27  
**Risk Level:** Low (evaluation framework is fully isolated from production)

---

## 1. Isolation Verification

The evaluation framework is designed to be **completely isolated** from production runtime paths. Before any rollback action, verify isolation:

```bash
# Verify NO production code imports from evaluation/
grep -r "from evaluation" apps/ orchestrators/ services/ tools/ common/ api/ worker/ && echo "VIOLATION FOUND" || echo "ISOLATION VERIFIED"
```

Expected output: `ISOLATION VERIFIED`

```bash
# Verify evaluation schemas don't affect production schemas
python -c "
from schemas.rca import RCAAnalyzeResponse
print('Production schemas unaffected. __version__:', RCAAnalyzeResponse.__version__)
"
```

---

## 2. Full Removal (Cleanest Rollback)

If the evaluation framework must be completely removed:

```bash
# Step 1: Delete evaluation source
rm -rf evaluation/

# Step 2: Delete evaluation tests
rm -rf tests/evaluation/

# Step 3: Delete evaluation reports (if any)
rm -rf evaluation/reports/output/

# Step 4: Verify production still works
python -c "from orchestrators.rca_orchestrator.orchestrator import RCAOrchestrator; print('RCAOrchestrator OK')"
python -c "from prompts.guardrails.hallucination_detector import HallucinationDetector; print('HallucinationDetector OK')"
python -c "from schemas.rca import RCAAnalyzeResponse; print('RCAAnalyzeResponse OK')"

# Step 5: Run existing test suite to confirm no regressions
pytest tests/ --tb=no -q --ignore=tests/evaluation

# Step 6: Run anti-pattern scan
python scripts/anti_pattern_scan.py
```

All steps must pass with zero errors.

---

## 3. Disable-Only Rollback (Preserve Data)

If you want to keep the evaluation code but disable its execution path:

No disable step is needed. The evaluation framework has no background processes, no scheduled tasks, and no API endpoints. It runs exclusively via CLI invocation:

```bash
python -m evaluation.benchmark_runner
```

Simply stop running the command. The framework has zero runtime footprint when not explicitly invoked.

---

## 4. Partial Rollback (Component-Level)

### 4.1 Rollback Golden Cases Only

```bash
git checkout HEAD~1 -- evaluation/golden_cases/
python -c "from evaluation.golden_cases import GOLDEN_CASES; print(len(GOLDEN_CASES))"
```

### 4.2 Rollback Hallucination Scorer

```bash
git checkout HEAD~1 -- evaluation/hallucination/
python -c "from evaluation.hallucination.scorer import HallucinationScorer; print('Scorer restored')"
```

### 4.3 Rollback Regression Detector

```bash
git checkout HEAD~1 -- evaluation/regression/
python -c "from evaluation.regression.detector import RegressionDetector; print('Detector restored')"
```

### 4.4 Rollback Report Generator

```bash
git checkout HEAD~1 -- evaluation/reports/
python -c "from evaluation.reports.generator import ReportGenerator; print('Generator restored')"
```

### 4.5 Rollback Quality Gates

```bash
git checkout HEAD~1 -- evaluation/quality_gates/
python -c "from evaluation.quality_gates.engine import QualityGateEngine; print('Gates restored')"
```

### 4.6 Rollback Baseline Management

```bash
# Preserve snapshots before rollback
cp -r evaluation/baselines/store/ /tmp/baselines-backup/

git checkout HEAD~1 -- evaluation/baselines/
python -c "from evaluation.baselines.manager import BaselineManager; print('Baselines restored')"

# Restore snapshot data
cp /tmp/baselines-backup/* evaluation/baselines/store/
```

### 4.7 Rollback Vendor Adapters

```bash
git checkout HEAD~1 -- evaluation/vendors/
python -c "from evaluation.vendors.registry import LLMVendorRegistry; print('Vendors restored')"
```

### 4.8 Rollback Metrics Collector

```bash
git checkout HEAD~1 -- evaluation/metrics/
python -c "from evaluation.metrics.collector import BenchmarkMetricsCollector; print('Metrics restored')"
```

---

## 5. Recovery After Rollback

After any rollback:

```bash
# 1. Re-run evaluation benchmark to verify integrity
python -m evaluation.benchmark_runner --mode offline

# 2. Run evaluation tests
pytest tests/evaluation/ -v --tb=short

# 3. Run full test suite
pytest tests/ --tb=no -q

# 4. Verify anti-pattern scan clean
python scripts/anti_pattern_scan.py
```

---

## 6. Impact Assessment

| What | Impact of Removal |
|---|---|
| RCA orchestrator execution chain | NONE — evaluation imports from orchestrator, not vice versa |
| Production API endpoints | NONE — no evaluation routes exist |
| LLM service | NONE — EvaluationMockLLM is evaluation-only |
| HallucinationDetector / OutputGuard | NONE — evaluation wraps these, doesn't modify them |
| Database / Milvus / Neo4j | NONE — evaluation uses mock data in offline mode |
| Existing test suite | NONE — evaluation tests are in separate directory |
| CI/CD pipeline | Low — if benchmark step exists, it will fail; remove the step |
| Governance reports | Medium — historical JSON/MD reports lost if `evaluation/reports/output/` deleted |
| Baseline snapshots | Medium — snapshots lost if `evaluation/baselines/store/` deleted without backup |
| Grafana dashboard | Low — dashboard references dead metrics; remove `rca-quality.json` |
| Prometheus metrics | Low — stale metrics remain; no new data emitted after removal |

---

## 7. Governance

- **Rollback Authority:** AI Quality Governance lead or Platform Lead
- **Notification:** Inform team channel before rollback
- **Post-Rollback Review:** Document reason for rollback in postmortem
- **Baseline Preservation:** Export and archive last baseline before full removal

```bash
# Preserve baseline before removal
cp evaluation/reports/output/baseline.json ~/archived-baselines/baseline-$(date +%Y%m%d).json
```

---

*Rollback procedure maintained by AI Quality Governance. Review after every major release.*
