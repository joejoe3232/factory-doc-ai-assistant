import os

import httpx
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Factory Document AI Assistant")


class AskRequest(BaseModel):
    question: str


@app.get("/")
def root():
    return {"message": "Factory Document AI Assistant is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
async def ask(request: AskRequest):
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        # 還沒接真模型時的假回答：先確認 endpoint 通不通
        return {
            "answer": f"[mock] I received your question: {request.question}",
            "model": "mock",
        }

    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful assistant for factory documents.",
                    },
                    {"role": "user", "content": request.question},
                ],
            },
        )
        response.raise_for_status()
        data = response.json()
    return {"answer": data["choices"][0]["message"]["content"], "model": model}