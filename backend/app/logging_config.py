import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime

TRACE_LEVEL = 5
CHINA_TZ = ZoneInfo("Asia/Shanghai")
LOG_DIR = Path(__file__).resolve().parents[1] / "logs"
LOG_FILE = LOG_DIR / "mindstep.log"

logging.addLevelName(TRACE_LEVEL, "TRACE")


def _level_meta(level: int) -> tuple[str, str]:
    """返回规范中的 Emoji 与五字符级别名称。"""
    if level >= logging.ERROR:
        return "🔴", "ERROR"
    if level >= logging.WARNING:
        return "🟠", "WARN"
    if level >= logging.INFO:
        return "🟢", "INFO"
    if level >= logging.DEBUG:
        return "🟡", "DEBUG"
    return "⚫", "TRACE"


class EmojiFormatter(logging.Formatter):
    """自定义日志格式化器：时间戳 emoji 级别 logger (文件:行号) 消息"""

    def format(self, record: logging.LogRecord) -> str:
        record.emoji, record.level_label = _level_meta(record.levelno)

        # 构造文件:行号 部分
        filename = record.filename or record.module
        if record.lineno:
            record.location = f"({filename}:{record.lineno})"
        else:
            record.location = f"({filename})"

        now = datetime.now(CHINA_TZ)
        record.local_time = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

        return super().format(record)


def setup_logging(log_level: str = "INFO") -> Path:
    """初始化日志系统：控制台 + 文件按天轮转，保留30天"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    level = getattr(logging, log_level.upper(), logging.INFO)

    root = logging.getLogger()
    for handler in root.handlers:
        handler.close()
    root.handlers.clear()
    root.setLevel(level)

    # 格式化器
    fmt = "%(local_time)s %(emoji)s %(level_label)-5s %(name)s %(location)s %(message)s"
    formatter = EmojiFormatter(fmt)

    # 控制台 handler
    console = logging.StreamHandler()
    console.setLevel(level)
    console.setFormatter(formatter)
    root.addHandler(console)

    # 文件 handler — 按天轮转，保留 30 天
    file_handler = TimedRotatingFileHandler(
        filename=LOG_FILE,
        when="midnight",
        interval=1,
        backupCount=30,
        encoding="utf-8",
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    # 屏蔽第三方库的 DEBUG 日志
    for lib in ("sqlalchemy.engine", "uvicorn", "httpx"):
        logging.getLogger(lib).setLevel(logging.WARNING)

    # Uvicorn 的访问日志有独立 handler，会与请求日志中间件重复输出。
    # 永久关闭该通道；uvicorn.error 仍保留启动信息和真正的错误日志。
    uvicorn_access = logging.getLogger("uvicorn.access")
    uvicorn_access.handlers.clear()
    uvicorn_access.propagate = False
    uvicorn_access.disabled = True

    logging.getLogger("app").setLevel(level)
    return LOG_FILE
