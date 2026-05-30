"""services/base.py — BaseService with ServiceContext"""
from dataclasses import dataclass
from common.uow.base import UnitOfWork


@dataclass
class ServiceContext:
    """服务上下文，封装当前请求的工厂、用户和角色信息。

    Attributes:
        factory_id: 工厂标识符。
        user_id: 用户标识符。
        user_role: 用户角色（如 admin、operator、viewer）。
    """
    factory_id: str
    user_id: str
    user_role: str


class BaseService:
    """服务基类，提供 UnitOfWork 和 ServiceContext 的通用访问。

    所有业务服务的父类，封装了工作单元（UnitOfWork）和服务上下文（ServiceContext），
    子类通过 self.repos 访问所有仓库实例。

    Attributes:
        uow: 工作单元实例，管理事务和仓库集合。
        context: 服务上下文，包含当前请求的工厂、用户和角色信息。
        factory_id: 当前工厂标识符（从 context 中提取）。
    """

    def __init__(self, uow: UnitOfWork, context: ServiceContext):
        """初始化服务基类。

        Args:
            uow: 工作单元实例。
            context: 服务上下文。
        """
        self.uow = uow
        self.context = context
        self.factory_id = context.factory_id

    @property
    def repos(self):
        """获取当前工作单元关联的所有仓库。

        Returns:
            UnitOfWork 的 repositories 属性，提供对所有数据仓库的访问。
        """
        return self.uow.repositories
