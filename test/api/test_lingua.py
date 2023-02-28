from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from main import app
from website.request import AnswerRequest, SummarizeRequest
from website.response import AnswerResponse, SummarizeResponse
from website.routers import lingua
from website.utils.security import auth_handler

client = TestClient(app)


@pytest.fixture()
def summarization_input():
    input = {"input": "This is some long input text that needs to be summarized."}
    return SummarizeRequest(**input)


@pytest.fixture()
def summarization_output():
    output = {"summary": "This is the summary"}
    return SummarizeResponse(**output)


@pytest.fixture()
def q_and_a_input():
    input = {
        "text_input": "This is some long input text that needs to be answered",
        "question_input": "This is the answer",
    }
    return AnswerRequest(**input)


@pytest.fixture()
def q_and_a_output():
    output = {"answer": "This is the answer"}
    return AnswerResponse(**output)


def test_summarize_valid_input(monkeypatch, summarization_input, summarization_output):
    monkeypatch.setattr(auth_handler, "decode_token", MagicMock(return_value=True))
    monkeypatch.setattr(lingua, "summarization", MagicMock(return_value=summarization_output.summary))
    response = client.post(
        "/summarize",
        headers={"authorization": "valid_token"},
        json=summarization_input.dict(),
    )
    assert response.status_code == 200
    assert response.json() == summarization_output.dict()


def test_summarize_invalid_input(monkeypatch, summarization_input):
    monkeypatch.setattr(auth_handler, "decode_token", MagicMock(return_value=True))
    monkeypatch.setattr(lingua, "summarization", MagicMock(side_effect=HTTPException(status_code=400)))
    response = client.post("/summarize", headers={"authorization": "valid_token"}, json=summarization_input.dict())
    assert response.status_code == 400


def test_answer_valid_input(monkeypatch, q_and_a_input, q_and_a_output):
    monkeypatch.setattr(auth_handler, "decode_token", MagicMock(return_value=True))
    monkeypatch.setattr(lingua, "q_and_a_ktrain", MagicMock(return_value=q_and_a_output.answer))
    response = client.post("/answer", headers={"authorization": "valid_token"}, json=q_and_a_input.dict())
    assert response.status_code == 200
    assert response.json() == q_and_a_output.dict()


def test_answer_invalid_input(monkeypatch, q_and_a_input):
    monkeypatch.setattr(auth_handler, "decode_token", MagicMock(return_value=True))
    monkeypatch.setattr(lingua, "q_and_a_ktrain", MagicMock(side_effect=HTTPException(status_code=400)))
    response = client.post("/answer", headers={"authorization": "valid_token"}, json=q_and_a_input.dict())
    assert response.status_code == 400
