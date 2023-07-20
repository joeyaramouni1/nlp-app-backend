import os

from youtube_transcript_api import TranscriptsDisabled

from config import config
from website.nlp import YouTubeVideoProcessor

youtube_uploader = YouTubeVideoProcessor()


def test_download_pt():
    link = "https://www.youtube.com/watch?v=YLslsZuEaNE"
    filename = "test_video.mp4"
    path = f"{config.VIDEO_FILE_DIRECTORY}/{filename}"
    youtube_uploader.download_pt(link, filename)
    assert os.path.exists(path)
    os.remove(path)


def test_download_dl():
    link = "https://www.youtube.com/watch?v=YLslsZuEaNE"
    filename = "test_video.mp3"
    path = f"{config.VIDEO_FILE_DIRECTORY}/{filename}"
    youtube_uploader.download_dl(link, filename)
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

    # Test case 3: URL with query parameters
    url4 = "https://youtu.be/abcd1234?param1=value1&param2=value2"
    expected_url4 = ("https://www.youtube.com/watch?v=abcd1234", "abcd1234")
    assert youtube_uploader.convert_url(url4) == expected_url4

    # Test case 4: URL with query parameters and feature tag
    url4 = "https://www.youtube.com/watch?v=_1g18sjIfl4&feature=youtu.be"
    expected_url4 = ("https://www.youtube.com/watch?v=_1g18sjIfl4", "_1g18sjIfl4")
    assert youtube_uploader.convert_url(url4) == expected_url4

    # Test case 5: Mobile URL format
    url5 = "https://m.youtube.com/watch?v=A1y5SRnoV0U"
    expected_url5 = ("https://www.youtube.com/watch?v=A1y5SRnoV0U", "A1y5SRnoV0U")
    assert youtube_uploader.convert_url(url5) == expected_url5


def test_extract_subtitles():
    links_and_substrings = [
        {
            "link": "https://www.youtube.com/watch?v=0okuAwqTHs0",
            "substring": "MacBook Air for the first time ever in 15 inches.",
        },  # manual english
        {
            "link": "https://www.youtube.com/watch?v=1G6zBn-os5c",
            "substring": "i'm the presidency of mack publications",
        },  # auto english
        {
            "link": "https://www.youtube.com/watch?v=4hN_WSCPvmI",
            "substring": "en japonés se dice así siniestros irán humo",
        },  # auto spanish
    ]

    for item in links_and_substrings:
        link = item["link"]
        expected_substring = item["substring"]
        transcript_text = youtube_uploader.extract_subtitles(link)
        assert expected_substring in transcript_text, f"Expected substring not found in transcript for {link}"


def test_extract_subtitles_no_transcript():
    link = "https://www.youtube.com/watch?v=2U3I_bqnpBw"  # a video known to not have subtitles
    try:
        youtube_uploader.extract_subtitles(link)
    except Exception as e:
        assert isinstance(e, TranscriptsDisabled), f"Expected TranscriptsDisabled, but got {type(e)}"
