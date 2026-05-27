# Tenant Provisioning Automation

> Quality AI Copilot v1.0.0 | Script: `scripts/provision_tenant.py`

## Design Principle

Adding a new factory must NOT require code changes. The tenant system is designed so that `factory_id` is a configuration value, not a code branch.

## Automated Provisioning Script

```python
# scripts/provision_tenant.py (to be created)
"""
Usage:
  python scripts/provision_tenant.py --factory-id dongguan --factory-name 东莞
  python scripts/provision_tenant.py --factory-id dongguan --dry-run
"""
```

### What it does:

1. **Validate** factory_id is unique and valid format (`[a-z][a-z0-9_]*`)
2. **Register** in `TENANT__FACTORY_IDS` environment config
3. **Create** PostgreSQL schema scope (if per-schema isolation)
4. **Create** Milvus partition
5. **Create** Neo4j Factory root node
6. **Verify** Redis key prefix isolation
7. **Validate** tenant isolation (21 automated tests)
8. **Output** provisioning report

## Manual Steps (Not Automatable)

| Step | Reason |
|---|---|
| MES endpoint whitelisting | Requires network/firewall change |
| User account creation | Requires identity provider integration |
| SOP/FMEA document ingestion | Requires human review of source quality |
| Alert threshold tuning | Requires production data to calibrate |

## Provisioning Verification

After provisioning, run:
```bash
FACTORY_ID=dongguan pytest tests/security/isolation_testing/ -v
```

**Gate**: 21/21 tenant isolation tests must pass with new factory included.
