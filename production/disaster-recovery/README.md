# Disaster Recovery

**用途:** 灾难恢复计划和跨区域故障切换流程。

**Owner:** SRE Lead + Infrastructure Team

**触发条件:**
- 整个数据中心不可用
- 主数据库损坏且无法从备份恢复
- 基础设施级攻击或勒索软件事件

**RPO (Recovery Point Objective):** < 1 hour
**RTO (Recovery Time Objective):** < 4 hours

**恢复优先级:**
1. PostgreSQL (业务数据)
2. Neo4j (知识图谱)
3. Milvus (向量索引)
4. Redis (缓存，可重建)
5. MinIO (文件存储)

**Verification Checklist:**
- [ ] 备份文件可恢复性每季度验证
- [ ] DR 方案每半年演练一次
- [ ] 恢复脚本已验证可运行
- [ ] 备用环境已配置并定期同步

**待完成:**
- [ ] 定义 DR 站点 (备选数据中心)
- [ ] 编写数据库恢复详细步骤
- [ ] 编写 DNS 切换流程
- [ ] 定义恢复演练时间表
