from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

CHINA_TZ = ZoneInfo("Asia/Shanghai")


def china_today() -> date:
    return datetime.now(CHINA_TZ).date()


def china_day_utc_bounds(day: date) -> tuple[datetime, datetime]:
    """将北京时间自然日转换为数据库使用的 UTC naive 左闭右开区间。"""
    start_local = datetime.combine(day, time.min, tzinfo=CHINA_TZ)
    end_local = start_local + timedelta(days=1)
    start_utc = start_local.astimezone(timezone.utc).replace(tzinfo=None)
    end_utc = end_local.astimezone(timezone.utc).replace(tzinfo=None)
    return start_utc, end_utc
