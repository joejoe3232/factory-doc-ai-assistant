from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_mock(monkeypatch):
    # 確保走 mock 分支，不會真的去呼叫 LLM API
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    response = client.post("/ask", json={"question": "What is an SOP?"})
    assert response.status_code == 200
    data = response.json()
    assert data["model"] == "mock"
    assert "What is an SOP?" in data["answer"]


def test_ask_blank_question_rejected():
    response = client.post("/ask", json={"question": "   "})
    assert response.status_code == 422