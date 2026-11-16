"""SQLite 数据库接入（系分 2.2/3.3：SQLAlchemy 声明式模型 + 参数化访问）。"""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# demo.db 固定落在 backend/ 目录（系分 2.3：backend/demo.db）
DB_PATH = Path(__file__).resolve().parents[2] / "demo.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """声明式模型基类。"""


def get_db():
    """FastAPI 依赖：每请求一个会话，请求结束关闭（未提交即回滚）。"""

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

