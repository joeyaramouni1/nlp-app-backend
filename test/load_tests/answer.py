from datetime import timedelta
from tarfile import CONTTYPE

from faker import Faker
from locust import between, task
from locust.contrib.fasthttp import FastHttpUser

from website.routers.auth import create_access_token

fake = Faker()

ACCESS_TOKEN_EXPIRE_MINUTES = 240
CONTEXT_MAX_LENGTH = 100_000
QUESTION_MAX_LENGTH = 40


class AnswerUser(FastHttpUser):
    wait_time = between(1, 2.5)

    def on_start(self):
        self.token = self.generate_token()
        self.context_ = fake.text(max_nb_chars=CONTEXT_MAX_LENGTH)

    def generate_token(self):
        return create_access_token(
            data={"sub": 1},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    @task
    def Answer(self):
        headers = {"Authorization": f"{self.token}"}
        data = {
            "text_input": self.context_,
            "question_input": fake.text(max_nb_chars=QUESTION_MAX_LENGTH),
        }

        self.client.post(
            "/answer",
            headers=headers,
            json=data,
        )
