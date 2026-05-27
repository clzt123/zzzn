# Backup & Restore

**用途:** 数据库备份策略、恢复步骤和验证流程。

**Owner:** DBA + SRE Team

**备份策略:**

| 服务 | 类型 | 频率 | 保留 |
|------|------|------|------|
| PostgreSQL | pg_dump (full) | 每日 02:00 | 30 天 |
| PostgreSQL | WAL archiving | 持续 | 7 天 |
| Neo4j | neo4j-admin dump | 每日 03:00 | 30 天 |
| Milvus | milvus-backup | 每日 04:00 | 7 天 |
| MinIO | rclone sync | 每日 01:00 | 30 天 |
| Redis | AOF + RDB | 持续 | 不需要长期保留 |

**恢复验证:** 每月第一个周一执行恢复演练。

**Verification Checklist:**
- [ ] 最近一次备份 < 24h 前
- [ ] 最近一次恢复演练 < 30 天前
- [ ] 备份文件存储在不同物理位置
- [ ] 备份文件已加密

**待完成:**
- [ ] 自动化备份脚本
- [ ] 恢复验证自动化脚本
- [ ] 备份失败告警规则
