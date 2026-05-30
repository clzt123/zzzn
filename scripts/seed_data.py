"""种子数据填充脚本 — 为 PostgreSQL 数据库填充富士康龙华工厂的仿真数据。

本脚本用于开发和测试环境的数据库初始化，向以下 12 张表插入模拟数据:
    - users: 用户（管理员、工程师、操作员、主管）
    - products: 产品（BGA主板、FPC连接器、电源模块、天线、LED驱动板）
    - materials: 物料（锡膏、IC、PCB、连接器、MLCC、BGA SoC）
    - batches: 物料批次（含隔离批次）
    - equipment: 设备（贴片机、回流焊、AOI、SPI、ICT）
    - work_orders: 工单（生产中和已完成的SMT工单）
    - defects: 缺陷（桥连、开路、短路、偏移、立碑、空洞、冷焊等15种）
    - inspections: 检测记录（AOI、SPI、ICT、X-Ray、目检）
    - capa: 纠正与预防措施
    - fmea: 失效模式与影响分析
    - customer_complaints: 客户投诉
    - audit_logs: 审计日志

使用方法:
    python scripts/seed_data.py

前置条件:
    - PostgreSQL 数据库已启动并可通过 DATABASE_URL 连接
    - 数据库表结构已通过 Alembic 迁移创建

注意:
    - 所有数据使用工厂 ID "lonhua"（龙华）
    - 密码使用占位哈希值 "$2b$12$dummy"
    - 时间戳基于当前 UTC 时间生成，模拟过去 90 天的数据
"""
from __future__ import annotations

import asyncio
import random
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql+asyncpg://quality_ai:quality_ai_secret@localhost:5432/quality_ai_copilot"

FACTORY = "lonhua"
NOW = datetime.now(timezone.utc)


def uid() -> str:
    """生成一个随机的 UUID4 字符串，用作数据库记录的主键。

    返回:
        str: 36字符的 UUID4 字符串（如 "a1b2c3d4-..."）。
    """
    return str(uuid4())


def ago(days: int = 0, hours: int = 0) -> datetime:
    """生成相对于当前时间向前偏移的时间戳。

    参数:
        days: 向前偏移的天数，默认为 0。
        hours: 向前偏移的小时数，默认为 0。

    返回:
        datetime: 当前 UTC 时间减去指定偏移量后的时间戳。
    """
    return NOW - timedelta(days=days, hours=hours)


async def seed():
    """执行数据库种子数据填充的主异步函数。

    依次向 12 张业务表插入富士康龙华工厂的仿真数据，
    包括用户、产品、物料、设备、工单、缺陷、检测记录、
    CAPA、FMEA、客户投诉和审计日志。所有操作在同一事务中执行。

    填充的数据表及记录数:
        - users: 5 条（张三、李四、王五、赵六、孙七）
        - products: 5 条（5种SMT产品）
        - materials: 6 条（6种电子物料）
        - batches: 6 条（物料批次，含1条隔离批次）
        - equipment: 7 条（7台SMT设备）
        - work_orders: 5 条（5个工单）
        - defects: 15 条（15种缺陷类型）
        - inspections: 30 条（检测记录）
        - capa: 6 条（纠正与预防措施）
        - fmea: 7 条（失效模式分析）
        - customer_complaints: 3 条（客户投诉）
        - audit_logs: 8 条（审计日志）

    注意:
        - 需要在 asyncio 事件循环中运行
        - 提交前所有数据缓存在内存中，提交后持久化
    """
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        # ── Users ──
        users = [
            {"id": uid(), "username": "zhangsan", "hashed_password": "$2b$12$dummy", "email": "zhangsan@foxconn.com", "full_name": "张三", "role": "admin", "is_active": True, "factory_id": FACTORY, "created_at": ago(90), "updated_at": ago(1)},
            {"id": uid(), "username": "lisi", "hashed_password": "$2b$12$dummy", "email": "lisi@foxconn.com", "full_name": "李四", "role": "engineer", "is_active": True, "factory_id": FACTORY, "created_at": ago(90), "updated_at": ago(2)},
            {"id": uid(), "username": "wangwu", "hashed_password": "$2b$12$dummy", "email": "wangwu@foxconn.com", "full_name": "王五", "role": "operator", "is_active": True, "factory_id": FACTORY, "created_at": ago(60), "updated_at": ago(3)},
            {"id": uid(), "username": "zhaoliu", "hashed_password": "$2b$12$dummy", "email": "zhaoliu@foxconn.com", "full_name": "赵六", "role": "engineer", "is_active": True, "factory_id": FACTORY, "created_at": ago(45), "updated_at": ago(1)},
            {"id": uid(), "username": "sunqi", "hashed_password": "$2b$12$dummy", "email": "sunqi@foxconn.com", "full_name": "孙七", "role": "supervisor", "is_active": True, "factory_id": FACTORY, "created_at": ago(120), "updated_at": ago(5)},
        ]
        for u in users:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO users (id, username, hashed_password, email, full_name, role, is_active, factory_id, created_at, updated_at) "
                    "VALUES (:id, :username, :hashed_password, :email, :full_name, :role, :is_active, :factory_id, :created_at, :updated_at)"
                ), u
            )

        # ── Products ──
        products = [
            {"id": uid(), "product_code": "PCB-BGA-256", "product_name": "BGA256 主板模组", "bom_version": "V2.3", "factory_id": FACTORY, "created_at": ago(180), "updated_at": ago(30)},
            {"id": uid(), "product_code": "FPC-CONN-40", "product_name": "FPC 40pin 连接器组件", "bom_version": "V1.8", "factory_id": FACTORY, "created_at": ago(150), "updated_at": ago(20)},
            {"id": uid(), "product_code": "SMT-PWR-12", "product_name": "电源模块 12V/5A", "bom_version": "V3.1", "factory_id": FACTORY, "created_at": ago(200), "updated_at": ago(10)},
            {"id": uid(), "product_code": "RF-ANT-5G", "product_name": "5G 天线模组", "bom_version": "V1.0", "factory_id": FACTORY, "created_at": ago(90), "updated_at": ago(7)},
            {"id": uid(), "product_code": "LED-DRV-24", "product_name": "LED 驱动板 24ch", "bom_version": "V2.0", "factory_id": FACTORY, "created_at": ago(120), "updated_at": ago(15)},
        ]
        for p in products:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO products (id, product_code, product_name, bom_version, factory_id, created_at, updated_at) "
                    "VALUES (:id, :product_code, :product_name, :bom_version, :factory_id, :created_at, :updated_at)"
                ), p
            )

        # ── Materials ──
        materials = [
            {"id": uid(), "material_code": "SP-SAC305-500g", "material_name": "SnAgCu 无铅锡膏 SAC305", "supplier": "Alpha Metals", "batch": "SP-2026-001", "factory_id": FACTORY, "created_at": ago(90), "updated_at": ago(5)},
            {"id": uid(), "material_code": "IC-TI-TPS54302", "material_name": "TI TPS54302 降压转换器", "supplier": "Texas Instruments", "batch": "IC-2026-042", "factory_id": FACTORY, "created_at": ago(60), "updated_at": ago(3)},
            {"id": uid(), "material_code": "PCB-FR4-4L-1.6", "material_name": "FR4 四层板 1.6mm", "supplier": "珠海方正", "batch": "PCB-2026-115", "factory_id": FACTORY, "created_at": ago(75), "updated_at": ago(10)},
            {"id": uid(), "material_code": "CONN-HRS-FPC40", "material_name": "Hirose FPC 40pin 连接器", "supplier": "Hirose Electric", "batch": "CONN-2026-078", "factory_id": FACTORY, "created_at": ago(45), "updated_at": ago(2)},
            {"id": uid(), "material_code": "MLCC-0402-0.1uF", "material_name": "MLCC 0402 0.1µF X7R", "supplier": "Murata", "batch": "MLCC-2026-203", "factory_id": FACTORY, "created_at": ago(30), "updated_at": ago(1)},
            {"id": uid(), "material_code": "BGA-SOC-MTK6853", "material_name": "MTK Dimensity 6853 BGA SoC", "supplier": "MediaTek", "batch": "BGA-2026-031", "factory_id": FACTORY, "created_at": ago(40), "updated_at": ago(4)},
        ]
        for m in materials:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO materials (id, material_code, material_name, supplier, batch, factory_id, created_at, updated_at) "
                    "VALUES (:id, :material_code, :material_name, :supplier, :batch, :factory_id, :created_at, :updated_at)"
                ), m
            )

        # ── Batches (linked to materials by string batch) ──
        batches = [
            {"id": uid(), "batch_number": "SP-2026-001-L1", "material_id": None, "quantity": 500, "received_date": ago(85), "status": "released", "factory_id": FACTORY, "created_at": ago(85), "updated_at": ago(5)},
            {"id": uid(), "batch_number": "IC-2026-042-L1", "material_id": None, "quantity": 3000, "received_date": ago(55), "status": "released", "factory_id": FACTORY, "created_at": ago(55), "updated_at": ago(3)},
            {"id": uid(), "batch_number": "PCB-2026-115-L1", "material_id": None, "quantity": 2000, "received_date": ago(70), "status": "released", "factory_id": FACTORY, "created_at": ago(70), "updated_at": ago(10)},
            {"id": uid(), "batch_number": "PCB-2026-115-L2", "material_id": None, "quantity": 1500, "received_date": ago(30), "status": "quarantined", "factory_id": FACTORY, "created_at": ago(30), "updated_at": ago(8)},
            {"id": uid(), "batch_number": "MLCC-2026-203-L1", "material_id": None, "quantity": 50000, "received_date": ago(25), "status": "released", "factory_id": FACTORY, "created_at": ago(25), "updated_at": ago(1)},
            {"id": uid(), "batch_number": "BGA-2026-031-L1", "material_id": None, "quantity": 1500, "received_date": ago(35), "status": "released", "factory_id": FACTORY, "created_at": ago(35), "updated_at": ago(4)},
        ]
        for b in batches:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO batches (id, batch_number, material_id, quantity, received_date, status, factory_id, created_at, updated_at) "
                    "VALUES (:id, :batch_number, :material_id, :quantity, :received_date, :status, :factory_id, :created_at, :updated_at)"
                ), b
            )

        # ── Equipment ──
        equipment = [
            {"id": uid(), "equipment_code": "SMT-PNP-01", "equipment_type": "贴片机", "station": "SMT-贴片", "production_line": "LINE-A", "status": "active", "last_calibration": "2026-04-15", "factory_id": FACTORY, "created_at": ago(365), "updated_at": ago(3)},
            {"id": uid(), "equipment_code": "SMT-PNP-02", "equipment_type": "贴片机", "station": "SMT-贴片", "production_line": "LINE-B", "status": "active", "last_calibration": "2026-04-15", "factory_id": FACTORY, "created_at": ago(365), "updated_at": ago(2)},
            {"id": uid(), "equipment_code": "REFLOW-01", "equipment_type": "回流焊", "station": "SMT-回流焊", "production_line": "LINE-A", "status": "active", "last_calibration": "2026-05-01", "factory_id": FACTORY, "created_at": ago(365), "updated_at": ago(1)},
            {"id": uid(), "equipment_code": "REFLOW-02", "equipment_type": "回流焊", "station": "SMT-回流焊", "production_line": "LINE-B", "status": "under_maintenance", "last_calibration": "2026-03-20", "factory_id": FACTORY, "created_at": ago(365), "updated_at": ago(0)},
            {"id": uid(), "equipment_code": "AOI-01", "equipment_type": "自动光学检测", "station": "AOI-检测", "production_line": "LINE-A", "status": "active", "last_calibration": "2026-05-10", "factory_id": FACTORY, "created_at": ago(200), "updated_at": ago(1)},
            {"id": uid(), "equipment_code": "SPI-01", "equipment_type": "锡膏检测", "station": "SPI-检测", "production_line": "LINE-A", "status": "active", "last_calibration": "2026-04-28", "factory_id": FACTORY, "created_at": ago(200), "updated_at": ago(2)},
            {"id": uid(), "equipment_code": "ICT-01", "equipment_type": "在线测试", "station": "ICT-测试", "production_line": "LINE-A", "status": "active", "last_calibration": "2026-05-05", "factory_id": FACTORY, "created_at": ago(300), "updated_at": ago(0)},
        ]
        for e in equipment:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO equipment (id, equipment_code, equipment_type, station, production_line, status, last_calibration, factory_id, created_at, updated_at) "
                    "VALUES (:id, :equipment_code, :equipment_type, :station, :production_line, :status, :last_calibration, :factory_id, :created_at, :updated_at)"
                ), e
            )

        # ── Work Orders ──
        wo_data = [
            {"id": uid(), "wo_number": "WO-2026-0501", "product_code": "PCB-BGA-256", "quantity": 5000, "status": "active", "production_line": "LINE-A", "factory_id": FACTORY, "created_at": ago(7), "updated_at": ago(1)},
            {"id": uid(), "wo_number": "WO-2026-0502", "product_code": "FPC-CONN-40", "quantity": 8000, "status": "active", "production_line": "LINE-B", "factory_id": FACTORY, "created_at": ago(5), "updated_at": ago(0)},
            {"id": uid(), "wo_number": "WO-2026-0498", "product_code": "SMT-PWR-12", "quantity": 3000, "status": "completed", "production_line": "LINE-A", "factory_id": FACTORY, "created_at": ago(30), "updated_at": ago(15)},
            {"id": uid(), "wo_number": "WO-2026-0499", "product_code": "RF-ANT-5G", "quantity": 2000, "status": "completed", "production_line": "LINE-B", "factory_id": FACTORY, "created_at": ago(25), "updated_at": ago(12)},
            {"id": uid(), "wo_number": "WO-2026-0500", "product_code": "LED-DRV-24", "quantity": 4000, "status": "on_hold", "production_line": "LINE-A", "factory_id": FACTORY, "created_at": ago(14), "updated_at": ago(3)},
        ]
        for w in wo_data:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO work_orders (id, wo_number, product_code, quantity, status, production_line, factory_id, created_at, updated_at) "
                    "VALUES (:id, :wo_number, :product_code, :quantity, :status, :production_line, :factory_id, :created_at, :updated_at)"
                ), w
            )

        # ── Defects ──
        defect_types = [
            ("FC-BR-001", "bridging", "minor", "SMT-贴片", "LINE-A", "BGA芯片引脚间锡连", "open", None),
            ("FC-BR-002", "bridging", "major", "SMT-贴片", "LINE-B", "QFP引脚大面积桥连", "investigating", None),
            ("FC-OC-001", "open_circuit", "critical", "AOI-检测", "LINE-A", "BGA焊点开路，信号中断", "open", "BGA corner ball crack — thermal cycling fatigue suspected"),
            ("FC-SH-001", "short", "critical", "ICT-测试", "LINE-B", "电源轨对地短路 (0.2Ω)", "open", None),
            ("FC-MA-001", "misalignment", "minor", "SPI-检测", "LINE-A", "0402电容偏移>50%焊盘", "resolved", "Adjusted PNP nozzle vacuum pressure"),
            ("FC-TS-001", "tombstone", "major", "SMT-回流焊", "LINE-A", "MLCC 0603 立碑", "open", None),
            ("FC-VD-001", "void", "major", "AOI-检测", "LINE-B", "BGA焊球内部空洞率>25%", "investigating", "Void ratio 28.3% on X-ray — reflow profile adjustment recommended"),
            ("FC-VD-002", "void", "minor", "AOI-检测", "LINE-A", "QFN散热焊盘空洞", "open", None),
            ("FC-IS-001", "insufficient_solder", "major", "SPI-检测", "LINE-B", "锡膏量不足导致焊点强度不够", "open", None),
            ("FC-EX-001", "excess_solder", "minor", "SPI-检测", "LINE-A", "锡膏过量导致焊点过大", "resolved", None),
            ("FC-CJ-001", "cold_joint", "major", "SMT-回流焊", "LINE-B", "冷焊 — 回流温度不足", "open", "Peak reflow temp 228°C vs spec 235-245°C"),
            ("FC-CM-001", "component_missing", "critical", "AOI-检测", "LINE-A", "BGA SoC 缺件", "open", None),
            ("FC-PR-001", "polarity_reversed", "critical", "AOI-检测", "LINE-B", "钽电容极性反装", "investigating", None),
            ("FC-BR-003", "bridging", "major", "SMT-贴片", "LINE-A", "细间距连接器锡连", "open", None),
            ("FC-IS-002", "insufficient_solder", "major", "AOI-检测", "LINE-B", "通孔元件焊锡填充不足", "open", None),
        ]
        defect_ids = []
        for dc, dt, sev, stn, line, sym, status, rca in defect_types:
            did = uid()
            defect_ids.append(did)
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO defects (id, defect_code, defect_type, severity, station, production_line, equipment_id, work_order_id, material_batch, symptom, status, detected_at, rca_result, factory_id, created_at, updated_at) "
                    "VALUES (:id, :defect_code, :defect_type, :severity, :station, :production_line, :equipment_id, :work_order_id, :material_batch, :symptom, :status, :detected_at, :rca_result, :factory_id, :created_at, :updated_at)"
                ),
                {"id": did, "defect_code": dc, "defect_type": dt, "severity": sev, "station": stn, "production_line": line,
                 "equipment_id": random.choice(["SMT-PNP-01", "SMT-PNP-02", "REFLOW-01", "REFLOW-02", "AOI-01"]),
                 "work_order_id": random.choice(["WO-2026-0501", "WO-2026-0502", "WO-2026-0500"]),
                 "material_batch": random.choice(["SP-2026-001-L1", "BGA-2026-031-L1", "MLCC-2026-203-L1"]),
                 "symptom": sym, "status": status, "detected_at": ago(days=random.randint(0, 14), hours=random.randint(0, 23)),
                 "rca_result": rca, "factory_id": FACTORY, "created_at": ago(days=random.randint(1, 14)), "updated_at": ago(hours=random.randint(0, 48))}
            )

        # ── Inspections ──
        insp_data = []
        for i in range(30):
            wid = defect_ids[i % len(defect_ids)]
            insp_data.append({
                "id": uid(),
                "inspection_type": random.choice(["AOI", "SPI", "ICT", "X-Ray", "Visual"]),
                "result": random.choice(["pass", "pass", "pass", "fail", "pass", "pass"]),  # mostly pass
                "defect_id": wid if random.random() > 0.7 else None,
                "work_order_id": random.choice([w["id"] for w in wo_data]),
                "inspected_at": ago(days=random.randint(0, 7), hours=random.randint(0, 23)),
                "notes": random.choice([None, "正常", "复检通过", "需复检", None, None]),
                "factory_id": FACTORY,
                "created_at": ago(days=random.randint(1, 7)),
                "updated_at": ago(hours=random.randint(0, 24)),
            })
        for ins in insp_data:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO inspections (id, inspection_type, result, defect_id, work_order_id, inspected_at, notes, factory_id, created_at, updated_at) "
                    "VALUES (:id, :inspection_type, :result, :defect_id, :work_order_id, :inspected_at, :notes, :factory_id, :created_at, :updated_at)"
                ), ins
            )

        # ── CAPA ──
        capa_data = [
            {"id": uid(), "capa_number": "CAPA-2026-001", "defect_id": defect_ids[0], "action_plan": "增加SPI检测频率，调整锡膏印刷参数", "status": "in_progress", "assigned_to": "李四", "due_date": ago(days=-7), "closed_at": None, "factory_id": FACTORY, "created_at": ago(12), "updated_at": ago(3)},
            {"id": uid(), "capa_number": "CAPA-2026-002", "defect_id": defect_ids[1], "action_plan": "更换QFP贴片吸嘴，重新校准贴片坐标", "status": "open", "assigned_to": "赵六", "due_date": ago(days=-3), "closed_at": None, "factory_id": FACTORY, "created_at": ago(8), "updated_at": ago(2)},
            {"id": uid(), "capa_number": "CAPA-2026-003", "defect_id": defect_ids[4], "action_plan": "已调整PNP吸嘴真空压力至-0.6MPa", "status": "closed", "assigned_to": "赵六", "due_date": ago(days=5), "closed_at": ago(3), "factory_id": FACTORY, "created_at": ago(20), "updated_at": ago(3)},
            {"id": uid(), "capa_number": "CAPA-2026-004", "defect_id": defect_ids[5], "action_plan": "优化回流焊升温斜率，降低MLCC两端温差", "status": "open", "assigned_to": "李四", "due_date": ago(days=-5), "closed_at": None, "factory_id": FACTORY, "created_at": ago(6), "updated_at": ago(1)},
            {"id": uid(), "capa_number": "CAPA-2026-005", "defect_id": defect_ids[9], "action_plan": "已修正锡膏印刷压力参数", "status": "closed", "assigned_to": "赵六", "due_date": ago(days=10), "closed_at": ago(8), "factory_id": FACTORY, "created_at": ago(25), "updated_at": ago(8)},
            {"id": uid(), "capa_number": "CAPA-2026-006", "defect_id": defect_ids[6], "action_plan": "调整回流焊保温时间至60-90s，目标峰值温度240°C", "status": "in_progress", "assigned_to": "李四", "due_date": ago(days=-2), "closed_at": None, "factory_id": FACTORY, "created_at": ago(4), "updated_at": ago(0)},
        ]
        for c in capa_data:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO capa (id, capa_number, defect_id, action_plan, status, assigned_to, due_date, closed_at, factory_id, created_at, updated_at) "
                    "VALUES (:id, :capa_number, :defect_id, :action_plan, :status, :assigned_to, :due_date, :closed_at, :factory_id, :created_at, :updated_at)"
                ), c
            )

        # ── FMEA ──
        fmea_data = [
            {"id": uid(), "fmea_number": "FMEA-SMT-001", "process_step": "锡膏印刷", "failure_mode": "锡膏量不足", "rpn": 192, "severity_rating": 8, "occurrence_rating": 4, "detection_rating": 6, "control_method": "SPI 在线检测 + 每2小时人工抽检", "factory_id": FACTORY, "created_at": ago(180), "updated_at": ago(30)},
            {"id": uid(), "fmea_number": "FMEA-SMT-002", "process_step": "锡膏印刷", "failure_mode": "锡膏桥连", "rpn": 160, "severity_rating": 8, "occurrence_rating": 5, "detection_rating": 4, "control_method": "SPI检测 + 钢网清洁频率提高到每50pcs", "factory_id": FACTORY, "created_at": ago(180), "updated_at": ago(25)},
            {"id": uid(), "fmea_number": "FMEA-SMT-003", "process_step": "贴片", "failure_mode": "元件偏移", "rpn": 120, "severity_rating": 6, "occurrence_rating": 5, "detection_rating": 4, "control_method": "AOI + 定期校准吸嘴", "factory_id": FACTORY, "created_at": ago(160), "updated_at": ago(20)},
            {"id": uid(), "fmea_number": "FMEA-SMT-004", "process_step": "回流焊", "failure_mode": "冷焊", "rpn": 200, "severity_rating": 8, "occurrence_rating": 5, "detection_rating": 5, "control_method": "实时温度曲线监控 + AOI检测", "factory_id": FACTORY, "created_at": ago(150), "updated_at": ago(15)},
            {"id": uid(), "fmea_number": "FMEA-SMT-005", "process_step": "回流焊", "failure_mode": "立碑效应", "rpn": 140, "severity_rating": 7, "occurrence_rating": 4, "detection_rating": 5, "control_method": "AOI + 温区温度差<5°C", "factory_id": FACTORY, "created_at": ago(150), "updated_at": ago(10)},
            {"id": uid(), "fmea_number": "FMEA-SMT-006", "process_step": "AOI检测", "failure_mode": "漏检", "rpn": 84, "severity_rating": 7, "occurrence_rating": 3, "detection_rating": 4, "control_method": "AOI算法定期更新 + 人工复检抽检率5%", "factory_id": FACTORY, "created_at": ago(120), "updated_at": ago(5)},
            {"id": uid(), "fmea_number": "FMEA-SMT-007", "process_step": "ICT测试", "failure_mode": "短路未检出", "rpn": 168, "severity_rating": 8, "occurrence_rating": 3, "detection_rating": 7, "control_method": "四线测试 + 飞针测试复检", "factory_id": FACTORY, "created_at": ago(100), "updated_at": ago(2)},
        ]
        for f in fmea_data:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO fmea (id, fmea_number, process_step, failure_mode, rpn, severity_rating, occurrence_rating, detection_rating, control_method, factory_id, created_at, updated_at) "
                    "VALUES (:id, :fmea_number, :process_step, :failure_mode, :rpn, :severity_rating, :occurrence_rating, :detection_rating, :control_method, :factory_id, :created_at, :updated_at)"
                ), f
            )

        # ── Customer Complaints ──
        complaints = [
            {"id": uid(), "complaint_number": "CC-2026-001", "customer": "华为技术", "product_id": products[0]["id"], "defect_id": defect_ids[2], "status": "investigating", "description": "BGA焊点在温循测试200循环后开裂，信号丢失", "factory_id": FACTORY, "created_at": ago(10), "updated_at": ago(5)},
            {"id": uid(), "complaint_number": "CC-2026-002", "customer": "小米科技", "product_id": products[1]["id"], "defect_id": defect_ids[7], "status": "open", "description": "FPC连接器焊接空洞导致间歇性接触不良", "factory_id": FACTORY, "created_at": ago(3), "updated_at": ago(1)},
            {"id": uid(), "complaint_number": "CC-2026-003", "customer": "Oppo", "product_id": products[2]["id"], "defect_id": None, "status": "resolved", "description": "电源模块效率低于规格2%，已确认为来料批次问题", "factory_id": FACTORY, "created_at": ago(40), "updated_at": ago(20)},
        ]
        for c in complaints:
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO customer_complaints (id, complaint_number, customer, product_id, defect_id, status, description, factory_id, created_at, updated_at) "
                    "VALUES (:id, :complaint_number, :customer, :product_id, :defect_id, :status, :description, :factory_id, :created_at, :updated_at)"
                ), c
            )

        # ── Audit Logs ──
        audit_actions = [
            ("login", "auth", "用户登录系统"),
            ("create_defect", "defect", "创建缺陷记录"),
            ("update_defect_status", "defect", "更新缺陷状态为investigating"),
            ("create_capa", "capa", "创建CAPA纠正措施"),
            ("close_capa", "capa", "关闭CAPA"),
            ("export_report", "report", "导出质量报告"),
            ("approve_change", "change", "批准工艺变更"),
            ("login", "auth", "用户登录"),
        ]
        for j, (action, resource, detail) in enumerate(audit_actions):
            await session.execute(
                __import__("sqlalchemy").text(
                    "INSERT INTO audit_logs (id, user_id, action, resource, resource_id, details, factory_id, created_at, updated_at) "
                    "VALUES (:id, :user_id, :action, :resource, :resource_id, :details, :factory_id, :created_at, :updated_at)"
                ),
                {"id": uid(), "user_id": random.choice([u["id"] for u in users]),
                 "action": action, "resource": resource,
                 "resource_id": random.choice(defect_ids[:6]),
                 "details": __import__("json").dumps({"zh": detail}),
                 "factory_id": FACTORY, "created_at": ago(days=14 - j, hours=j * 4), "updated_at": ago(hours=j)}
            )

        await session.commit()
        print("Seed complete: 12 tables populated with Foxconn Longhua data.")


if __name__ == "__main__":
    asyncio.run(seed())
