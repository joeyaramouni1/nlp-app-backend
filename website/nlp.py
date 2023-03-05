import hashlib
import os
import re
from cgitb import html
from typing import List, Optional, Tuple

import pandas as pd
import whisper
from ktrain.text import SimpleQA
from pydub import AudioSegment
from summarizer import TransformerSummarizer

from config import config
from website.request import AnswerRequest, SummarizeRequest

# Create a global dictionary to store SimpleQA instances
simple_qa_cache = {}


def summarization(summarize_request: SummarizeRequest) -> str:
    gpt2_model = TransformerSummarizer(transformer_type="GPT2", transformer_model_key="gpt2-medium")
    return "".join(gpt2_model(summarize_request.input, min_length=config.SUMMARY_MIN_LENGTH))


def q_and_a_ktrain(answer_request: AnswerRequest) -> Optional[html]:
    # TODO Clear the simple_qa_cache and indexdir daily
    root_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), config.QA_INDEXDIR_ROOT)
    if not os.path.exists(root_dir):
        os.makedirs(root_dir)
    context_hash = hashlib.sha1(answer_request.text_input.encode()).hexdigest()[:8]
    index_dir = os.path.join(root_dir, context_hash)
    if not os.path.exists(index_dir):
        SimpleQA.initialize_index(index_dir)
        SimpleQA.index_from_list(
            [answer_request.text_input],
            index_dir,
            commit_every=len([answer_request.text_input]),
            multisegment=True,
            procs=4,
            breakup_docs=True,
        )
    # Check if the SimpleQA instance is already in the cache
    if index_dir in simple_qa_cache:
        qa = simple_qa_cache[index_dir]
    else:
        qa = SimpleQA(index_dir)
        simple_qa_cache[index_dir] = qa
    answers = qa.ask(answer_request.question_input)
    results = ktrain_postprocess(answers)
    return results[1]


def ktrain_postprocess(answers: List[str]) -> Optional[Tuple[pd.DataFrame, html]]:
    if not answers:
        na = "<div><font color='red'> No answer found </font></div>"
        return pd.DataFrame(), na
    dfdata = []
    for a in answers:
        answer_text = a["answer"]
        snippet_html = (
            "<div>"
            + a["sentence_beginning"]
            + " <font color='green'>"
            + a["answer"]
            + "</font> "
            + a["sentence_end"]
            + "</div>"
        )
        confidence = a["confidence"]
        dfdata.append([answer_text, snippet_html, confidence])
    df = pd.DataFrame(
        dfdata,
        columns=["Candidate Answer", "Context", "Conf."],
    )
    df["Conf."] = round(df["Conf."], 2)
    return df, df.to_html(render_links=True, escape=False)


def allowed_file(filename: str) -> bool:
    """
    Check if the uploaded file is of a valid format.
    :param filename: The name of the file being uploaded.
    :return: True if the file is of a valid format, False otherwise.
    """
    match = re.search(r"\.([a-zA-Z0-9]+)$", filename)
    if match and match.group(1).lower() == config.VIDEO_ALLOWED_EXTENSION:
        return True
    return False


def video_to_text_whisper(file) -> str:
    """
    Convert the audio from the video file to text using the whisper library.
    :param file: The video file.
    :return: The transcribed text from the video file.
    """
    # if not allowed_file(file.filename):
    #     raise HTTPException(status_code=400, detail="Invalid file type")
    if not os.path.exists(config.VIDEO_FILE_DIRECTOR):
        os.mkdir(config.VIDEO_FILE_DIRECTOR)
    # convert from mp4 --> wav
    audio = AudioSegment.from_file(file.file, format=config.VIDEO_ALLOWED_EXTENSION)
    audio.export(config.VIDEO_CONVERTED_FILE_PATH, format=config.VIDEO_CONVERTED_EXTENSION)
    model = whisper.load_model("base")
    result = model.transcribe(config.VIDEO_CONVERTED_FILE_PATH, fp16=False)
    # Delete the temporary wav file
    os.remove(config.VIDEO_CONVERTED_FILE_PATH)
    return result["text"]
