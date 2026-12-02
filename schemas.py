from typing import Literal

from pydantic import BaseModel

class Source(BaseModel):
    chunk_id: str
    title: str

class AnswerResponse(BaseModel):
    status: Literal["answered", "insufficient_information"]
    answer: str
    sources: list[Source]

class GeneratedAnswer(BaseModel):
    status: Literal["answered", "insufficient_information"]
    answer: str
    source_ids: list[str]

    