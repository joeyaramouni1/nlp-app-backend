from datetime import timedelta

from faker import Faker
from locust import between, task
from locust.contrib.fasthttp import FastHttpUser

from config import config
from website.routers.auth import encode_token

fake = Faker()


class AnswerUser(FastHttpUser):
    wait_time = between(1, 2.5)

    def on_start(self):
        self.token = self.generate_token()
        self.context_ = fake.text(max_nb_chars=config.CHATGPT_CHARACTERS_LIMIT)

    def generate_token(self):
        return encode_token(
            data={"sub": 1},
            expires_delta=timedelta(minutes=config.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    @task
    def answer(self):
        headers = {"Authorization": f"{self.token}"}
        data = {
            "text_input": self.context_,
            "question_input": fake.text(max_nb_chars=config.CHATGPT_CHARACTERS_LIMIT),
        }

        self.client.post(
            "/answer",
            headers=headers,
            json=data,
        )
