"""隐患接口入参/出参模型（系分 4.4.3：前后端双重校验的后端兜底，F13）。"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.constants import DemoPerson

StatusLiteral = Literal["待审核", "整改中", "待验收", "已关闭"]
LevelLiteral = Literal["一般", "较大", "重大"]
TypeLiteral = Literal["消防安全", "用电安全", "设备设施", "环境保护", "职业健康", "其他"]


class HazardCreate(BaseModel):
    """W02 上报入参（系分 4.4.3.2）。"""

    model_config = ConfigDict(str_strip_whitespace=True)

    reporter: str = Field(min_length=1, max_length=20, description="上报人（演示人员）")
    location: str = Field(min_length=1, max_length=50, description="隐患位置 1-50 字符")
    hazard_type: TypeLiteral
    hazard_level: LevelLiteral
    description: str = Field(min_length=1, max_length=200, description="问题描述 1-200 字符")
    due_date: date = Field(description="整改期限，不早于当日（服务端 400 兜底）")
    image_url: str | None = Field(default=None, max_length=500, description="图片 URL 选填，http(s) 前缀")

    @field_validator("reporter")
    @classmethod
    def reporter_must_be_demo_person(cls, value: str) -> str:
        if value not in DemoPerson.ALL:
            raise ValueError("上报人须为演示人员之一")
        return value

    @field_validator("image_url")
    @classmethod
    def image_url_must_be_http(cls, value: str | None) -> str | None:
        if value and not value.lower().startswith(("http://", "https://")):
            raise ValueError("图片地址须以 http:// 或 https:// 开头")
        return value


class AssignRequest(BaseModel):
    """W04 审核并分派入参（系分 4.4.3.4）。"""

    model_config = ConfigDict(str_strip_whitespace=True)

    owner: str = Field(min_length=1, max_length=20, description="责任人（演示人员）")
    due_date: date | None = Field(default=None, description="缺省沿用上报值（A6）")
    comment: str | None = Field(default=None, max_length=200, description="审核意见")
    operator: str = Field(min_length=1, max_length=20, description="操作人（R4）")

    @field_validator("owner", "operator")
    @classmethod
    def person_must_be_demo(cls, value: str) -> str:
        if value not in DemoPerson.ALL:
            raise ValueError("人员须为演示人员之一")
        return value


class RectificationRequest(BaseModel):
    """W05 提交整改入参（系分 4.4.3.5）。"""

    model_config = ConfigDict(str_strip_whitespace=True)

    measure: str = Field(min_length=1, max_length=500, description="整改措施")
    result: str = Field(min_length=1, max_length=500, description="整改结果")
    operator: str = Field(min_length=1, max_length=20, description="操作人（责任人）")

    @field_validator("operator")
    @classmethod
    def operator_must_be_demo(cls, value: str) -> str:
        if value not in DemoPerson.ALL:
            raise ValueError("操作人须为演示人员之一")
        return value


class AcceptanceRequest(BaseModel):
    """W06 验收入参（系分 4.4.3.6）。"""

    model_config = ConfigDict(str_strip_whitespace=True)

    accepted: bool = Field(description="true=验收通过关闭；false=退回整改")
    comment: str | None = Field(default=None, max_length=200, description="验收/退回意见")
    operator: str = Field(min_length=1, max_length=20, description="操作人（R4）")

    @field_validator("operator")
    @classmethod
    def operator_must_be_demo(cls, value: str) -> str:
        if value not in DemoPerson.ALL:
            raise ValueError("操作人须为演示人员之一")
        return value


class FlowRecordOut(BaseModel):
    """流转记录时间轴项（仅详情接口返回，系分 W03）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    action: str
    from_status: str | None
    to_status: str
    operator: str
    comment: str | None
    created_at: str


class HazardOut(BaseModel):
    """隐患对象出参：全部落库字段 + overdue 派生（系分 W01 出参）。"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    hazard_no: str
    hazard_type: str
    hazard_level: str
    location: str
    description: str
    reporter: str
    owner: str | None
    due_date: str
    status: str
    rectification_measure: str | None
    rectification_result: str | None
    acceptance_comment: str | None
    image_url: str | None
    overdue: bool
    created_at: str
    updated_at: str


class HazardDetailOut(HazardOut):
    """详情出参：隐患对象 + flow_records（W03）。"""

    flow_records: list[FlowRecordOut] = []


class HazardPageOut(BaseModel):
    """列表分页包装（系分 4.2.1：{total,page,page_size,items}）。"""

    total: int
    page: int
    page_size: int
    items: list[HazardOut]

