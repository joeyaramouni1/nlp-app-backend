# SummarQ NLP Backend

FastAPI backend for SummarQ, providing text summarization, question answering,
document and media transcription, user authentication, saved items, and feedback.

## Features

- **Text summarization** powered by OpenAI Chat Completions
- **Context-aware question answering** across text up to the configured size limit
- **Document conversion** for PDF and DOCX files
- **Audio and video transcription** with OpenAI Whisper
- **YouTube transcription** using subtitles when available, with Whisper as a fallback
- **JWT authentication** with secure HTTP cookies
- **User-owned items** and optional-feedback storage
- **SQLite for local development** and MySQL/RDS support for production
- **Interactive API docs** through FastAPI's Swagger UI
- **Docker and Locust support** for containerized development and load testing

## Technology Stack

| Area | Technology |
| --- | --- |
| API | FastAPI, Uvicorn |
| Language | Python 3.9 |
| NLP | OpenAI GPT-3.5 and Whisper |
| Database | SQLAlchemy, SQLite, MySQL/RDS |
| Authentication | PyJWT, Passlib |
| Validation | Pydantic |
| Dependency management | Poetry |
| Containerization | Docker Compose |
| Testing and QA | Pytest, Coverage, Flake8, Black, isort, mypy |
| Load testing | Locust |

## Requirements

- Python 3.9.4
- Poetry 1.3.2
- FFmpeg
- Docker and Docker Compose (optional)
- An OpenAI API key for summarization, question answering, and Whisper transcription

## Quick Start

### Poetry

1. Install the required system dependencies:

   ```bash
   brew install asdf direnv ffmpeg git openssl readline sqlite3 xz zlib libpq librdkafka
   ```

2. Activate the repository's pinned Python version:

   ```bash
   asdf plugin add python
   asdf install
   ```

3. Install Poetry and project dependencies:

   ```bash
   pip install poetry==1.3.2
   make setup.project
   ```

4. Export the required environment variables:

   ```bash
   export OPENAI_API_KEY="your-openai-api-key"
   export JWT_SECRET_KEY="replace-this-in-production"
   export ALLOWED_ORIGINS="http://localhost:3000"
   ```

5. Start the API:

   ```bash
   poetry run uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

The API is then available at `http://localhost:8000`.

- Interactive Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health check: `http://localhost:8000/health`

### Docker Compose

Set the OpenAI key in your shell, then start the backend:

```bash
export OPENAI_API_KEY="your-openai-api-key"
docker compose up --build backend
```

With the older Docker Compose plugin, use:

```bash
docker-compose up --build backend
```

## Configuration

| Variable | Default | Description |
| --- | --- | --- |
| `OPENAI_API_KEY` | None | OpenAI API key used for Chat Completions and Whisper |
| `APP_ENV` | `localhost` | Uses SQLite outside production; set to `production` for RDS |
| `JWT_SECRET_KEY` | `secret` | Secret used to sign JWT cookies |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | Comma-separated CORS origins |
| `LOG_LEVEL` | `INFO` | Application log level |
| `ROLLBAR_TOKEN` | None | Optional Rollbar server-side token |
| `COOKIE_KEY` | `access_token` | Authentication cookie name |
| `COOKIE_SAME_SITE` | `none` | Cookie `SameSite` policy |
| `COOKIE_HTTPONLY` | `True` | Whether the authentication cookie is HTTP-only |
| `COOKIE_SECURE` | `False` | Whether the authentication cookie requires HTTPS |
| `RDS_USERNAME` | None | MySQL/RDS username |
| `RDS_PASSWORD` | None | MySQL/RDS password |
| `RDS_ENDPOINT` | None | MySQL/RDS host |
| `RDS_PORT` | None | MySQL/RDS port |
| `RDS_DB_NAME` | None | MySQL/RDS database name |

For production, set `APP_ENV=production` and provide all `RDS_*` variables.
The application uses `sqlite:///./sql_app.db` when `APP_ENV` is not `production`.

> [!IMPORTANT]
> Change `JWT_SECRET_KEY` and production cookie settings before deployment.
> Do not commit API keys or database credentials to the repository.

## API Overview

### Health

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Basic service health check |

### Authentication

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `POST` | `/users/signup/` | None | Create a user and set an authentication cookie |
| `POST` | `/users/login/` | None | Log in and set an authentication cookie |
| `GET` | `/is_authenticated` | Cookie | Check the current authentication state |
| `GET` | `/users/logout` | Cookie | Clear the authentication cookie |

### NLP

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/summarize` | Summarize text into a requested number of sentences |
| `POST` | `/answer` | Answer a question from supplied context |
| `POST` | `/upload` | Extract text from PDF, DOCX, or supported audio/video |
| `POST` | `/upload_youtube` | Extract a YouTube transcript or transcribe the audio |

### Items and Feedback

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `POST` | `/users/items/` | Cookie | Create an item for the authenticated user |
| `GET` | `/users/items/` | Cookie | List the user's item titles |
| `GET` | `/users/items/{item_id}` | Cookie | Get an item description |
| `DELETE` | `/users/items/{item_id}` | Cookie | Delete an item |
| `POST` | `/feedback` | Optional cookie | Submit feedback anonymously or as a user |

## Example Requests

### Summarize text

```bash
curl -X POST "http://localhost:8000/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Summarize this text with the context that should be retained.",
    "sentences": 2
  }'
```

### Answer a question

```bash
curl -X POST "http://localhost:8000/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "text_input": "FastAPI is a modern, high-performance Python web framework.",
    "question_input": "What kind of framework is FastAPI?"
  }'
```

### Upload a document or media file

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@./example.pdf"
```

Supported PDF and DOCX uploads are detected by MIME type. Supported audio and
video formats include MP4, MOV, MP3, WAV, MPEG, M4A, WebM, and MPGA.

### Transcribe a YouTube video

```bash
curl -X POST "http://localhost:8000/upload_youtube" \
  -H "Content-Type: application/json" \
  -d '{"link": "https://www.youtube.com/watch?v=VIDEO_ID"}'
```

## Database

Database tables are created automatically when the application starts.

- **Local:** SQLite at `./sql_app.db`
- **Production:** MySQL/RDS when `APP_ENV=production`

The SQLAlchemy models cover users, items, and feedback. Authentication is backed
by JWT cookies, and item and feedback routes use the configured database session.

## Testing

Run the test suite locally:

```bash
make test.local
```

Run tests in Docker:

```bash
make test.be
```

Run formatting and linters:

```bash
make format
make lints
```

For the stricter lint and type-checking suite:

```bash
make lints.strict
```

## Load Testing

Start the backend and Locust container:

```bash
make load-test.be
```

Locust is then available at `http://localhost:8089`.

## Project Structure

```text
.
├── main.py                 # FastAPI application setup
├── config.py               # Environment-backed configuration
├── website/
│   ├── nlp.py              # Summarization, transcription, PDF, and DOCX logic
│   ├── request.py          # Pydantic request models
│   ├── response.py         # Pydantic response models
│   ├── routers/            # HTTP route modules
│   ├── sql_app/            # SQLAlchemy models, schemas, and CRUD helpers
│   └── utils/              # Authentication and database utilities
├── test/                   # Unit and integration tests
├── terraform/              # AWS infrastructure configuration
├── Dockerfile
├── docker-compose.yaml
├── Makefile
└── pyproject.toml
```

## Deployment

The included Docker image installs Python 3.9.4 dependencies with Poetry,
starts Uvicorn, and exposes port `8000`. The repository also includes Terraform
configuration for AWS infrastructure; review and configure the Terraform files
and provider variables before applying them.

Before deploying:

- Set a strong `JWT_SECRET_KEY`
- Configure RDS variables and `APP_ENV=production`
- Set `COOKIE_SECURE=True` behind HTTPS
- Set an appropriate comma-separated `ALLOWED_ORIGINS`
- Provide `OPENAI_API_KEY`
- Provide `ROLLBAR_TOKEN` if Rollbar reporting is enabled

## Troubleshooting

### OpenAI requests fail

Confirm that `OPENAI_API_KEY` is exported in the shell used to start the API.

### FFmpeg is missing

Install it through Homebrew:

```bash
brew install ffmpeg
```

For Docker, FFmpeg is installed by the Dockerfile.

### Python dependency installation fails

Confirm the active Python version is exactly `3.9.4`:

```bash
python --version
poetry env use "$(python -c 'import sys; print(sys.executable)')"
```

If the environment is stale, remove and recreate it:

```bash
make setup.uninstall
make setup.project
```

### Database connection fails

For local development, set `APP_ENV` to anything other than `production` to use
SQLite. For production, verify `RDS_USERNAME`, `RDS_PASSWORD`, `RDS_ENDPOINT`,
`RDS_PORT`, and `RDS_DB_NAME`.
