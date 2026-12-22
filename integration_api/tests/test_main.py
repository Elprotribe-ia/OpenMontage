import os

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_health_reports_generation_disabled():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["queue"] == "not_configured"
    assert body["runner"] == "not_connected"
    assert body["video_generation"] == "disabled"


def test_submit_requires_service_authentication():
    os.environ["ELPRO_SERVICE_TOKEN"] = "test-secret-token"
    response = client.post(
        "/v1/jobs",
        json={
            "request_id": "request-123",
            "user_ref": "user-1",
            "pipeline": "animated-explainer",
            "prompt": "A short educational animation",
            "aspect_ratio": "16:9",
        },
    )
    assert response.status_code == 401


def test_submit_is_blocked_until_queue_and_runner_exist():
    os.environ["ELPRO_SERVICE_TOKEN"] = "test-secret-token"
    response = client.post(
        "/v1/jobs",
        headers={"Authorization": "Bearer test-secret-token"},
        json={
            "request_id": "request-123",
            "user_ref": "user-1",
            "pipeline": "animated-explainer",
            "prompt": "A short educational animation",
            "aspect_ratio": "16:9",
        },
    )
    assert response.status_code == 503
    assert "durable queue" in response.json()["detail"]


def test_invalid_aspect_ratio_is_rejected():
    os.environ["ELPRO_SERVICE_TOKEN"] = "test-secret-token"
    response = client.post(
        "/v1/jobs",
        headers={"Authorization": "Bearer test-secret-token"},
        json={
            "request_id": "request-123",
            "user_ref": "user-1",
            "pipeline": "animated-explainer",
            "prompt": "A short educational animation",
            "aspect_ratio": "21:9",
        },
    )
    assert response.status_code == 422
