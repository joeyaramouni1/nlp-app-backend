from fastapi import APIRouter, Header, UploadFile

from website import response
from website.nlp import q_and_a_ktrain, summarization, video_to_text_whisper
from website.request import AnswerRequest, SummarizeRequest
from website.utils.security import check_token_validity

router = APIRouter()


@router.post("/api/summarize", status_code=200, response_model=response.SummarizeResponse)
def summarize(request: SummarizeRequest, authorization: str = Header(None)):
    check_token_validity(authorization)
    summary = summarization(request)
    return response.SummarizeResponse(summary=summary)


@router.post("/api/answer", status_code=200)
def answer(request: AnswerRequest, authorization: str = Header(None)):
    check_token_validity(authorization)
    answer = q_and_a_ktrain(request)
    return {"answer": answer}


# TODO should we use async?
# TODO add unit tests
@router.post("/api/upload", status_code=200, response_model=response.ConvertResponse)
def convert(file: UploadFile, authorization: str = Header(None)):
    check_token_validity(authorization)
    convert = video_to_text_whisper(file)
    return response.ConvertResponse(convert=convert)
