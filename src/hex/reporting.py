"""Group timezone-aware case timestamps by the Indian hospital reporting day."""
from datetime import timedelta, timezone
from .facility_recommendation import timestamp

IST = timezone(timedelta(hours=5, minutes=30))


def reporting_day(value):
    return timestamp(value).astimezone(IST).date()
