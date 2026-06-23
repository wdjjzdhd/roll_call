import logging
import re
from datetime import date, datetime
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException, Request

from app.logging_config import EmojiFormatter
from app.middleware.request_logger import safe_path_with_query, should_log_request
from app.models.user import User
from app.services.admin_service import AdminService
from app.time_utils import china_day_utc_bounds


def _format(level: int, message: str = "测试消息") -> str:
    record = logging.LogRecord(
        name="app.tests.logging",
        level=level,
        pathname=__file__,
        lineno=18,
        msg=message,
        args=(),
        exc_info=None,
    )
    formatter = EmojiFormatter(
        "%(local_time)s %(emoji)s %(level_label)-5s %(name)s %(location)s %(message)s"
    )
    return formatter.format(record)


@pytest.mark.parametrize(
    ("level", "emoji", "label"),
    [
        (logging.ERROR, "🔴", "ERROR"),
        (logging.WARNING, "🟠", "WARN"),
        (logging.INFO, "🟢", "INFO"),
        (logging.DEBUG, "🟡", "DEBUG"),
        (5, "⚫", "TRACE"),
    ],
)
def test_log_format_matches_spec(level: int, emoji: str, label: str):
    output = _format(level)
    pattern = rf"^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}}:\d{{2}}\.\d{{3}} {emoji} {label}\s+app\.tests\.logging \(test_logging_and_safety\.py:18\) 测试消息$"
    assert re.match(pattern, output), output


def test_sensitive_query_values_are_masked():
    request = Request(
        {
            "type": "http",
            "method": "GET",
            "scheme": "http",
            "path": "/api/example",
            "query_string": b"page=1&token=secret&password=123456",
            "headers": [],
            "server": ("test", 80),
        }
    )
    result = safe_path_with_query(request)
    assert result == "/api/example?page=1&token=%2A%2A%2A&password=%2A%2A%2A"
    assert "secret" not in result
    assert "123456" not in result


def test_non_business_probe_requests_are_not_logged():
    assert should_log_request("/hybridaction/zybTrackerStatisticsAction") is False
    assert should_log_request("/favicon.ico") is False
    assert should_log_request("/api/health") is True


def test_china_day_converts_to_utc_bounds():
    start, end = china_day_utc_bounds(date(2026, 6, 23))
    assert start == datetime(2026, 6, 22, 16, 0, 0)
    assert end == datetime(2026, 6, 23, 16, 0, 0)


def test_normal_admin_cannot_reset_another_admin_password():
    service = AdminService(MagicMock())
    target = User(id=2, username="admin_two", real_name="管理员", role="admin", is_active=True)
    current = User(id=1, username="admin", real_name="普通管理员", role="admin", is_active=True)
    service.user_repo.get_by_id = MagicMock(return_value=target)

    with pytest.raises(HTTPException) as exc:
        service.reset_password(target.id, "new-password", current)

    assert exc.value.status_code == 403
