FROM python:3.9.4

WORKDIR /app

COPY poetry.lock pyproject.toml /app/

RUN apt-get update && apt-get install -y ffmpeg curl

RUN pip3 install poetry==1.3.2
RUN poetry config virtualenvs.create false
RUN poetry install
RUN pip3 install git+https://github.com/joeyaramouni1/pytube.git@master

COPY . . 

EXPOSE 8000

RUN apt-get clean
RUN rm -rf /var/lib/apt/lists/*

CMD ["uvicorn", "main:app", "--host=0.0.0.0", "--reload"]
