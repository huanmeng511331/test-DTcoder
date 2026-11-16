"""T01 启动建库与种子初始化（系分 4.3.4.1：幂等，失败则启动失败）。"""

import logging

from app.core.database import SessionLocal
from app.core.seed_data import build_seed_rows
from app.repositories.flow_record_repository import HazardFlowRecordRepository
from app.repositories.hazard_repository import HazardRepository

logger = logging.getLogger("hse.bootstrap")


def init_db_and_seed() -> None:
    """应用启动时自动建表；hazard 表为空时写入 15 条演示种子及其流转记录。"""

    db = SessionLocal()
    try:
        repo = HazardRepository(db)
        repo.create_tables()
        if repo.count_seed() > 0:
            logger.info("种子数据已存在，跳过初始化")
            return
        hazards, flows = build_seed_rows()
        repo.insert_seed(hazards)
        HazardFlowRecordRepository(db).insert_batch(flows)
        db.commit()
        logger.info("建库与种子初始化完成：隐患 %d 条，流转记录 %d 条", len(hazards), len(flows))
    except Exception:
        db.rollback()
        logger.exception("建库与种子初始化失败，请检查 backend/demo.db 文件权限")
        raise
    finally:
        db.close()

