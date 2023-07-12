import logging
import os

from fastapi import APIRouter, HTTPException, UploadFile
from rollbar.contrib.fastapi import add_to as rollbar_add_to

from config import config
from website import response
from website.nlp import (
    DocxProcessor,
    PDFProcessor,
    VideoProcessor,
    YouTubeVideoDownloader,
    q_and_a,
    summarization,
)
from website.request import AnswerRequest, ConvertYoutubeRequest, SummarizeRequest
from website.utils.generate_name import generate_unique_name

logger = logging.getLogger(__name__)
router = APIRouter()

youtube_uploader = YouTubeVideoDownloader()

rollbar_add_to(router)


@router.post("/summarize", status_code=200, response_model=response.SummarizeResponse)
def summarize(request: SummarizeRequest):
    words = request.input.split()
    short_text = " ".join(words[:7]) if len(words) > 1 else " ".join(words)
    try:
        summary = summarization(request)
        logger.info(f"Successfully summarized text: {short_text}...")
        return response.SummarizeResponse(summary=summary)
    except Exception as e:
        message = f"Error occurred while summarizing text: {short_text}..., Error: {str(e)}"
        logger.error(message)
        raise


@router.post("/answer", status_code=200)
def answer(request: AnswerRequest):
    try:
        answer = q_and_a(request)
        logger.info(f"Successfully answered question: {request.question_input}")
        return {"answer": answer}
    except Exception as e:
        message = f"Error occurred while answering question: {request.question_input}, Error: {str(e)}"
        logger.error(message)
        raise


@router.post("/upload", status_code=200, response_model=response.ConvertResponse)
def convert(file: UploadFile):
    video_processor = VideoProcessor(file)
    pdf_processor = PDFProcessor(file)
    docx_processor = DocxProcessor(file)
    if pdf_processor.is_pdf():
        filepath, _ = generate_unique_name(config.PDF_FILE_DIRECTORY, config.PDF_BASENAME, config.PDF_EXTENSION)
        try:
            pdf_processor.upload_pdf(filepath)
            logger.info(f"Successfully uploaded PDF: {file.filename}")
            convert = pdf_processor.pdf_to_text(filepath)
            logger.info(f"Successfully converted PDF: {file.filename}")
            os.remove(filepath) if os.path.exists(filepath) else None
            return response.ConvertResponse(convert=convert)
        except Exception as e:
            message = f"Error occurred while converting PDF: {file.filename}, Error: {str(e)}"
            os.remove(filepath) if os.path.exists(filepath) else None
            logger.error(message)
    elif docx_processor.is_docx():
        filepath, _ = generate_unique_name(config.DOCX_FILE_DIRECTORY, config.DOCX_BASENAME, config.DOCX_EXTENSION)
        try:
            docx_processor.upload_docx(filepath)
            logger.info(f"Successfully uploaded DOCX: {file.filename}")
            convert = docx_processor.docx_to_text(filepath)
            logger.info(f"Successfully converted DOCX: {file.filename}")
            os.remove(filepath) if os.path.exists(filepath) else None
            return response.ConvertResponse(convert=convert)
        except Exception as e:
            message = f"Error occurred while converting DOCX: {file.filename}, Error: {str(e)}"
            os.remove(filepath) if os.path.exists(filepath) else None
            logger.error(message)
    elif video_processor.is_supported_format():
        filepath, _ = generate_unique_name(config.VIDEO_FILE_DIRECTORY, config.VIDEO_BASENAME, config.AUDIO_EXTENSION)
        try:
            video_processor.upload_video(filepath)
            logger.info(f"Successfully uploaded video: {file.filename}")
            convert = video_processor.convert_video_to_text(filepath)
            logger.info(f"Successfully converted video: {file.filename}")
            os.remove(filepath) if os.path.exists(filepath) else None
            return response.ConvertResponse(convert=convert)
        except Exception as e:
            message = f"Error occurred while converting video: {file.filename}, Error: {str(e)}"
            logger.error(message)
            os.remove(filepath) if os.path.exists(filepath) else None
            raise
    else:
        message = f"The format of the file {file.filename} is not supported at this time. We are planning to support more formats in the near future."  # noqa
        raise HTTPException(status_code=400, detail=(message))


@router.post("/upload_youtube", status_code=200, response_model=response.ConvertResponse)
def convert_youtube(request: ConvertYoutubeRequest):
    filepath, filename = generate_unique_name(
        config.VIDEO_FILE_DIRECTORY, config.YOUTUBE_VIDEO_BASENAME, config.AUDIO_EXTENSION
    )
    try:
        # Attempt to extract subtitles first
        try:
            convert = youtube_uploader.extract_subtitles(request.link)
            logger.info(f"Successfully extracted subtitles from video: {request.link}")
        except Exception as e:
            # If extracting subtitles fails, download the video and convert it using Whisper
            logger.error(
                f"Could not extract subtitles from video: {request.link}, Error: {str(e)}. Trying Whisper conversion."
            )
            youtube_uploader.download_pt(request.link, filename)
            logger.info(f"Successfully uploaded video: {request.link}")
            convert = youtube_uploader.convert_video_to_text(filepath)
            logger.info(f"Successfully converted video: {request.link}")
            os.remove(filepath) if os.path.exists(filepath) else None
        return response.ConvertResponse(convert=convert)
    except Exception as e:
        message = f"Error occurred while converting video: {request.link}, Error: {str(e)}"
        logger.error(message)
        os.remove(filepath) if os.path.exists(filepath) else None
        raise
