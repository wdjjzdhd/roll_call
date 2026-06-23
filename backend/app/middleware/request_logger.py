import logging
import time
from urllib.parse import parse_qsl, urlencode

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("app.middleware.request")
IGNORED_PATHS = {"/favicon.ico"}
IGNORED_PATH_PREFIXES = ("/hybridaction/",)
SENSITIVE_QUERY_KEYS = {
    "password",
    "confirm_password",
    "token",
    "access_token",
    "refresh_token",
    "authorization",
    "code",
}


def should_log_request(path: str) -> bool:
    """过滤浏览器插件、开发工具等产生的非业务探测请求。"""
    return path not in IGNORED_PATHS and not path.startswith(IGNORED_PATH_PREFIXES)


def safe_path_with_query(request: Request) -> str:
    """保留查询结构，但对凭据类参数脱敏。"""
    query_items = []
    for key, value in parse_qsl(request.url.query, keep_blank_values=True):
        safe_value = "***" if key.lower() in SENSITIVE_QUERY_KEYS else value
        query_items.append((key, safe_value))
    query = urlencode(query_items)
    return f"{request.url.path}?{query}" if query else request.url.path


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件：记录 method、path、query、status、latency"""

    async def dispatch(self, request: Request, call_next):
        if not should_log_request(request.url.path):
            return await call_next(request)

        method = request.method
        path_with_query = safe_path_with_query(request)

        start = time.perf_counter()
        logger.info("%s %s => 请求开始", method, path_with_query)

        try:
            response = await call_next(request)
        except Exception:
            latency_ms = round((time.perf_counter() - start) * 1000)
            logger.exception(
                "%s %s <= 请求失败 500 %sms",
                method,
                path_with_query,
                latency_ms,
            )
            raise

        latency_ms = round((time.perf_counter() - start) * 1000)
        logger.info(
            "%s %s <= 请求完成 %s %sms",
            method,
            path_with_query,
            response.status_code,
            latency_ms,
        )
        return response
