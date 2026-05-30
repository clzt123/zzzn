"""models 包 -- SQLAlchemy ORM 模型层。

本包包含系统所有的数据库ORM模型定义，遵循以下设计原则：
- 所有业务模型继承自 BaseModel，自动获得 UUID 主键、时间戳和工厂隔离字段
- 按业务实体拆分为独立模块（User, Defect, WorkOrder, CAPA 等）
- 使用 SQLAlchemy 2.0 声明式映射风格，支持异步操作

模块列表：
- base: ORM 基础类（Base, BaseModel, TimestampMixin, FactoryMixin）
- user: 用户模型
- defect: 缺陷模型
- workorder: 工单模型
- capa: 纠正与预防措施模型
- inspection: 检验记录模型
- equipment: 设备模型
- material: 物料模型
- batch: 批次模型
- product: 产品模型
- fmea: FMEA 模型
- complaint: 客户投诉模型
- audit_log: 审计日志模型
"""
from models.base import Base, BaseModel, TimestampMixin, FactoryMixin
from models.user import User
from models.defect import Defect
from models.workorder import WorkOrder
from models.capa import CAPA
from models.inspection import InspectionRecord
from models.equipment import Equipment
from models.material import Material
from models.batch import Batch
from models.product import Product
from models.fmea import FMEA
from models.complaint import CustomerComplaint
from models.audit_log import AuditLog

__all__ = [
    "Base", "BaseModel", "TimestampMixin", "FactoryMixin",
    "User", "Defect", "WorkOrder", "CAPA", "InspectionRecord",
    "Equipment", "Material", "Batch", "Product",
    "FMEA", "CustomerComplaint", "AuditLog",
]
