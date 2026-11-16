"""数据模型包：导入全部模型以完成元数据注册（T01 create_tables 依赖）。"""

from app.models.hazard import Hazard
from app.models.hazard_flow_record import HazardFlowRecord

__all__ = ["Hazard", "HazardFlowRecord"]

