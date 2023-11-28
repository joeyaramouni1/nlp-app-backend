import logging
import mimetypes
import os
import re
from urllib.parse import parse_qs, urlparse

import docx2txt
import openai
from fastapi import HTTPException, UploadFile
from pdfminer.high_level import extract_text
from pydub import AudioSegment
from pytube import YouTube
from youtube_transcript_api import NoTranscriptFound, YouTubeTranscriptApi
from yt_dlp import YoutubeDL

from config import config
from website.request import AnswerRequest, SummarizeRequest

logger = logging.getLogger(__name__)

openai.api_key = config.OPENAI_API_KEY


def get_completion(prompt: str, role: str = "user", model: str = "gpt-3.5-turbo-16k") -> str:
    messages = [{"role": role, "content": prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message["content"]


def summarization(summarize_request: SummarizeRequest) -> str:
    try:
        input = summarize_request.input
        text = input[: config.CHATGPT_CHARACTERS_LIMIT] if len(input) > config.CHATGPT_CHARACTERS_LIMIT else input
        prompt = f"""
        Your task is to generate a short summary of a text.

        Summarize the text below, delimited by triple \
        backticks in {summarize_request.sentences} sentence(s).

        Review: ```{text}```
        """
        return get_completion(prompt)
    except Exception as e:
        message = f"Could not summarize the text because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=(message))


def q_and_a(answer_request: AnswerRequest) -> str:
    try:
        text_input = answer_request.text_input
        question_input = answer_request.question_input
        default_message = "No answer found."
        prompt_template = """
        Your task is to answer a question from a text.
        The text will be given below in double backticks.
        The question will be given below in triple backticks.

        Here is the text: ``{text}``
        Here is the question: ```{question}```

        If the text does not contain the answer to the question, \
        then simply write "{default_message}"
        -------------------------------------------------------------
        Otherwise, if the text contains the answer to the question, \
        then give a short 3-sentence summary of the answer.
        """

        if len(text_input) > config.CHATGPT_CHARACTERS_LIMIT:
            chunk_size = config.CHATGPT_CHARACTERS_LIMIT
            num_chunks = len(text_input) // chunk_size
            remainder = len(text_input) % chunk_size

            chunks = [text_input[i * chunk_size : (i + 1) * chunk_size] for i in range(num_chunks)]
            if remainder > 0:
                chunks.append(text_input[-remainder:])
            for idx, chunk in enumerate(chunks):
                print(idx)
                prompt = prompt_template.format(text=chunk, question=question_input, default_message=default_message)
                answer = get_completion(prompt)
                if default_message not in answer:
                    return answer
            return default_message
        else:
            prompt = prompt_template.format(text=text_input, question=question_input, default_message=default_message)
            return get_completion(prompt)

    except Exception as e:
        message = f"Could not answer the question because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=(message))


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
    if get_file_size(video_path) >= config.WHISPER_SIZE_LIMIT_MB:
        message = f"Videos that are not from YouTube or that does not have YouTube subtitles must be less than approximately {config.WHISPER_SIZE_LIMIT_MINS} mins. We are actively working to increase this limit soon."  # noqa
        logger.error(message)
        raise HTTPException(status_code=400, detail=message)
    try:
        audio_file = open(video_path, "rb")
        result = openai.Audio.translate("whisper-1", audio_file)
        return result["text"]
    except Exception as e:
        message = f"Could not convert video to text because of: {e}"
        logger.error(message)
        raise HTTPException(status_code=400, detail=(message))


class VideoProcessor:
    def __init__(self, file: UploadFile):
        self.file = file
        self.file_extension = self.file.filename.split(".")[-1].lower()

    def is_supported_format(self) -> bool:
        return self.file_extension in config.SUPPORTED_VIDEO_FORMATS

    def upload_video(self, filepath: str) -> None:
        try:
            if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
                os.mkdir(config.VIDEO_FILE_DIRECTORY)
            audio = AudioSegment.from_file(self.file.file, format=config.VIDEO_EXTENSION)
            audio.export(filepath, format=config.VIDEO_EXTENSION, bitrate=config.BITRATE)
        except Exception as e:
            message = f"Could not upload video {self.file.filename} because of: {e}"
            logger.error(message)
            raise HTTPException(status_code=400, detail=(message))

    def convert_video_to_text(self, video_path: str) -> str:
        return video_to_text_whisper(video_path)


class YouTubeVideoProcessor:
    def __init__(self):
        if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
            os.mkdir(config.VIDEO_FILE_DIRECTORY)

    def convert_url(self, url):
        parsed_url = urlparse(url)
        video_id = ""
        if parsed_url.netloc == "youtu.be":
            video_id = parsed_url.path.lstrip("/")
        else:
            query_params = parse_qs(parsed_url.query)
            video_id = query_params.get("v", [""])[0]
        new_url = f"https://www.youtube.com/watch?v={video_id}"
        return new_url, video_id

    def download_pt(self, link: str, filename: str) -> None:
        try:
            link, _ = self.convert_url(link)
            yt = YouTube(link)
            stream = yt.streams.filter(only_audio=True).first()
            stream.download(output_path=config.VIDEO_FILE_DIRECTORY, filename=filename)
        except Exception as e:
            logger.error(f"Could not download youtube video {link} because of: {e}")
            raise HTTPException(
                status_code=400,
                detail="Sorry, we cannot convert this YouTube video. We are actively working to fix this issue. Please select another video for now.",  # noqa
            )

    def download_dl(self, link: str, filename: str) -> None:
        try:
            link, _ = self.convert_url(link)
            filename_without_extension, _ = os.path.splitext(filename)
            ydl_opts = {
                "format": "worst",
                "outtmpl": f"{config.VIDEO_FILE_DIRECTORY}/{filename_without_extension}",
                "postprocessors": [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "52",
                    }
                ],
            }
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([link])
        except Exception as e:
            logger.error(f"Could not download youtube video {link} because of: {e}")
            raise HTTPException(
                status_code=400,
                detail="Sorry, we cannot convert this YouTube video. We are actively working to fix this issue. Please select another video for now.",  # noqa
            )

    def extract_subtitles(self, link: str, language: str = "en") -> str:
        try:
            _, video_id = self.convert_url(link)
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            try:
                transcript = transcript_list.find_transcript([language])
            except NoTranscriptFound:
                for t in transcript_list:
                    transcript = t
            lines = [line["text"] for line in transcript.fetch()]
            transcript_text = " ".join(lines)

            # Replace newline characters and backslashes with a space
            transcript_text = transcript_text.replace("\n", " ")
            # Remove all occurrences of text within square brackets
            transcript_text = re.sub(r"\[.*?\]", "", transcript_text)

            return transcript_text
        except Exception as e:
            logger.error(f"Could not extract subtitles from youtube video {link} because of: {e}")
            raise

    def convert_video_to_text(self, video_path: str) -> str:
        return video_to_text_whisper(video_path)


class PDFProcessor:
    def __init__(self, file: UploadFile):
        self.file = file
        self.filename = file.filename

    def is_pdf(self) -> bool:
        return mimetypes.guess_type(self.filename)[0] == "application/pdf"

    def upload_pdf(self, filepath: str) -> None:
        try:
            if not os.path.exists(config.PDF_FILE_DIRECTORY):
                os.mkdir(config.PDF_FILE_DIRECTORY)
            with open(filepath, "wb") as f:
                f.write(self.file.file.read())
            return
        except Exception as e:
            message = f"Could not upload PDF {self.filename} because of: {e}"
            logger.error(message)
            raise HTTPException(status_code=400, detail=(message))

    def pdf_to_text(self, file_path: str) -> str:
        try:
            return extract_text(file_path)
        except Exception as e:
            message = f"Could not convert PDF to text because of: {e}"
            logger.error(message)
            raise HTTPException(status_code=400, detail=(message))


class DocxProcessor:
    def __init__(self, file: UploadFile):
        self.file = file

    def is_docx(self) -> bool:
        return (
            mimetypes.guess_type(self.file.filename)[0]
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

    def upload_docx(self, filepath: str) -> None:
        try:
            if not os.path.exists(config.DOCX_FILE_DIRECTORY):
                os.mkdir(config.DOCX_FILE_DIRECTORY)
            with open(filepath, "wb") as f:
                f.write(self.file.file.read())
        except Exception as e:
            message = f"Could not upload DOCX {self.file.filename} because of: {str(e)}"
            logger.error(message)
            raise HTTPException(status_code=400, detail=(message))

    def docx_to_text(self, file_path: str) -> str:
        try:
            return docx2txt.process(file_path)
        except Exception as e:
            message = f"Could not convert DOCX to text because of: {str(e)}"
            logger.error(message)
            raise HTTPException(status_code=400, detail=(message))
