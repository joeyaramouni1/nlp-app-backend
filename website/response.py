from typing import Optional

from pydantic import BaseModel, constr


class SummarizeResponse(BaseModel):
    summary: Optional[str]


class AnswerResponse(BaseModel):
    answer: Optional[constr(strip_whitespace=True, min_length=1, max_length=10000)]


class ConvertResponse(BaseModel):
    convert: Optional[str]
