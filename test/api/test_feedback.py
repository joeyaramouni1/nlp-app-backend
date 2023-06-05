from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from main import app
from website.sql_app import crud

client = TestClient(app)


def test_create_feedback(monkeypatch):
    feedback_data = {"content": "Test feedback content"}
    monkeypatch.setattr(crud, "create_user_feedback", MagicMock(return_value=True))
    
    response = client.post("/feedback", json=feedback_data)
    assert response.status_code == 200
    assert response.json() == {"message": "Feedback submitted successfully"}
