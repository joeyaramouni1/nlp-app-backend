from datetime import timedelta

from locust import HttpUser, SequentialTaskSet, between, task

from website.routers.auth import create_access_token

ACCESS_TOKEN_EXPIRE_MINUTES = 100_000


class ItemTaskSet(SequentialTaskSet):
    @task
    def create_item_for_user(self):
        headers = {"Authorization": f"{self.parent.token}"}
        data = {"title": "New Item", "description": "This is a new item"}
        self.client.post(f"/users/{self.parent.get_user_id()}/items/", headers=headers, json=data)

    @task
    def extract_items_title_for_user(self):
        headers = {"Authorization": f"{self.parent.token}"}
        self.client.get(f"/users/{self.parent.get_user_id()}/items/", headers=headers)

    @task
    def extract_item_description_for_user(self):
        headers = {"Authorization": f"{self.parent.token}"}
        self.client.get(f"/users/{self.parent.get_user_id()}/items/{self.parent.get_item_id()}", headers=headers)

    @task
    def remove_item_for_user(self):
        headers = {"Authorization": f"{self.parent.token}"}
        self.client.delete(f"/users/{self.parent.get_user_id()}/items/{self.parent.get_item_id()}", headers=headers)


class ItemUser(HttpUser):
    tasks = [ItemTaskSet]
    wait_time = between(1, 2.5)

    def on_start(self):
        self.token = self.generate_token()

    def generate_token(self):
        return create_access_token(
            data={"sub": 1},
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    def get_user_id(self):
        return 1

    def get_item_id(self):
        return 1
