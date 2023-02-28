import pytest
from fastapi import HTTPException

from config import config
from website.request import AnswerRequest, SummarizeRequest


def test_summarize_valid_input():
    request = SummarizeRequest(input="a" * config.SUMMARY_MIN_LENGTH)
    assert request.input == "a" * config.SUMMARY_MIN_LENGTH


def test_summarize_invalid_input():
    with pytest.raises(HTTPException) as excinfo:
        SummarizeRequest(input="a" * (config.SUMMARY_MIN_LENGTH - 1))

    assert str(excinfo.value.detail) == f"Input must have at least {config.SUMMARY_MIN_LENGTH} characters"


def test_answer_text_input_validator_valid():
    text_input = "This is a valid text input string"
    ar = AnswerRequest(text_input=text_input, question_input="This is a test question input")
    assert ar.text_input == text_input


def test_answer_text_input_validator_invalid():
    text_input = "a" * (config.LENGTH_CONTEXT_THRESHOLD + 1)
    with pytest.raises(HTTPException) as exception:
        AnswerRequest(text_input=text_input, question_input="This is a test question input")
    assert str(exception.value.detail) == (
        f"Text input must be between {config.SUMMARY_MIN_LENGTH} and {config.LENGTH_CONTEXT_THRESHOLD} characters"
    )


def test_answer_question_input_validator_valid():
    question_input = "This is a valid question input string"
    ar = AnswerRequest(text_input="This is a test text input", question_input=question_input)
    assert ar.question_input == question_input


def test_question_input_validator_invalid():
    question_input = "a" * (config.LENGTH_QUESTION_THRESHOLD + 1)
    with pytest.raises(HTTPException) as exception:
        AnswerRequest(text_input="This is a test text input", question_input=question_input)
    assert str(exception.value.detail) == (
        f"Question input must be between {config.SUMMARY_MIN_LENGTH} and {config.LENGTH_QUESTION_THRESHOLD} characters"
    )
