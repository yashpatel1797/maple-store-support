import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from usage_limits import reserve_request


class UsageLimitTests(unittest.TestCase):
    def test_reservation_sends_formatted_timestamp(self):
        window_start = datetime(2026, 1, 1, tzinfo=timezone.utc)

        with patch("usage_limits.get_database") as mock_get_database:
            database = mock_get_database.return_value
            database.rpc.return_value.execute.return_value.data = True

            allowed = reserve_request(
                bucket="test-bucket",
                window_start=window_start,
                limit=2,
            )

        self.assertTrue(allowed)
        database.rpc.assert_called_once_with(
            "reserve_request",
            {
                "p_bucket": "test-bucket",
                "p_window_start": "2026-01-01T00:00:00+00:00",
                "p_limit": 2,
            },
        )