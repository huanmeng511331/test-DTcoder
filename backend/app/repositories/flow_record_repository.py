"""HazardFlowRecordRepository（系分 4.4.2）。"""

from sqlalchemy.orm import Session

from app.models.hazard_flow_record import HazardFlowRecord


class HazardFlowRecordRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def insert(self, record: HazardFlowRecord) -> None:
        self.db.add(record)
        self.db.flush()

    def insert_batch(self, records: list[HazardFlowRecord]) -> None:
        self.db.add_all(records)
        self.db.flush()

    def list_by_hazard(self, hazard_id: int) -> list[HazardFlowRecord]:
        """详情时间轴：created_at、id 正序（系分 W03-R2）。"""

        return (
            self.db.query(HazardFlowRecord)
            .filter(HazardFlowRecord.hazard_id == hazard_id)
            .order_by(HazardFlowRecord.created_at.asc(), HazardFlowRecord.id.asc())
            .all()
        )

