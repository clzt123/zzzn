# Resume Edition — Interview Preparation Package

This directory contains all materials needed to present the Quality AI Copilot project in job interviews. Each document is designed to be read independently — pick what you need based on the interview stage.

---

## Quick Navigation

### If You Have 5 Minutes Before an Interview
→ [REALISM-FREEZE.md](REALISM-FREEZE.md) — the one document to read. Contains the 90-second pitch, honest boundaries, and defensive Q&A.

### If You're Facing Tough Questions (Interview Defense)
→ [interview-defense.md](interview-defense.md) — 5 hardest questions with verbatim answers
→ [interview-boundaries.md](interview-boundaries.md) — what's real vs. designed vs. doesn't exist
→ [what-i-would-cut.md](what-i-would-cut.md) — showing engineering judgment (what to delete in a team project)
→ [why-this-is-not-overengineered.md](why-this-is-not-overengineered.md) — business-scenario justification for every technology

### If You're Writing Your Resume
→ [resume/project-summary.md](resume/project-summary.md) — 500-word project description
→ [resume/resume-bullets.md](resume/resume-bullets.md) — STAR-format bullet points
→ [resume/final-positioning.md](resume/final-positioning.md) — job fit analysis by role type

### If You're Preparing Interview Stories
→ [resume/interview-deep-dives.md](resume/interview-deep-dives.md) — 20 common Q&A pairs
→ [resume/architecture-story.md](resume/architecture-story.md) — STAR narrative (Situation → Task → Action → Result)
→ [engineering-mistakes.md](engineering-mistakes.md) — 7 real engineering problems (the strongest interview material)
→ [engineering-tradeoffs.md](engineering-tradeoffs.md) — 7 architecture decision records

### If You're Preparing a Demo
→ [interview-demo-flow.md](interview-demo-flow.md) — 20-minute live demo script
→ [demo/demo-script.md](demo/demo-script.md) — 5-minute condensed version
→ [demo/sample-queries.md](demo/sample-queries.md) — API/Cypher/SQL/Milvus example queries

### If You Need Architecture Deep Dives
→ [architecture/system-design.md](architecture/system-design.md) — full system design
→ [architecture/backend-architecture.md](architecture/backend-architecture.md) — layered backend architecture
→ [architecture/ai-orchestration.md](architecture/ai-orchestration.md) — LangGraph multi-agent orchestration
→ [architecture/deployment-topology.md](architecture/deployment-topology.md) — K8s topology (design-level, not deployed)

### If You Need Numbers
→ [metrics/benchmark-summary.md](metrics/benchmark-summary.md) — performance benchmarks
→ [metrics/evaluation-results.md](metrics/evaluation-results.md) — 7-dimension evaluation framework results

### If You Need Business Context
→ [business-value.md](business-value.md) — 5 problems solved + expected benefits
→ [resume/reality_constraints.md](resume/reality_constraints.md) — technology emphasis guidance

---

## Document Map

```
resume_edition/
├── README.md                          ← you are here
├── REALISM-FREEZE.md                  ← ★ START HERE — honest boundaries + interview defense
├── business-value.md
├── engineering-tradeoffs.md
├── engineering-mistakes.md
├── interview-demo-flow.md
├── interview-defense.md               ← the 5 hardest interview questions, verbatim answers
├── interview-boundaries.md            ← Tier 1/2/3: real vs designed vs doesn't exist
├── what-i-would-cut.md                ← engineering judgment: what to delete in a team project
├── why-this-is-not-overengineered.md  ← business-scenario justification for every technology
├── architecture/
│   ├── system-design.md
│   ├── backend-architecture.md
│   ├── ai-orchestration.md
│   └── deployment-topology.md
├── resume/
│   ├── project-summary.md
│   ├── resume-bullets.md
│   ├── interview-stories.md
│   ├── interview-deep-dives.md
│   ├── architecture-story.md
│   ├── tech-stack.md
│   ├── final-positioning.md
│   └── reality_constraints.md
├── demo/
│   ├── demo-script.md
│   └── sample-queries.md
└── metrics/
    ├── benchmark-summary.md
    └── evaluation-results.md
```

---

## Key Numbers (for quick reference)

| Metric | Value |
|--------|-------|
| Python files | ~600 |
| Tests | ~1,400 (1,399 passed, 19 skipped) |
| LangGraph agents | 5 |
| RCA traversal | 420ms (6-hop) |
| RAG search | 180ms (top-10) |
| Classification accuracy | 96.8% |
| SSE concurrent connections | 500+ |
| Evaluation dimensions | 7 |
| Engineering problems documented | 7 |
| Interview docs | 26 |

---

## Honest Scope Statement

This is a personal engineering project. All core AI components are functional and tested (Docker Compose). Kubernetes deployment manifests and CI/CD pipeline are designed but not deployed to a production cloud environment. Read [REALISM-FREEZE.md](REALISM-FREEZE.md) Part C.4 for the full honest boundary.
