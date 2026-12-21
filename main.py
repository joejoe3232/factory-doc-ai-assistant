import os
import asyncio
import json
import httpx
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse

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


async def mock_stream(question: str):
    # 沒接真模型時：把假回答一個字一個字送出
    answer = f"[mock] I received your question: {question}"
    for word in answer.split(" "):
        yield word + " "
        await asyncio.sleep(0.1)


async def llm_stream(question: str, api_key: str):
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    async with httpx.AsyncClient(timeout=60) as client:
        async with client.stream(
            "POST",
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "stream": True,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful assistant for factory documents.",
                    },
                    {"role": "user", "content": question},
                ],
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data: "):
                    continue
                payload = line[len("data: "):]
                if payload == "[DONE]":
                    break
                chunk = json.loads(payload)
                delta = chunk["choices"][0].get("delta", {})
                text = delta.get("content")
                if text:
                    yield text


@app.post("/ask/stream")
async def ask_stream(request: AskRequest):
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        return StreamingResponse(
            mock_stream(request.question), media_type="text/plain"
        )
    return StreamingResponse(
        llm_stream(request.question, api_key), media_type="text/plain"
    )