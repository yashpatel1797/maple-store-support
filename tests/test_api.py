import unittest
from unittest.mock import patch
from postgrest.exceptions import APIError as DatabaseAPIError
from fastapi.testclient import TestClient
from google.genai.errors import APIError
from httpx import TimeoutException as HttpxTimeout
from httpx2 import TimeoutException as Httpx2Timeout
from main import app


class AskEndpointTests(unittest.TestCase):
    def setUp(self):
        minute_patch = patch(
            "main.reserve_minute_request",
            return_value=True,
        )
        self.addCleanup(minute_patch.stop)
        minute_patch.start()
        counter_patch = patch(
            "main.reserve_daily_request",
            return_value=True,
        )
        self.addClassCleanup(counter_patch.stop)
        counter_patch.start()
    def test_gemini_failure_returns_503(self):
        simulated_error = APIError(
            503,
            {"error": {"message": "Simulated service failure"}},
        )

        with patch(
            "main.answer_question",
            side_effect=simulated_error,
        ) as mock_answer:
            with TestClient(app) as client:
                response = client.post(
                    "/api/ask",
                    json={"question": "Can I return a gift card?"},
                )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "detail": (
                    "The AI service is temporarily unavailable. "
                    "Please try again later."
                )
            },
        )
        mock_answer.assert_called_once_with("Can I return a gift card?")

    def test_database_failure_returns_503(self):
        simulated_error = DatabaseAPIError(
            {
                "message": "Simulated database failure",
                "code": "42501",
                "hint": None,
                "details": None,
            }
        )

        with patch(
            "main.answer_question",
            side_effect=simulated_error,
        ) as mock_answer:
            with TestClient(app) as client:
                response = client.post(
                    "/api/ask",
                    json={"question": "Can I return a gift card?"},
                )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {
                "detail": (
                    "We couldn't search the policies. "
                    "Please try again later."
                )
            },
        )
        mock_answer.assert_called_once_with("Can I return a gift card?")

    def test_invalid_questions_do_not_call_answering(self):
        invalid_questions = ["", "   ", "x" * 1001]

        for question in invalid_questions:
            with self.subTest(question_length=len(question)):
                with patch("main.answer_question") as mock_answer:
                    with TestClient(app) as client:
                        response = client.post(
                            "/api/ask",
                            json={"question": question},
                        )

                    self.assertEqual(response.status_code, 422)
                    mock_answer.assert_not_called()

    def test_network_timeouts_return_504(self):
        for timeout_type in (HttpxTimeout, Httpx2Timeout):
            with self.subTest(timeout_type=timeout_type.__module__):
                with patch(
                    "main.answer_question",
                    side_effect=timeout_type("Simulated timeout"),
                ) as mock_answer:
                    with TestClient(app) as client:
                        response = client.post(
                            "/api/ask",
                            json={"question": "Can I return a gift card?"},
                        )

                self.assertEqual(response.status_code, 504)
                self.assertEqual(
                    response.json(),
                    {
                        "detail": (
                            "A required service took too long to respond. "
                            "Please try again later."
                        )
                    },
                )
                mock_answer.assert_called_once_with(
                    "Can I return a gift card?"
                )

    def test_daily_limit_blocks_answering(self):
        with patch(
            "main.reserve_daily_request",
            return_value=False,
        ) as mock_counter:
            with patch("main.answer_question") as mock_answer:
                with TestClient(app) as client:
                    response = client.post(
                        "/api/ask",
                        json={"question": "Can I return a gift card?"},
                    )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(
            response.json(),
            {
                "detail": (
                    "The demo has reached its daily request limit. Please try again after 5:30 AM India time."
                )
            },
        )
        mock_counter.assert_called_once_with()
        mock_answer.assert_not_called()

    def test_minute_limit_blocks_further_work(self):
        with patch(
            "main.reserve_minute_request",
            return_value=False,
        ) as mock_minute:
            with patch("main.reserve_daily_request") as mock_daily:
                with patch("main.answer_question") as mock_answer:
                    with TestClient(app) as client:
                        response = client.post(
                            "/api/ask",
                            json={"question": "Can I return a gift card?"},
                        )

        self.assertEqual(response.status_code, 429)
        self.assertEqual(
            response.json(),
            {
                "detail": (
                    "You've reached the per-minute request limit. Please try again next minute."
                )
            },
        )
        mock_minute.assert_called_once()
        mock_daily.assert_not_called()
        mock_answer.assert_not_called()

    def test_render_uses_platform_client_ip(self):
        with patch.dict("os.environ", {"RENDER": "true"}):
            with patch(
                "main.reserve_minute_request",
                return_value=False,
            ) as mock_minute:
                with TestClient(app) as client:
                    response = client.post(
                        "/api/ask",
                        json={"question": "Can I return a gift card?"},
                        headers={
                            "True-Client-IP": "198.51.100.7",
                            "X-Forwarded-For": "203.0.113.123",
                        },
                    )

        self.assertEqual(response.status_code, 429)
        mock_minute.assert_called_once_with("198.51.100.7")

    