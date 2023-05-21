import logging
import os
import re

import openai
from fastapi import HTTPException
from pydub import AudioSegment
from pytube import YouTube

from config import config
from website.request import AnswerRequest, SummarizeRequest

logger = logging.getLogger(__name__)

openai.api_key = config.OPENAI_API_KEY


def get_completion(prompt: str, role: str = "user", model: str = "gpt-3.5-turbo") -> str:
    messages = [{"role": role, "content": prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message["content"]


def summarization(summarize_request: SummarizeRequest) -> str:
    if len(summarize_request.input) >= config.CHATGPT_CHARACTERS_LIMIT:
        message = f"Input must be less than about {config.CHATGPT_CHARACTERS_LIMIT} characters"
        logger.error(message)
        raise HTTPException(status_code=400, detail=message)
    try:
        # TODO add input parameter for response word limit
        prompt = f"""
        Your task is to generate a short summary of a text.

        Summarize the text below, delimited by triple \
        backticks.

        Review: ```{summarize_request.input}```
        """
        return get_completion(prompt)
    except Exception as e:
        message = f"Could not summarize the text because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=message)


def q_and_a(answer_request: AnswerRequest) -> str:
    if any(
        [len(x) > config.CHATGPT_CHARACTERS_LIMIT for x in [answer_request.text_input, answer_request.question_input]]
    ):
        message = f"Context and question must be less than about {config.CHATGPT_CHARACTERS_LIMIT} characters"
        logger.error(message)
        raise HTTPException(
            status_code=400,
            detail=message,
        )
    try:
        prompt = f"""
        Your task is to answer a question from a text.
        The text will be given below in double backticks.
        The question will be given below in triple backticks.

        Here is the text: ``{answer_request.text_input}``
        Here is the question: ```{answer_request.question_input}```

        If the text does not contain the answer to the question, \
        then simply write \"No answer found.\"
        -------------------------------------------------------------
        Otherwise if the text contains the answer to the question, \
        then give a short 3 sentences summary of the answer.
        """
        return get_completion(prompt)
    except Exception as e:
        message = f"Could not answer the question because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=message)


def allowed_file(filename: str) -> bool:
    """
    Check if the uploaded file is of a valid format.
    :param filename: The name of the file being uploaded.
    :return: True if the file is of a valid format, False otherwise.
    """
    match = re.search(r"\.([a-zA-Z0-9]+)$", filename)
    if match and match.group(1).lower() == config.VIDEO_EXTENSION:
        return True
    return False


def get_file_size(file_path: str) -> float:
    file_size = os.path.getsize(file_path)
    file_size_mb = file_size / (1024 * 1024)
    return file_size_mb


def video_to_text_whisper(video_path: str) -> str:
    """
    Convert the audio from the video file to text using the whisper library.
    :param video_path: The video path.
    :return: The transcribed text from the video file.
    """
    file_size_mb = get_file_size(video_path)
    if file_size_mb >= config.WHISPER_SIZE_LIMIT_MB:
        message = f"Video must be less than {config.WHISPER_SIZE_LIMIT_HOURS} hour"
        logger.error(message)
        raise HTTPException(status_code=400, detail=message)
    try:
        audio_file = open(video_path, "rb")
        result = openai.Audio.translate("whisper-1", audio_file)
        # Delete the temporary wav file
        # os.remove(video_path)
        return result["text"]
    except Exception as e:
        message = f"Could not convert video to text because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=(message))


def upload_video(file) -> None:
    try:
        if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
            os.mkdir(config.VIDEO_FILE_DIRECTORY)
        audio = AudioSegment.from_file(file.file, format=config.VIDEO_EXTENSION)
        audio.export(config.VIDEO_FILEPATH, format=config.VIDEO_EXTENSION)
        return
    except Exception as e:
        logger.error(f"Could not upload video {file.filename} because of: {e}")
        raise


def upload_video_youtube(link: str) -> None:
    try:
        if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
            os.mkdir(config.VIDEO_FILE_DIRECTORY)
        yt = YouTube(link)
        stream = yt.streams.filter(only_audio=True).first()
        stream.download(output_path=config.VIDEO_FILE_DIRECTORY, filename=config.YOUTUBE_FILENAME)
        return
    except Exception as e:
        logger.error(f"Could not upload youtube video {link} because of: {e}")
        raise
