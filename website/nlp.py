import logging
import os
import re

import openai
import whisper
from pydub import AudioSegment
from pytube import YouTube

from config import config
from website.request import AnswerRequest, SummarizeRequest

logger = logging.getLogger(__name__)

openai.api_key = os.getenv("OPENAI_API_KEY")


def get_completion(prompt: str, role: str = "user", model: str = "gpt-3.5-turbo") -> str:
    messages = [{"role": role, "content": prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message["content"]


def summarization(summarize_request: SummarizeRequest) -> str:
    # TODO add input parameter for word limit
    prompt = f"""
    Your task is to generate a short summary of a text.

    Summarize the text below, delimited by triple \
    backticks, in at most 30 words.

    Review: ```{summarize_request.input}```
    """
    return get_completion(prompt)


def q_and_a(answer_request: AnswerRequest) -> str:
    prompt = f"""
    Your task is to answer a question from a text.
    The text will be given below in double backticks.
    The question will be given below in triple backticks.

    Here is the text: ``{answer_request.text_input}``
    Here is the question: ```{answer_request.question_input}```

    If the text does not contain the answer to the question, \
    then simply write \"No answer found.\"
    -------------------------------------------------------------
    Otherwise if the text contains only one answer to the question, \
    then give a short 3 sentences summary of the answer.
    -------------------------------------------------------------
    Otherwise if the text contains multiple answers to the question, \
    build a table with 2 columns called Summary and Answer. \
    In the first column include a very short summary of each answer using maximum 3 words.
    In the second column include each answer using maximum 10 words.
    -------------------------------------------------------------
    Format the output of this prompt as HTML.
    Place the output of this prompt in a <div> element.
    Return the <div> element.
    """
    return get_completion(prompt)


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


def video_to_text_whisper(video_path: str) -> str:
    """
    Convert the audio from the video file to text using the whisper library.
    :param video_path: The video path.
    :return: The transcribed text from the video file.
    """
    try:
        model = whisper.load_model("base")
        result = model.transcribe(video_path, fp16=False)
        # Delete the temporary wav file
        # os.remove(video_path)
        return result["text"]
    except Exception as e:
        logger.error(f"Could not convert video to text because of: {e}")
        raise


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
        stream = yt.streams.get_highest_resolution()
        stream.download(output_path=config.VIDEO_FILE_DIRECTORY, filename=config.YOUTUBE_FILENAME)
        return
    except Exception as e:
        logger.error(f"Could not upload youtube video {link} because of: {e}")
        raise
