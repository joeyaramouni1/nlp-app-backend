import os

from config import config
from website.nlp import YouTubeVideoUploader

youtube_uploader = YouTubeVideoUploader()


def test_upload_video_youtube():
    link = "https://www.youtube.com/watch?v=YLslsZuEaNE"
    filename = "test_video.mp4"
    path = f"{config.VIDEO_FILE_DIRECTORY}/{filename}"
    youtube_uploader.upload_video_youtube(link, filename)
    assert os.path.exists(path)
    os.remove(path)


def test_convert_youtube_url():
    # Test case 1: URL in the first format
    url1 = "https://youtu.be/1HykwUsOePg"
    expected_url1 = "https://www.youtube.com/watch?v=1HykwUsOePg"
    assert youtube_uploader.convert_youtube_url(url1) == expected_url1

    # Test case 2: URL in the second format
    url2 = "https://www.youtube.com/watch?v=abcd1234"
    assert youtube_uploader.convert_youtube_url(url2) == url2

    # Test case 3: Non-YouTube URL
    url3 = "https://example.com"
    assert youtube_uploader.convert_youtube_url(url3) == url3

    # Test case 4: URL with query parameters
    url4 = "https://youtu.be/abcd1234?param1=value1&param2=value2"
    expected_url4 = "https://www.youtube.com/watch?v=abcd1234"
    assert youtube_uploader.convert_youtube_url(url4) == expected_url4
