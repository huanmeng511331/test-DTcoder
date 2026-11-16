"""统计接口 W07（系分 4.5.4）。注册顺序须先于 /{id} 路由，避免路径参数捕获。"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.statistics_service import StatisticsService

router = APIRouter(prefix="/api/hazards", tags=["统计"])


class TrendPoint(BaseModel):
    date: str
    new: int
    closed: int


class StatisticsOut(BaseModel):
    total: int
    overdue_count: int
    by_status: dict[str, int]
    by_level: dict[str, int]
    by_type: dict[str, int]
    trend: list[TrendPoint] = Field(min_length=7, max_length=7)


@router.get("/statistics", response_model=StatisticsOut, summary="W07 隐患统计查询（看板）")
def get_statistics(db: Session = Depends(get_db)) -> StatisticsOut:
    return StatisticsService(db).get_statistics()

