import logging
import os

from fastapi import APIRouter, Depends, UploadFile

from config import config
from website import response
from website.nlp import (
    q_and_a,
    summarization,
    upload_video,
    upload_video_youtube,
    video_to_text_whisper,
)
from website.request import AnswerRequest, ConvertYoutubeRequest, SummarizeRequest
from website.utils.security import auth_handler
from website.utils.generate_name import generate_unique_name

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/summarize", status_code=200, response_model=response.SummarizeResponse)
def summarize(request: SummarizeRequest, _=Depends(auth_handler.authenticate_user)):
    words = request.input.split()
    short_text = " ".join(words[:7]) if len(words) > 1 else " ".join(words)
    try:
        summary = summarization(request)
        logger.info(f"Successfully summarized text: {short_text}...")
        return response.SummarizeResponse(summary=summary)
    except Exception as e:
        logger.error(f"Error occurred while summarizing text: {short_text}..., Error: {str(e)}")
        raise


@router.post("/answer", status_code=200)
def answer(request: AnswerRequest, _=Depends(auth_handler.authenticate_user)):
    try:
        answer = q_and_a(request)
        logger.info(f"Successfully answered question: {request.question_input}")
        return {"answer": answer}
    except Exception as e:
        logger.error(f"Error occurred while answering question: {request.question_input}, Error: {str(e)}")
        raise


@router.post("/upload", status_code=200, response_model=response.ConvertResponse)
def convert(file: UploadFile, _=Depends(auth_handler.authenticate_user)):
    filepath, _ = generate_unique_name(config.VIDEO_FILE_DIRECTORY, config.VIDEO_BASENAME, config.AUDIO_EXTENSION)
    try:
        upload_video(file, filepath)
        logger.info(f"Successfully uploaded video: {file.filename}")
        convert = video_to_text_whisper(filepath)
        logger.info(f"Successfully converted video: {file.filename}")
        os.remove(filepath) if os.path.exists(filepath) else None
        return response.ConvertResponse(convert=convert)
    except Exception as e:
        logger.error(f"Error occurred while converting video: {file.filename}, Error: {str(e)}")
        os.remove(filepath) if os.path.exists(filepath) else None
        raise


@router.post("/upload_youtube", status_code=200, response_model=response.ConvertResponse)
def convert_youtube(request: ConvertYoutubeRequest, _=Depends(auth_handler.authenticate_user)):
    filepath, filename = generate_unique_name(
        config.VIDEO_FILE_DIRECTORY, config.YOUTUBE_VIDEO_BASENAME, config.AUDIO_EXTENSION
    )
    try:
        upload_video_youtube(request.link, filename)
        logger.info(f"Successfully uploaded video: {request.link}")
        convert = video_to_text_whisper(filepath)
        logger.info(f"Successfully converted video: {request.link}")
        os.remove(filepath) if os.path.exists(filepath) else None
        return response.ConvertResponse(convert=convert)
    except Exception as e:
        logger.error(f"Error occurred while converting video: {request.link}, Error: {str(e)}")
        os.remove(filepath) if os.path.exists(filepath) else None
        raise
