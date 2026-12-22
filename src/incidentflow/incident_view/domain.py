"""Pure rules for MOD-04: the elapsed-time wording. No I/O."""
from datetime import datetime, timezone

_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"      # how the database stores times (UTC)


class NotFound(Exception):
    """The incident does not exist."""


def parse_time(value: str | None) -> datetime | None:
    try:
        return datetime.strptime(value, _FORMAT).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def elapsed_words(then: str | None, now: datetime) -> str:
    """How long ago `then` was, in plain words, rounded down (spec: Rules)."""
    when = parse_time(then)
    if when is None:
        return "time unknown"
    seconds = (now - when).total_seconds()
    if seconds < 0:
        return "just now"
    if seconds < 60:
        return "less than a minute ago"
    if seconds < 3600:
        return _ago(int(seconds // 60), "minute")
    if seconds < 86400:
        return _ago(int(seconds // 3600), "hour")
    return _ago(int(seconds // 86400), "day")


def _ago(n: int, unit: str) -> str:
    return f"{n} {unit}{'' if n == 1 else 's'} ago"


def count_words(n: int, one: str, many: str | None = None) -> str:
    return f"{n} {one if n == 1 else (many or one + 's')}"
