"""隐患管理服务（系分 4.4）：查询/上报/详情与三个状态流转动作。"""

import logging
from datetime import date

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.constants import FlowAction, HazardStatus
from app.core.id_generator import IdGenerator
from app.core.utils import now_str
from app.models.hazard import Hazard
from app.models.hazard_flow_record import HazardFlowRecord
from app.repositories.flow_record_repository import HazardFlowRecordRepository
from app.repositories.hazard_repository import HazardRepository
from app.schemas.hazard import (
    AcceptanceRequest,
    AssignRequest,
    HazardCreate,
    RectificationRequest,
)

logger = logging.getLogger("hse.hazard")

_STATUS_CONFLICT_DETAIL = "当前状态已变化，请刷新后重试"


def _hazard_dict(hazard: Hazard) -> dict:
    """落库字段 + overdue 派生（status≠已关闭 且 due_date<今日，R3/F12；不落库）。"""

    today = date.today().isoformat()
    return {
        column.name: getattr(hazard, column.name) for column in Hazard.__table__.columns
    } | {"overdue": hazard.status != str(HazardStatus.CLOSED) and hazard.due_date < today}


class HazardService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.hazards = HazardRepository(db)
        self.flows = HazardFlowRecordRepository(db)

    # ---- W01 列表查询 ----
    def query_hazards(
        self,
        page: int,
        page_size: int,
        status: str | None,
        hazard_level: str | None,
        hazard_type: str | None,
        keyword: str | None,
    ) -> dict:
        total, items = self.hazards.find_page(
            status=status,
            hazard_level=hazard_level,
            hazard_type=hazard_type,
            keyword=keyword,
            page=page,
            page_size=page_size,
        )
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": [_hazard_dict(item) for item in items],
        }

    # ---- W03 详情查询 ----
    def get_hazard_detail(self, hazard_id: int) -> dict:
        hazard = self.hazards.find_by_id(hazard_id)
        if hazard is None:
            raise HTTPException(status_code=404, detail="隐患不存在")
        records = self.flows.list_by_hazard(hazard_id)
        return _hazard_dict(hazard) | {
            "flow_records": [
                {
                    "id": record.id,
                    "action": record.action,
                    "from_status": record.from_status,
                    "to_status": record.to_status,
                    "operator": record.operator,
                    "comment": record.comment,
                    "created_at": record.created_at,
                }
                for record in records
            ]
        }

    # ---- W02 上报 ----
    def create_hazard(self, dto: HazardCreate) -> dict:
        today = date.today()
        if dto.due_date < today:
            raise HTTPException(status_code=400, detail="整改期限不能早于今天")

        # 编号并发依赖 uk_hazard_no 唯一索引 + 重试兜底（系分 W02 异常场景）
        last_error: Exception | None = None
        for _ in range(3):
            hazard_no = IdGenerator.next_hazard_no(self.db, today)
            timestamp = now_str()
            hazard = Hazard(
                hazard_no=hazard_no,
                hazard_type=dto.hazard_type,
                hazard_level=dto.hazard_level,
                location=dto.location,
                description=dto.description,
                reporter=dto.reporter,
                owner=None,
                due_date=dto.due_date.isoformat(),
                status=str(HazardStatus.PENDING),
                image_url=dto.image_url,
                created_at=timestamp,
                updated_at=timestamp,
            )
            try:
                self.hazards.insert(hazard)
                self.flows.insert(
                    HazardFlowRecord(
                        hazard_id=hazard.id,
                        action=str(FlowAction.SUBMIT),
                        from_status=None,
                        to_status=str(HazardStatus.PENDING),
                        operator=dto.reporter,
                        comment=None,
                        created_at=timestamp,
                    )
                )
                self.db.commit()
                logger.info("隐患上报成功：%s（%s/%s）", hazard_no, dto.hazard_type, dto.hazard_level)
                return _hazard_dict(hazard)
            except IntegrityError as exc:  # 唯一编号冲突，重取流水重试
                self.db.rollback()
                last_error = exc
        raise HTTPException(status_code=500, detail="上报失败：编号生成冲突，请重试") from last_error

    # ---- W04/W05/W06 状态流转（单事务：守卫 UPDATE + 流转 INSERT）----
    def _transit(self, hazard_id: int, expected_status: str, fields: dict, record: HazardFlowRecord, action_name: str) -> None:
        try:
            rowcount = self.hazards.update_status_guarded(hazard_id, expected_status, fields)
            if rowcount == 0:
                self.db.rollback()
                raise HTTPException(status_code=409, detail=_STATUS_CONFLICT_DETAIL)
            self.flows.insert(record)
            self.db.commit()
        except HTTPException:
            raise
        except Exception:
            self.db.rollback()
            logger.exception("流转操作失败：%s #%s", action_name, hazard_id)
            raise HTTPException(status_code=500, detail="操作失败，请稍后重试") from None
        self.db.expire_all()  # synchronize_session=False，读回前失效缓存

    def _detail_after(self, hazard_id: int, action_name: str, operator: str, hazard_no: str | None) -> dict:
        detail = self.get_hazard_detail(hazard_id)
        logger.info("流转成功：%s %s（%s）", hazard_no or f"#{hazard_id}", action_name, operator)
        return detail

    def assign_hazard(self, hazard_id: int, dto: AssignRequest) -> dict:
        """W04：待审核→整改中；owner 必填；期限缺省沿用上报值（A6）。"""

        fields: dict = {"owner": dto.owner, "status": str(HazardStatus.RECTIFYING)}
        if dto.due_date is not None:
            if dto.due_date < date.today():
                raise HTTPException(status_code=400, detail="整改期限不能早于今天")
            fields["due_date"] = dto.due_date.isoformat()
        fields["updated_at"] = now_str()
        record = HazardFlowRecord(
            hazard_id=hazard_id,
            action=str(FlowAction.ASSIGN),
            from_status=str(HazardStatus.PENDING),
            to_status=str(HazardStatus.RECTIFYING),
            operator=dto.operator,
            comment=dto.comment,
            created_at=now_str(),
        )
        self._transit(hazard_id, str(HazardStatus.PENDING), fields, record, "审核分派")
        return self._detail_after(hazard_id, "审核分派", dto.operator, None)

    def submit_rectification(self, hazard_id: int, dto: RectificationRequest) -> dict:
        """W05：整改中→待验收；退回后再次提交覆盖原整改字段（A5/W05-R4）。"""

        fields = {
            "rectification_measure": dto.measure,
            "rectification_result": dto.result,
            "status": str(HazardStatus.WAIT_ACCEPT),
            "updated_at": now_str(),
        }
        record = HazardFlowRecord(
            hazard_id=hazard_id,
            action=str(FlowAction.RECTIFY),
            from_status=str(HazardStatus.RECTIFYING),
            to_status=str(HazardStatus.WAIT_ACCEPT),
            operator=dto.operator,
            comment=None,
            created_at=now_str(),
        )
        self._transit(hazard_id, str(HazardStatus.RECTIFYING), fields, record, "提交整改")
        return self._detail_after(hazard_id, "提交整改", dto.operator, None)

    def accept_hazard(self, hazard_id: int, dto: AcceptanceRequest) -> dict:
        """W06：待验收→已关闭（通过，落验收意见）或→整改中（退回，保留整改信息 A5）。"""

        if dto.accepted:
            fields = {
                "acceptance_comment": dto.comment,
                "status": str(HazardStatus.CLOSED),
            }
            action = FlowAction.ACCEPT
            to_status = HazardStatus.CLOSED
            action_name = "验收通过"
        else:
            fields = {"status": str(HazardStatus.RECTIFYING)}
            action = FlowAction.REJECT
            to_status = HazardStatus.RECTIFYING
            action_name = "验收退回"
        fields["updated_at"] = now_str()
        record = HazardFlowRecord(
            hazard_id=hazard_id,
            action=str(action),
            from_status=str(HazardStatus.WAIT_ACCEPT),
            to_status=str(to_status),
            operator=dto.operator,
            comment=dto.comment,  # 退回意见仅记入流转记录（W06-R4）
            created_at=now_str(),
        )
        self._transit(hazard_id, str(HazardStatus.WAIT_ACCEPT), fields, record, action_name)
        return self._detail_after(hazard_id, action_name, dto.operator, None)

