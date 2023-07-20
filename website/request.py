import re

from fastapi import HTTPException
from pydantic import BaseModel, validator

from config import config


class SummarizeRequest(BaseModel):
    input: str
    sentences: int

    @validator("input")
    def validate_input(cls, v):  # noqa
        if len(v) < config.SUMMARY_MIN_LENGTH:
            raise HTTPException(
                status_code=400, detail=(f"Input must be more than {config.SUMMARY_MIN_LENGTH} characters")
            )
        # we are sending a request to the api with a text up to the size limit
        elif len(v) >= config.CONTEXT_MAX_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Text Size Limit Exceeded: input must be less than {config.CONTEXT_MAX_LENGTH} characters"
                ),  # noqa
            )
        return v

    @validator("sentences")
    def validate_sentences(cls, v):  # noqa
        if v < config.MIN_SENTENCES or v > config.MAX_SENTENCES:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Requested number of sentences in the summary must be between {config.MIN_SENTENCES} and {config.MAX_SENTENCES}"  # noqa
                ),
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
                detail=(f"Context must be more than {config.CONTEXT_MIN_LENGTH} characters"),  # noqa
            )
        # we are truncating the context into multiple chunks and sending different api request
        elif len(v) >= config.CONTEXT_MAX_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Text Size Limit Exceeded: context must be less than {config.CONTEXT_MAX_LENGTH} characters"  # noqa
                ),
            )
        return v

    @validator("question_input")
    def question_input_validator(cls, v):  # noqa
        if len(v) < config.QUESTION_MIN_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=(f"Question must be more than {config.QUESTION_MIN_LENGTH} characters"),  # noqa
            )
        elif len(v) >= config.CONTEXT_MAX_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Text Size Limit Exceeded: question must be less than {config.CONTEXT_MAX_LENGTH} characters"
                ),  # noqa
            )
        return v


class ConvertYoutubeRequest(BaseModel):
    link: str

    @validator("link")
    def is_youtube_link(cls, v):  # noqa
        pattern = r"(https?://)?((www|m)\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/"
        if not re.match(pattern, v):
            raise HTTPException(
                status_code=400,
                detail=(f"Invalid YouTube URL"),  # noqa
            )
        return v
