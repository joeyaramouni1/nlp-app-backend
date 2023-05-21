from fastapi import HTTPException
from pydantic import BaseModel, validator

from config import config


class SummarizeRequest(BaseModel):
    input: str

    @validator("input")
    def validate_input(cls, v):  # noqa
        if len(v) < config.SUMMARY_MIN_LENGTH:
            raise HTTPException(
                status_code=400, detail=(f"Input must be more than {config.SUMMARY_MIN_LENGTH} characters" )
            )
        elif len(v) >= config.CHATGPT_CHARACTERS_LIMIT:
            raise HTTPException(
                status_code=400, detail=(f"Input must be less than {config.CHATGPT_CHARACTERS_LIMIT} characters" )
            )
        return v


class AnswerRequest(BaseModel):
    text_input: str
    question_input: str

    @validator("text_input")
    def text_input_validator(cls, v):  # noqa
        if len(v) < config.CONTEXT_MIN_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Context must be more than {config.CONTEXT_MIN_LENGTH} characters"  # noqa
                ),
            )
        elif len(v) >= config.CHATGPT_CHARACTERS_LIMIT:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Context must be less than {config.CHATGPT_CHARACTERS_LIMIT} characters"  # noqa
                ),
            )
        return v

    @validator("question_input")
    def question_input_validator(cls, v):  # noqa
        if len(v) < config.QUESTION_MIN_LENGTH or len(v) >= config.CHATGPT_CHARACTERS_LIMIT:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Question must be more than {config.QUESTION_MIN_LENGTH} characters"  # noqa
                ),
            )
        elif len(v) >= config.CHATGPT_CHARACTERS_LIMIT:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Question must be less than {config.CHATGPT_CHARACTERS_LIMIT} characters"  # noqa
                ),
            )
        return v


class ConvertYoutubeRequest(BaseModel):
    link: str
