from fastapi import HTTPException
from pydantic import BaseModel, validator

# summarization
MIN_LENGTH = 15
# q and a
LENGTH_CONTEXT_THRESHOLD = int(1e6)
LENGTH_QUESTION_THRESHOLD = int(1e3)


class SummarizeRequest(BaseModel):
    input: str

    @validator("input")
    def validate_input(cls, v):  # noqa
        if len(v) < MIN_LENGTH:
            raise HTTPException(status_code=400, detail=(f"Input must have at least {MIN_LENGTH} characters"))
        return v


class AnswerRequest(BaseModel):
    text_input: str
    question_input: str

    @validator("text_input")
    def text_input_validator(cls, v):  # noqa
        if len(v) < MIN_LENGTH or len(v) >= LENGTH_CONTEXT_THRESHOLD:
            raise HTTPException(
                status_code=400,
                detail=(f"Text input must be between {MIN_LENGTH} and {LENGTH_CONTEXT_THRESHOLD} characters"),  # noqa
            )
        return v

    @validator("question_input")
    def question_input_validator(cls, v):  # noqa
        if len(v) < MIN_LENGTH or len(v) >= LENGTH_QUESTION_THRESHOLD:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Question input must be between {MIN_LENGTH} and {LENGTH_QUESTION_THRESHOLD} characters"
                ),  # noqa
            )
        return v
