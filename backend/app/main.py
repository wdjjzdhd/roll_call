import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi import Depends
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import CORS_ORIGINS, LOG_LEVEL, ADMIN_USERNAME, ADMIN_PASSWORD, ADMIN_REAL_NAME
from app.database import SessionLocal, engine, get_db
from app.logging_config import setup_logging
from app.middleware.request_logger import RequestLoggingMiddleware
from app.routers import auth, student, teacher, admin

logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭生命周期"""
    # 启动：初始化日志、数据库、超级管理员
    log_path = setup_logging(LOG_LEVEL)
    logger.info("日志文件: %s", log_path)
    try:
        _check_database()
        _init_super_admin()
    except Exception:
        logger.exception("应用启动失败: 数据库不可用或初始化失败")
        raise
    _print_routes(app)
    yield
    # 关闭
    engine.dispose()
    logger.info("应用已关闭")


def _init_super_admin():
    """幂等初始化超级管理员账号"""
    from app.models.user import User
    from app.services.auth_service import hash_password

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == ADMIN_USERNAME).first()
        if not existing:
            user = User(
                username=ADMIN_USERNAME,
                password_hash=hash_password(ADMIN_PASSWORD),
                real_name=ADMIN_REAL_NAME,
                role="super_admin",
                is_active=True,
            )
            db.add(user)
            db.commit()
            logger.info("超级管理员已创建: %s", ADMIN_USERNAME)
        else:
            logger.debug("超级管理员已存在")
    except Exception as e:
        db.rollback()
        raise RuntimeError("初始化超级管理员失败") from e
    finally:
        db.close()


def _check_database() -> None:
    """启动时验证数据库连接，失败则阻止服务假启动。"""
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    logger.info("数据库连接正常")


def _print_routes(app: FastAPI):
    """启动时输出公开路由列表"""
    public_paths = [
        "GET  /api/health",
        "POST /api/login",
        "POST /api/register",
    ]
    logger.info("=== 公开路由列表 (无需认证) ===")
    for path in public_paths:
        logger.info("  %s", path)
    logger.info("================================")


app = FastAPI(
    title="知行 · MindStep API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求日志中间件
app.add_middleware(RequestLoggingMiddleware)

# 注册路由
app.include_router(auth.router, prefix="/api")
app.include_router(student.router, prefix="/api")
app.include_router(teacher.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


# 全局异常处理
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Pydantic 校验异常统一返回中文错误"""
    errors = exc.errors()
    if errors:
        msg = errors[0].get("msg", "参数校验失败")
        # 尝试从自定义错误中提取
        ctx = errors[0].get("ctx", {})
        if ctx and "error" in ctx:
            msg = str(ctx["error"])
    else:
        msg = "参数校验失败"
    return JSONResponse(status_code=422, content={"detail": msg})


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """兜底异常处理"""
    logger.exception("未处理的异常: %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误"})


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok"}
    except SQLAlchemyError:
        logger.warning("健康检查失败: 数据库不可用")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "unavailable"},
        )
