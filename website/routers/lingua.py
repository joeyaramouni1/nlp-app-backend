import logging

from fastapi import APIRouter, Header, UploadFile

from website import response
from website.nlp import q_and_a_ktrain, summarization, video_to_text_whisper
from website.request import AnswerRequest, SummarizeRequest
from website.utils.security import check_token_validity

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/api/summarize", status_code=200, response_model=response.SummarizeResponse)
def summarize(request: SummarizeRequest, authorization: str = Header(None)):
    check_token_validity(authorization)
    words = request.input.split()
    short_text = " ".join(words[:7]) if len(words) > 1 else " ".join(words)
    try:
        summary = summarization(request)
        logger.info(f"Successfully summarized text: {short_text}...")
        return response.SummarizeResponse(summary=summary)
    except Exception as e:
        logger.error(f"Error occurred while summarizing text: {short_text}..., Error: {str(e)}")
        raise


@router.post("/api/answer", status_code=200)
def answer(request: AnswerRequest, authorization: str = Header(None)):
    check_token_validity(authorization)
    try:
        answer = q_and_a_ktrain(request)
        logger.info(f"Successfully answered question: {request.question_input}")
        return {"answer": answer}
    except Exception as e:
        logger.error(f"Error occurred while answering question: {request.question_input}, Error: {str(e)}")
        raise


@router.post("/api/upload", status_code=200, response_model=response.ConvertResponse)
def convert(file: UploadFile, authorization: str = Header(None)):
    check_token_validity(authorization)
    try:
        convert = video_to_text_whisper(file)
        logger.info(f"Successfully converted video: {file.filename}")
        return response.ConvertResponse(convert=convert)
    except Exception as e:
        logger.error(f"Error occurred while converting video: {file.filename}, Error: {str(e)}")
        raise
