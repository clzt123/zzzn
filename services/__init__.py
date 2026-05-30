"""服务层包，包含业务逻辑服务、LLM服务、RAG服务、图服务、MES适配器等核心模块。

本包提供了质量AI副驾驶系统的所有业务服务接口，采用服务-仓库模式（Service-Repository Pattern），
所有服务通过 UnitOfWork 管理数据库事务和资源生命周期。
"""
