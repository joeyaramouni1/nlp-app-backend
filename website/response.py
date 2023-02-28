from typing import Optional

from pydantic import BaseModel, constr


class SummarizeResponse(BaseModel):
    summary: Optional[str]


class AnswerResponse(BaseModel):
    answer: Optional[constr()]


class ConvertResponse(BaseModel):
    convert: Optional[str]
