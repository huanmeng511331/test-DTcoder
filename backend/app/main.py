"""hse-backend 应用入口：lifespan 启动初始化（T01）、CORS、统一异常处理、路由注册。"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.bootstrap import init_db_and_seed
from app.routers import hazards, statistics

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("hse")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db_and_seed()  # T01：建表 + 种子（幂等）；失败则应用启动失败
    yield


app = FastAPI(
    title="HSE 隐患上报与闭环 Demo",
    description="本机演示系统：上报隐患 → 审核/分派 → 责任人整改 → 验收确认 → 关闭隐患",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 统计路由先注册，避免 GET /api/hazards/statistics 被 /{hazard_id} 捕获为非法 int
app.include_router(statistics.router)
app.include_router(hazards.router)


@app.get("/api/health", summary="健康检查（联调/演示自检用）")
def health() -> dict:
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    """422 统一中文提示（F13：参数校验失败定位到字段）。"""

    errors = exc.errors()
    if errors:
        first = errors[0]
        loc = ".".join(str(part) for part in first.get("loc", []) if part not in ("body", "query"))
        detail = f"参数校验失败：{loc} {first.get('msg', '参数非法')}"
    else:
        detail = "参数校验失败"
    return JSONResponse(status_code=422, content={"detail": detail})


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
    """兜底 500（系分 4.2.1 错误结构 {detail}）。"""

    logger.exception("服务异常：%s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "服务异常，请稍后重试"})

