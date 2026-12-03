from database import get_database
from datetime import datetime, timezone
from config import DAILY_REQUEST_LIMIT, PER_MINUTE_REQUEST_LIMIT
from hashlib import sha256

def reserve_request(
        bucket: str,
        window_start: datetime,
        limit: int,
) -> bool:
    database = get_database()

    response = database.rpc(
        "reserve_request",
        {
            "p_bucket": bucket,
            "p_window_start": window_start.isoformat(),
            "p_limit": limit,
        },
    ).execute()

    if not isinstance(response.data, bool):
        raise ValueError("The counter returned an unexpected result.")

    return response.data

def reserve_daily_request() -> bool:
    now = datetime.now(timezone.utc)
    window_start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    return reserve_request(
        bucket="demo-daily",
        window_start=window_start,
        limit=DAILY_REQUEST_LIMIT,
    )

def reserve_minute_request(client_ip: str) -> bool:
    now = datetime.now(timezone.utc)
    window_start = now.replace(second=0, microsecond=0)

    client_hash = sha256(client_ip.encode("utf-8")).hexdigest()

    return reserve_request(
        bucket=f"client-minute:{client_hash}",
        window_start=window_start,
        limit=PER_MINUTE_REQUEST_LIMIT,
    )