from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

class QuestionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)

class Source(BaseModel):
    chunk_id: str
    title: str

class AnswerResponse(BaseModel):
    status: Literal["answered", "insufficient_information"]
    answer: str
    sources: list[Source]

app = FastAPI()

@app.get("/health")
def health_check():
    return { "status": "ok" }

@app.post("/api/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    return AnswerResponse(
        status="insufficient_information",
        answer="the available policies do not contain that information",
        sources=[],
    )
