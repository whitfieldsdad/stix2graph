from typing import Optional, Union
import datetime


def to_date(v: Optional[Union[str, datetime.date, datetime.datetime, None]]) -> Optional[datetime.date]:
    """
    Convert an ISO 8601 timestamp, date, or datetime to a date.
    """
    v = to_datetime(v)
    return None if v is None else v.date()


def to_datetime(v: Optional[Union[str, datetime.date, datetime.datetime, None]]) -> Optional[datetime.datetime]:
    """
    Convert an ISO 8601 timestamp, date, or datetime to a datetime.

    Dates are converted to midnight. Timezones are preserved, and aren't added if missing.
    """
    if v is None or isinstance(v, datetime.datetime):
        return v
    if isinstance(v, datetime.date):
        return datetime.datetime.combine(v, datetime.time.min)
    return datetime.datetime.fromisoformat(v)


def to_utc_datetime(v: Optional[Union[str, datetime.date, datetime.datetime, None]]) -> Optional[datetime.datetime]:
    """
    Convert an ISO 8601 timestamp, date, or datetime to a UTC datetime. If the timezone is missing, UTC is assumed.
    """
    v = to_datetime(v)
    if v is None:
        return None
    if v.tzinfo is None:
        return v.replace(tzinfo=datetime.timezone.utc)
    return v.astimezone(datetime.timezone.utc)
