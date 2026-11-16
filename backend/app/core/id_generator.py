"""隐患编号生成器（R1/A03：YH-YYYYMMDD-三位流水，后端生成）。"""

from datetime import date

from sqlalchemy.orm import Session

from app.repositories.hazard_repository import HazardRepository


class IdGenerator:
    @staticmethod
    def next_hazard_no(db: Session, today: date) -> str:
        """按当日前缀取最大流水 +1，三位补零；唯一索引 uk_hazard_no 兜底并发。"""

        prefix = f"YH-{today:%Y%m%d}-"
        seq = HazardRepository(db).max_seq_by_prefix(prefix) + 1
        return f"{prefix}{seq:03d}"

