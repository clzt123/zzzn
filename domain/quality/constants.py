"""domain/quality/constants.py — 工业制造质量管理领域常量定义。

本模块定义了系统中使用的各类硬编码常量，包括分页限制、缓存过期时间、
根因分析深度、图遍历深度、告警回溯天数和批次追溯深度等。
"""

DEFAULT_MAX_LIMIT: int = 100
"""默认最大分页/查询限制条数。"""

DEFAULT_CACHE_TTL_SECONDS: int = 300
"""默认缓存过期时间（秒），即5分钟。"""

MAX_RCA_DEPTH: int = 5
"""根因分析(RCA)最大递归深度。"""

MAX_GRAPH_TRAVERSAL_DEPTH: int = 5
"""知识图谱最大遍历深度。"""

DEFAULT_ALERT_LOOKBACK_DAYS: int = 7
"""告警回溯默认天数。"""

MAX_BATCH_TRACE_DEPTH: int = 3
"""批次追溯最大深度。"""
