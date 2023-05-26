import os

from config import config
from website.nlp import upload_video_youtube


def test_upload_video_youtube():
    link = "https://www.youtube.com/watch?v=YLslsZuEaNE"
    filename = "test_video.mp4"
    path = f"{config.VIDEO_FILE_DIRECTORY}/{filename}"
    upload_video_youtube(link, filename)
    assert os.path.exists(path)
    os.remove(path)
