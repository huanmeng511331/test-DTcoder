"""统计服务（系分 4.5）：只读聚合，按枚举全量补 0 与近 7 日趋势组装。"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.core.constants import HazardLevel, HazardStatus, HazardType
from app.repositories.statistics_repository import StatisticsRepository


class StatisticsService:
    def __init__(self, db: Session) -> None:
        self.repo = StatisticsRepository(db)

    def get_statistics(self) -> dict:
        today = date.today()
        start = today - timedelta(days=6)

        raw_status = self.repo.group_count("status")
        raw_level = self.repo.group_count("hazard_level")
        raw_type = self.repo.group_count("hazard_type")

        trend_new = self.repo.trend_new(start.isoformat(), today.isoformat())
        trend_closed = self.repo.trend_closed(start.isoformat(), today.isoformat())

        trend = [
            {
                "date": (start + timedelta(days=offset)).isoformat(),
                "new": trend_new.get((start + timedelta(days=offset)).isoformat(), 0),
                "closed": trend_closed.get((start + timedelta(days=offset)).isoformat(), 0),
            }
            for offset in range(7)
        ]

        return {
            "total": self.repo.count_total(),
            "overdue_count": self.repo.count_overdue(today.isoformat()),
            # 分布按枚举全量输出，计数为 0 的维度也返回（W07-R4）
            "by_status": {str(status): raw_status.get(str(status), 0) for status in HazardStatus.ALL},
            "by_level": {str(level): raw_level.get(str(level), 0) for level in HazardLevel.ALL},
            "by_type": {str(hazard_type): raw_type.get(str(hazard_type), 0) for hazard_type in HazardType.ALL},
            "trend": trend,
        }

