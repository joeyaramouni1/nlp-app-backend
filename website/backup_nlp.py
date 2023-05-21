# import hashlib
# import logging
# import os
# import re
# from cgitb import html
# from typing import List, Optional, Tuple

# import pandas as pd
# import whisper
# from ktrain.text import SimpleQA
# from pydub import AudioSegment
# from pytube import YouTube
# from summarizer import TransformerSummarizer

# from config import config
# from website.request import AnswerRequest, SummarizeRequest

# logger = logging.getLogger(__name__)

# # Create a global dictionary to store SimpleQA instances
# simple_qa_cache = {}


# def summarization(summarize_request: SummarizeRequest) -> str:
#     gpt2_model = TransformerSummarizer(transformer_type="GPT2", transformer_model_key="gpt2-medium")
#     return "".join(gpt2_model(summarize_request.input, min_length=config.SUMMARY_MIN_LENGTH))


# def q_and_a_ktrain(answer_request: AnswerRequest) -> Optional[html]:
#     # TODO Clear the simple_qa_cache and indexdir daily
#     root_dir = os.path.join(os.path.dirname(os.path.realpath(__file__)), config.QA_INDEXDIR_ROOT)
#     if not os.path.exists(root_dir):
#         os.makedirs(root_dir)
#     context_hash = hashlib.sha1(answer_request.text_input.encode()).hexdigest()[:8]
#     index_dir = os.path.join(root_dir, context_hash)
#     if not os.path.exists(index_dir):
#         SimpleQA.initialize_index(index_dir)
#         SimpleQA.index_from_list(
#             [answer_request.text_input],
#             index_dir,
#             commit_every=len([answer_request.text_input]),
#             multisegment=True,
#             procs=4,
#             breakup_docs=True,
#         )
#     # Check if the SimpleQA instance is already in the cache
#     if index_dir in simple_qa_cache:
#         qa = simple_qa_cache[index_dir]
#     else:
#         qa = SimpleQA(index_dir)
#         simple_qa_cache[index_dir] = qa
#     answers = qa.ask(answer_request.question_input)
#     results = ktrain_postprocess(answers)
#     return results[1]


# def ktrain_postprocess(answers: List[str]) -> Optional[Tuple[pd.DataFrame, html]]:
#     if not answers:
#         na = "<div><font color='red'> No answer found </font></div>"
#         return pd.DataFrame(), na
#     dfdata = []
#     for a in answers:
#         answer_text = a["answer"]
#         snippet_html = (
#             "<div>"
#             + a["sentence_beginning"]
#             + " <font color='green'>"
#             + a["answer"]
#             + "</font> "
#             + a["sentence_end"]
#             + "</div>"
#         )
#         confidence = a["confidence"]
#         dfdata.append([answer_text, snippet_html, confidence])
#     df = pd.DataFrame(
#         dfdata,
#         columns=["Candidate Answer", "Context", "Conf."],
#     )
#     df["Conf."] = round(df["Conf."], 2)
#     return df, df.to_html(render_links=True, escape=False)


# def allowed_file(filename: str) -> bool:
#     """
#     Check if the uploaded file is of a valid format.
#     :param filename: The name of the file being uploaded.
#     :return: True if the file is of a valid format, False otherwise.
#     """
#     match = re.search(r"\.([a-zA-Z0-9]+)$", filename)
#     if match and match.group(1).lower() == config.VIDEO_EXTENSION:
#         return True
#     return False


# def video_to_text_whisper(video_path: str) -> str:
#     """
#     Convert the audio from the video file to text using the whisper library.
#     :param video_path: The video path.
#     :return: The transcribed text from the video file.
#     """
#     try:
#         model = whisper.load_model("base")
#         result = model.transcribe(video_path, fp16=False)
#         # Delete the temporary wav file
#         # os.remove(video_path)
#         return result["text"]
#     except Exception as e:
#         logger.error(f"Could not convert video to text because of: {e}")
#         raise


# def upload_video(file) -> None:
#     try:
#         if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
#             os.mkdir(config.VIDEO_FILE_DIRECTORY)
#         audio = AudioSegment.from_file(file.file, format=config.VIDEO_EXTENSION)
#         audio.export(config.VIDEO_FILEPATH, format=config.VIDEO_EXTENSION)
#         return
#     except Exception as e:
#         logger.error(f"Could not upload video {file.filename} because of: {e}")
#         raise


# def upload_video_youtube(link: str) -> None:
#     try:
#         if not os.path.exists(config.VIDEO_FILE_DIRECTORY):
#             os.mkdir(config.VIDEO_FILE_DIRECTORY)
#         yt = YouTube(link)
#         stream = yt.streams.get_highest_resolution()
#         stream.download(output_path=config.VIDEO_FILE_DIRECTORY, filename=config.YOUTUBE_VIDEO_FILENAME)
#         return
#     except Exception as e:
#         logger.error(f"Could not upload youtube video {link} because of: {e}")
#         raise


# def q_and_a(answer_request: AnswerRequest) -> str:
#     question_answering = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
#     return question_answering(context=answer_request.text_input, question=answer_request.question_input)["answer"]


# def video_to_text_sr(file) -> str:
#     # convert from mp4 --> wav
#     audio = AudioSegment.from_file(file, format="mp4")
#     audio.export(VIDEO_FILEPATH, format="wav")

#     # convert from wav --> text
#     r = sr.Recognizer()
#     with sr.AudioFile(VIDEO_FILEPATH) as source:
#         audio = r.record(source)
#     text = r.recognize_google(audio)
#     return text


# def video_to_text_sr_chunks(file):
#     # convert mp4 to wav
#     audio = AudioSegment.from_file(file, format=VIDEO_EXTENSION)
#     audio.export(VIDEO_FILEPATH, format="wav")

#     audio = AudioSegment.from_wav(VIDEO_FILEPATH)
#     text = ""
#     chunks = make_chunks(audio, chunk_length=CHUNK_LENGTH_MS)
#     try:
#         os.mkdir("audio_chunks")
#     except (FileExistsError):
#         pass
#     os.chdir("audio_chunks")

#     i = 0
#     for chunk in chunks:
#         chunk_silent = AudioSegment.silent(duration=SILENT_LENGTH_MS)
#         audio_chunk = chunk_silent + chunk + chunk_silent
#         print("saving chunk{0}.wav".format(i))
#         audio_chunk.export("./chunk{0}.wav".format(i), bitrate="192k", format="wav")
#         filename = "chunk" + str(i) + ".wav"
#         print("Processing chunk " + str(i))
#         file = filename
#         r = sr.Recognizer()
#         with sr.AudioFile(file) as source:
#             r.adjust_for_ambient_noise(source)
#             audio_listened = r.listen(source)
#         try:
#             # try converting it to text
#             rec = r.recognize_google(audio_listened)
#             # write the output to the file.
#             text += rec + "."
#         except sr.UnknownValueError:
#             print("Could not understand audio")
#         except sr.RequestError:
#             print("Could not request results. check your internet connection")
#         i += 1
#     os.chdir("..")
#     return text
