"""HazardRepository（系分 4.4.2）。全部为参数化查询；状态守卫更新为并发控制核心。"""

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.database import Base, engine
from app.models.hazard import Hazard


class HazardRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # ---- T01 支撑 ----
    def create_tables(self) -> None:
        """CREATE TABLE IF NOT EXISTS 两张表及索引（模型元数据注册见 app.models）。"""

        Base.metadata.create_all(bind=engine)

    def count_seed(self) -> int:
        return self.db.query(func.count(Hazard.id)).scalar() or 0

    def insert_seed(self, hazards: list[Hazard]) -> None:
        self.db.add_all(hazards)
        self.db.flush()

    # ---- W01/W03 查询 ----
    def find_page(
        self,
        status: str | None = None,
        hazard_level: str | None = None,
        hazard_type: str | None = None,
        keyword: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[int, list[Hazard]]:
        """多条件 AND 筛选 + 关键字 LIKE（通配符转义）+ created_at DESC/id DESC 稳定分页。"""

        query = self.db.query(Hazard)
        if status:
            query = query.filter(Hazard.status == status)
        if hazard_level:
            query = query.filter(Hazard.hazard_level == hazard_level)
        if hazard_type:
            query = query.filter(Hazard.hazard_type == hazard_type)
        if keyword:
            escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            pattern = f"%{escaped}%"
            query = query.filter(
                or_(
                    Hazard.hazard_no.like(pattern, escape="\\"),
                    Hazard.location.like(pattern, escape="\\"),
                    Hazard.description.like(pattern, escape="\\"),
                )
            )
        total = query.count()
        items = (
            query.order_by(Hazard.created_at.desc(), Hazard.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return total, items

    def find_by_id(self, hazard_id: int) -> Hazard | None:
        return self.db.get(Hazard, hazard_id)

    # ---- W02 编号与新增 ----
    def max_seq_by_prefix(self, prefix: str) -> int:
        """当日「YH-YYYYMMDD-」前缀最大三位流水（无记录返回 0）。"""

        row = (
            self.db.query(Hazard.hazard_no)
            .filter(Hazard.hazard_no.like(f"{prefix}%"))
            .order_by(Hazard.hazard_no.desc())
            .first()
        )
        if not row or "-" not in row[0]:
            return 0
        try:
            return int(row[0].rsplit("-", 1)[1])
        except ValueError:
            return 0

    def insert(self, hazard: Hazard) -> int:
        self.db.add(hazard)
        self.db.flush()
        return hazard.id

    # ---- W04/W05/W06 状态守卫更新 ----
    def update_status_guarded(self, hazard_id: int, expected_status: str, fields: dict) -> int:
        """UPDATE ... WHERE id=:id AND status=:expected（原子守卫），返回影响行数。"""

        result = (
            self.db.query(Hazard)
            .filter(Hazard.id == hazard_id, Hazard.status == expected_status)
            .update(fields, synchronize_session=False)
        )
        return result

