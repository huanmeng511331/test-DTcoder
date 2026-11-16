"""隐患管理接口 W01–W06（系分 4.4.3）。"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.hazard import (
    AcceptanceRequest,
    AssignRequest,
    HazardCreate,
    HazardDetailOut,
    HazardOut,
    HazardPageOut,
    LevelLiteral,
    RectificationRequest,
    StatusLiteral,
    TypeLiteral,
)
from app.services.hazard_service import HazardService

router = APIRouter(prefix="/api/hazards", tags=["隐患管理"])


@router.get("", response_model=HazardPageOut, summary="W01 隐患列表查询（分页+多条件筛选）")
def list_hazards(
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=10, ge=1, le=50, description="每页条数（上限 50）"),
    status: StatusLiteral | None = Query(default=None, description="状态精确匹配"),
    hazard_level: LevelLiteral | None = Query(default=None, description="等级精确匹配"),
    hazard_type: TypeLiteral | None = Query(default=None, description="类型精确匹配"),
    keyword: str | None = Query(default=None, max_length=50, description="编号/位置/描述模糊匹配"),
    db: Session = Depends(get_db),
) -> HazardPageOut:
    service = HazardService(db)
    return service.query_hazards(
        page=page,
        page_size=page_size,
        status=status,
        hazard_level=hazard_level,
        hazard_type=hazard_type,
        keyword=keyword,
    )


@router.post("", response_model=HazardOut, status_code=201, summary="W02 隐患上报（服务端生成编号）")
def create_hazard(dto: HazardCreate, db: Session = Depends(get_db)) -> HazardOut:
    return HazardService(db).create_hazard(dto)


@router.get("/{hazard_id}", response_model=HazardDetailOut, summary="W03 隐患详情（含流转记录）")
def get_hazard(hazard_id: int, db: Session = Depends(get_db)) -> HazardDetailOut:
    return HazardService(db).get_hazard_detail(hazard_id)


@router.patch("/{hazard_id}/assign", response_model=HazardDetailOut, summary="W04 审核并分派（待审核→整改中）")
def assign_hazard(hazard_id: int, dto: AssignRequest, db: Session = Depends(get_db)) -> HazardDetailOut:
    return HazardService(db).assign_hazard(hazard_id, dto)


@router.patch("/{hazard_id}/rectification", response_model=HazardDetailOut, summary="W05 提交整改（整改中→待验收）")
def submit_rectification(hazard_id: int, dto: RectificationRequest, db: Session = Depends(get_db)) -> HazardDetailOut:
    return HazardService(db).submit_rectification(hazard_id, dto)


@router.patch("/{hazard_id}/acceptance", response_model=HazardDetailOut, summary="W06 验收并关闭/退回（待验收→已关闭/整改中）")
def accept_hazard(hazard_id: int, dto: AcceptanceRequest, db: Session = Depends(get_db)) -> HazardDetailOut:
    return HazardService(db).accept_hazard(hazard_id, dto)

