from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from schemas import AnswerResponse
from answers import answer_question

class QuestionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)


app = FastAPI()

@app.get("/health")
def health_check():
    return { "status": "ok" }

@app.post("/api/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):
    return answer_question(request.question)
