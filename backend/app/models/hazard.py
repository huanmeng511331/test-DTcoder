"""hazard 隐患主表（系分 4.4.1.1）。SQLite TEXT + 应用层枚举/长度校验；无外键/触发器。"""

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import HazardStatus
from app.core.database import Base


class Hazard(Base):
    __tablename__ = "hazard"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    hazard_no: Mapped[str] = mapped_column(String(32), comment="隐患编号 YH-YYYYMMDD-NNN")
    hazard_type: Mapped[str] = mapped_column(String(20), comment="隐患类型（枚举）")
    hazard_level: Mapped[str] = mapped_column(String(20), comment="隐患等级（枚举）")
    location: Mapped[str] = mapped_column(String(50), comment="隐患位置 1-50 字符")
    description: Mapped[str] = mapped_column(String(200), comment="问题描述 1-200 字符")
    reporter: Mapped[str] = mapped_column(String(20), comment="上报人（演示人员）")
    owner: Mapped[str | None] = mapped_column(String(20), comment="责任人，W04 分派后写入")
    due_date: Mapped[str] = mapped_column(String(10), comment="整改期限 YYYY-MM-DD")
    status: Mapped[str] = mapped_column(String(10), default=str(HazardStatus.PENDING), comment="状态（枚举）")
    rectification_measure: Mapped[str | None] = mapped_column(String(500), comment="整改措施（W05 写入）")
    rectification_result: Mapped[str | None] = mapped_column(String(500), comment="整改结果（W05 写入）")
    acceptance_comment: Mapped[str | None] = mapped_column(String(200), comment="验收意见（W06 通过时写入）")
    image_url: Mapped[str | None] = mapped_column(String(500), comment="图片 URL 选填（R7/A09）")
    created_at: Mapped[str] = mapped_column(String(19), comment="创建时间 YYYY-MM-DD HH:mm:ss")
    updated_at: Mapped[str] = mapped_column(String(19), comment="最后更新时间")

    __table_args__ = (
        Index("uk_hazard_no", "hazard_no", unique=True),
        Index("idx_hazard_status", "status"),
        Index("idx_hazard_due_date", "due_date"),
        Index("idx_hazard_created", "created_at"),
    )

