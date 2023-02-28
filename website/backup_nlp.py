# def q_and_a(answer_request: AnswerRequest) -> str:
#     question_answering = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")
#     return question_answering(context=answer_request.text_input, question=answer_request.question_input)["answer"]


# def video_to_text_sr(file) -> str:
#     # convert from mp4 --> wav
#     audio = AudioSegment.from_file(file, format="mp4")
#     audio.export(VIDEO_CONVERTED_FILE_PATH, format="wav")

#     # convert from wav --> text
#     r = sr.Recognizer()
#     with sr.AudioFile(VIDEO_CONVERTED_FILE_PATH) as source:
#         audio = r.record(source)
#     text = r.recognize_google(audio)
#     return text


# def video_to_text_sr_chunks(file):
#     # convert mp4 to wav
#     audio = AudioSegment.from_file(file, format=VIDEO_ALLOWED_EXTENSION)
#     audio.export(VIDEO_CONVERTED_FILE_PATH, format="wav")

#     audio = AudioSegment.from_wav(VIDEO_CONVERTED_FILE_PATH)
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
