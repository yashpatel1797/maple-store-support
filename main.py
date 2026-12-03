from fastapi import FastAPI, HTTPException
from google.genai.errors import APIError as GeminiAPIError
from pydantic import BaseModel, Field, ConfigDict
from schemas import AnswerResponse
from answers import answer_question
from postgrest.exceptions import APIError as DatabaseAPIError
from httpx import TimeoutException as HttpxTimeout
from httpx2 import TimeoutException as Httpx2Timeout
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from usage_limits import reserve_daily_request
from fastapi import Request
from usage_limits import reserve_minute_request
import logging
import os
from ipaddress import ip_address

logger = logging.getLogger("uvicorn.error")
class QuestionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)


app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)
@app.get("/", response_class=FileResponse)
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/health")
def health_check(request: Request):
    if request.query_params.get("proxy_check"):
        logger.info(
            "Proxy diagnostic: xff=%r true_client=%r cf_client=%r",
            request.headers.get("x-forwarded-for", "")[:512],
            request.headers.get("true-client-ip", "")[:128],
            request.headers.get("cf-connecting-ip", "")[:128],
        )
    return { "status": "ok" }

@app.post("/api/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest, http_request: Request):
    try:
        if os.getenv("RENDER") == "true":
            raw_ip = http_request.headers.get("true-client-ip", "")

            try:
                client_ip = str(ip_address(raw_ip))
            except ValueError as error:
                raise HTTPException(
                    status_code=503,
                    detail="Unable to identify the client connection.",
                ) from error
        elif http_request.client is not None:
            client_ip = http_request.client.host
        else:
            raise HTTPException(
                status_code=503,
                detail="Unable to identify the client connection.",
            )

        if not reserve_minute_request(client_ip):
            raise HTTPException(
                status_code=429,
                detail="You've reached the per-minute request limit. Please try again next minute."
            )
        if not reserve_daily_request():
            raise HTTPException(
                status_code=429,
                detail="The demo has reached its daily request limit. Please try again after 5:30 AM India time."
            )
        return answer_question(request.question)
    except GeminiAPIError as error:
        logger.warning(
            "Gemini API failure: code=%s message=%s",
            error.code,
            error.message,
        )
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable. Please try again later."
        ) from error
    except DatabaseAPIError as error:
        raise HTTPException(
            status_code=503,
            detail="We couldn't search the policies. Please try again later.",
        ) from error
    except (HttpxTimeout, Httpx2Timeout) as error:
        raise HTTPException(
            status_code=504,
            detail="A required service took too long to respond. Please try again later.",
        ) from error
