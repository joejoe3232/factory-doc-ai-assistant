import os
import asyncio
import json
import httpx
import logging
import time
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from fastapi import Request
from fastapi.responses import JSONResponse
from pydantic import field_validator

app = FastAPI(title="Factory Document AI Assistant")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

class AskRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("question must not be blank")
        return value.strip()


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

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unhandled error: %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error. Please try again later."},
        )
    elapsed_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s -> %s (%.0f ms)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response