"""StatisticsRepository（系分 4.5.3）：只读聚合，不落统计结果表。"""

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.constants import FlowAction, HazardStatus
from app.models.hazard import Hazard
from app.models.hazard_flow_record import HazardFlowRecord

_COUNTABLE_FIELDS = {"status", "hazard_level", "hazard_type"}


class StatisticsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def count_total(self) -> int:
        return self.db.query(func.count(Hazard.id)).scalar() or 0

    def group_count(self, field: str) -> dict[str, int]:
        """白名单字段 GROUP BY 计数（防脏字段注入，W07 仓储约定）。"""

        if field not in _COUNTABLE_FIELDS:
            raise ValueError(f"非法统计维度：{field}")
        column = getattr(Hazard, field)
        rows = self.db.query(column, func.count(Hazard.id)).group_by(column).all()
        return {str(key): int(count) for key, count in rows}

    def count_overdue(self, today: str) -> int:
        """超期未关闭数：status≠已关闭 且 due_date<今日（W07-R2）。"""

        return (
            self.db.query(func.count(Hazard.id))
            .filter(Hazard.status != str(HazardStatus.CLOSED), Hazard.due_date < today)
            .scalar()
            or 0
        )

    def trend_new(self, start: str, end: str) -> dict[str, int]:
        """窗口内按日新增（date(created_at) 聚合）。"""

        day = func.date(Hazard.created_at)
        rows = (
            self.db.query(day, func.count(Hazard.id))
            .filter(day >= start, day <= end)
            .group_by(day)
            .all()
        )
        return {str(key): int(count) for key, count in rows}

    def trend_closed(self, start: str, end: str) -> dict[str, int]:
        """窗口内按日关闭：flow.action=验收通过 的 created_at 聚合（W07-R3/A4 口径）。"""

        day = func.date(HazardFlowRecord.created_at)
        rows = (
            self.db.query(day, func.count(HazardFlowRecord.id))
            .filter(
                HazardFlowRecord.action == str(FlowAction.ACCEPT),
                day >= start,
                day <= end,
            )
            .group_by(day)
            .all()
        )
        return {str(key): int(count) for key, count in rows}

