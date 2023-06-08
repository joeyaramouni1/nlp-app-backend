import os

from config import config
from website.nlp import YouTubeVideoDownloader

youtube_uploader = YouTubeVideoDownloader()


def test_download():
    link = "https://www.youtube.com/watch?v=YLslsZuEaNE"
    filename = "test_video.mp4"
    path = f"{config.VIDEO_FILE_DIRECTORY}/{filename}"
    youtube_uploader.download(link, filename)
    assert os.path.exists(path)
    os.remove(path)


def test_convert_url():
    # Test case 1: URL in the first format
    url1 = "https://youtu.be/1HykwUsOePg"
    expected_url1 = ("https://www.youtube.com/watch?v=1HykwUsOePg", "1HykwUsOePg")
    assert youtube_uploader.convert_url(url1) == expected_url1

    # Test case 2: URL in the second format
    url2 = "https://www.youtube.com/watch?v=abcd1234"
    expected_url2 = ("https://www.youtube.com/watch?v=abcd1234", "abcd1234")
    assert youtube_uploader.convert_url(url2) == expected_url2

    # Test case 3: Non-YouTube URL
    url3 = "https://example.com"
    assert youtube_uploader.convert_url(url3) == (url3, "")

    # Test case 4: URL with query parameters
    url4 = "https://youtu.be/abcd1234?param1=value1&param2=value2"
    expected_url4 = ("https://www.youtube.com/watch?v=abcd1234", "abcd1234")
    assert youtube_uploader.convert_url(url4) == expected_url4


def test_extract_subtitles():
    link = "https://www.youtube.com/watch?v=0okuAwqTHs0"  # a video known to have subtitles
    expected_substring = "MacBook Air for the first time ever in 15 inches."  # a known substring of the subtitles
    transcript_text = youtube_uploader.extract_subtitles(link)
    assert expected_substring in transcript_text
