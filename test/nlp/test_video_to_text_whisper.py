from website.nlp import allowed_file

VALID_FILE_PATH = "website/audio_file/test_video.mp4"
INVALID_FILE_PATH = "website/audio_file/test_incorrect_input.rtf"


def test_allowed_file():
    # Test valid file format
    filename = "test_video.mp4"
    for filename in ["test_video.mp4", "test_video.MP4"]:
        assert allowed_file(filename)

    for filename in ["test_video.avi", "test_video"]:
        assert not allowed_file(filename)


# # TODO store video in cloud
# def test_video_to_text_whisper_valid_input():
#     # Test valid input
#     if os.path.exists(VALID_FILE_PATH):
#         file = open(VALID_FILE_PATH, "rb")
#         result = video_to_text_whisper(UploadFile(file=file, filename=os.path.split(VALID_FILE_PATH)[1]))
#         assert isinstance(result, str)
#         assert len(result) > 0
#     else:
#         print("File not found at path:", VALID_FILE_PATH)


# def test_video_to_text_whisper_invalid_input():
#     # Test invalid file type
#     if os.path.exists(INVALID_FILE_PATH):
#         file = open(INVALID_FILE_PATH, "rb")
#         with pytest.raises(HTTPException) as excinfo:
#             video_to_text_whisper(UploadFile(file=file, filename=os.path.split(INVALID_FILE_PATH)[1]))
#         assert excinfo.value.status_code == 400
#         assert "Invalid file type" in excinfo.value.detail
#     else:
#         print("File not found at path:", INVALID_FILE_PATH)
