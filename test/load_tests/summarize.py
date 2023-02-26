from datetime import timedelta

from faker import Faker
from locust import between, task
from locust.contrib.fasthttp import FastHttpUser

from website.routers.auth import create_access_token

fake = Faker()

ACCESS_TOKEN_EXPIRE_MINUTES = 240
MAX_LENGTH = 100_000


class SummarizeUser(FastHttpUser):
    wait_time = between(1, 2.5)

    def on_start(self):
        self.token = self.generate_token()

    def generate_token(self):
        return create_access_token(
            data={"sub": 1},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    @task
    def summarize(self):
        headers = {"Authorization": f"{self.token}"}
        data = {"input": fake.text(max_nb_chars=MAX_LENGTH)}

        self.client.post(
            "/summarize",
            headers=headers,
            json=data,
        )
