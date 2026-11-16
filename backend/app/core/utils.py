"""时间工具（系分 4.2.1：时间以 TEXT 存 "YYYY-MM-DD HH:mm:ss"）。"""

from datetime import datetime


def now_str() -> str:
    """服务端本地当前时间，格式 YYYY-MM-DD HH:mm:ss。"""

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

