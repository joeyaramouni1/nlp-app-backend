import os


class Config:
    def __init__(self) -> None:
        # env
        self.ENVIRONMENT: str = os.getenv("APP_ENV", "localhost")
        # jwt
        self.JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "secret")
        self.JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
        self.JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 60
        # logger
        self.LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
        # rds
        self.RDS_USERNAME = os.environ.get("RDS_USERNAME")
        self.RDS_PASSWORD = os.environ.get("RDS_PASSWORD")
        self.RDS_ENDPOINT = os.environ.get("RDS_ENDPOINT")
        self.RDS_PORT = os.environ.get("RDS_PORT")
        self.RDS_DB_NAME = os.environ.get("RDS_DB_NAME")
        self.RDS_DATABASE_URL = (
            f"mysql://{self.RDS_USERNAME}:{self.RDS_PASSWORD}@{self.RDS_ENDPOINT}:{self.RDS_PORT}/{self.RDS_DB_NAME}"
        )
        # origins
        self.ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
        # sqlite
        self.SQLITE_DATABASE_URL = "sqlite:///./sql_app.db"
        # text analysis
        self.CONTEXT_MAX_LENGTH = 1_000_000
        # summarization
        self.SUMMARY_MIN_LENGTH = 15
        self.MIN_SENTENCES = 1
        self.MAX_SENTENCES = 20
        # qa
        self.QA_INDEXDIR_ROOT = "indexdir"
        self.CONTEXT_MIN_LENGTH = 10
        self.QUESTION_MIN_LENGTH = 10
        # video to text
        self.BITRATE = "16k"
        self.VIDEO_FILE_DIRECTORY = "website/video_file"
        self.VIDEO_EXTENSION = "mp4"
        self.AUDIO_EXTENSION = "mp3"
        self.VIDEO_BASENAME = "video"
        self.SUPPORTED_VIDEO_FORMATS = set(["m4a", "mp3", "webm", "mp4", "mpga", "wav", "mpeg", "mov"])
        # youtube video to text
        self.YOUTUBE_VIDEO_BASENAME = "youtube_video"
        # pdf to text
        self.PDF_FILE_DIRECTORY = "website/pdf_file"
        self.PDF_BASENAME = "pdf"
        self.PDF_EXTENSION = "pdf"
        # docx to text
        self.DOCX_FILE_DIRECTORY = "website/docx_file"
        self.DOCX_BASENAME = "docx"
        self.DOCX_EXTENSION = "docx"
        # feedback
        self.FEEDBACK_MAX_LENGTH = 500
        # cookie
        self.COOKIE_KEY = os.getenv("COOKIE_KEY", "access_token")
        self.COOKIE_SAME_SITE = os.getenv("COOKIE_SAME_SITE", "none")
        self.COOKIE_HTTPONLY = bool(int(os.getenv("COOKIE_HTTPONLY", True)))
        self.COOKIE_SECURE = bool(int(os.getenv("COOKIE_SECURE", False)))
        # openai
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        self.CHATGPT_CHARACTERS_LIMIT = 15_000 * 2
        self.WHISPER_SIZE_LIMIT_MB = 25 / 3
        self.WHISPER_SIZE_LIMIT_MINS = 20
        # rollbar
        self.ROLLBAR_TOKEN = os.getenv("ROLLBAR_TOKEN")


config = Config()
