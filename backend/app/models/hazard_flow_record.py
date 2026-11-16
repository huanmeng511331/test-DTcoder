"""hazard_flow_record 流转记录表（系分 4.4.1.2）。逻辑关联 hazard.id，无外键（db.md）。"""

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class HazardFlowRecord(Base):
    __tablename__ = "hazard_flow_record"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    hazard_id: Mapped[int] = mapped_column(comment="逻辑关联 hazard.id（服务层维护）")
    action: Mapped[str] = mapped_column(String(20), comment="动作枚举：上报提交/审核分派/提交整改/验收通过/验收退回")
    from_status: Mapped[str | None] = mapped_column(String(10), comment="流转前状态；上报提交为 NULL")
    to_status: Mapped[str] = mapped_column(String(10), comment="流转后状态")
    operator: Mapped[str] = mapped_column(String(20), comment="操作人（R4）")
    comment: Mapped[str | None] = mapped_column(String(200), comment="操作意见")
    created_at: Mapped[str] = mapped_column(String(19), comment="操作时间 YYYY-MM-DD HH:mm:ss")

    __table_args__ = (
        Index("idx_flow_hazard", "hazard_id"),
        Index("idx_flow_action_time", "action", "created_at"),
    )

