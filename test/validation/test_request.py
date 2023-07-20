import pytest
from fastapi import HTTPException

from config import config
from website.request import AnswerRequest, ConvertYoutubeRequest, SummarizeRequest


def test_summarize_valid_input():
    request = SummarizeRequest(input="a" * config.SUMMARY_MIN_LENGTH, sentences=5)
    assert request.input == "a" * config.SUMMARY_MIN_LENGTH


def test_summarize_invalid_input():
    input = "a" * (config.SUMMARY_MIN_LENGTH - 1)
    with pytest.raises(HTTPException) as exception:
        SummarizeRequest(input=input, sentences=5)
    assert str(exception.value.detail) == f"Input must be more than {config.SUMMARY_MIN_LENGTH} characters"


def test_answer_text_input_validator_valid():
    text_input = "This is a valid text input string"
    ar = AnswerRequest(text_input=text_input, question_input="This is a test question input")
    assert ar.text_input == text_input


def test_answer_text_input_validator_invalid():
    text_input = "a" * (config.CONTEXT_MAX_LENGTH + 1)
    with pytest.raises(HTTPException) as exception:
        AnswerRequest(text_input=text_input, question_input="This is a test question input")
    assert str(exception.value.detail) == (
        f"Text Size Limit Exceeded: context must be less than {config.CONTEXT_MAX_LENGTH} characters"
    )


def test_answer_question_input_validator_valid():
    question_input = "This is a valid question input string"
    ar = AnswerRequest(text_input="This is a test text input", question_input=question_input)
    assert ar.question_input == question_input


def test_question_input_validator_invalid():
    question_input = "a" * (config.CONTEXT_MAX_LENGTH + 1)
    with pytest.raises(HTTPException) as exception:
        AnswerRequest(text_input="This is a test text input", question_input=question_input)
    assert str(exception.value.detail) == (
        f"Text Size Limit Exceeded: question must be less than {config.CONTEXT_MAX_LENGTH} characters"
    )


def test_valid_youtube_link():
    # Test a valid YouTube link
    ConvertYoutubeRequest(link="https://www.youtube.com/watch?v=dQw4w9WgXcQ")


def test_invalid_youtube_link():
    # Test an invalid YouTube link
    with pytest.raises(HTTPException):
        ConvertYoutubeRequest(link="https://www.notarealwebsite.com")


def test_valid_mobile_youtube_link():
    # Test a valid mobile YouTube link
    ConvertYoutubeRequest(link="https://m.youtube.com/watch?v=dQw4w9WgXcQ")


def test_empty_youtube_link():
    # Test an empty link
    with pytest.raises(HTTPException):
        ConvertYoutubeRequest(link="")


def test_youtube_link_without_https():
    # Test a YouTube link without https
    ConvertYoutubeRequest(link="www.youtube.com/watch?v=dQw4w9WgXcQ")


def test_youtube_link_without_www():
    # Test a YouTube link without www
    ConvertYoutubeRequest(link="https://youtube.com/watch?v=dQw4w9WgXcQ")


def test_youtube_short_link():
    # Test a short YouTube link
    ConvertYoutubeRequest(link="https://youtu.be/dQw4w9WgXcQ")
