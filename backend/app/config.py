import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise RuntimeError(f"缺少必要的环境变量: {key}")
    return value


DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql+pymysql://root:123456@127.0.0.1:3307/mindstep?charset=utf8mb4")

JWT_SECRET_KEY: str = _require("JWT_SECRET_KEY")
JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))

ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "super_admin")
ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "123456")
ADMIN_REAL_NAME: str = os.getenv("ADMIN_REAL_NAME", "系统超级管理员")

LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

CORS_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
