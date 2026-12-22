"""Read-only public Quill demo. Launch with a separate data directory."""

import asyncio
import os
from collections import deque
from pathlib import Path
from time import monotonic

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from app.main import lifespan
from app.routers.chat import demo_query, get_public_settings
from app.routers.knowledge import explorer_overview
from app.schemas import ChatQueryRequest

app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
dist = Path(os.environ["QUILL_DEMO_DIST"])
recent_requests: deque[float] = deque()
answer_slots = asyncio.Semaphore(1)

app.get("/api/settings/public")(get_public_settings)


@app.get("/api/explorer/overview")
def browse(category: str | None = None, search: str | None = None):
    return explorer_overview(category, search, semantic=False)


@app.post("/api/demo/query")
async def ask(request: Request):
    body = bytearray()
    try:
        async with asyncio.timeout(5):
            async for chunk in request.stream():
                if len(body) + len(chunk) > 32_768:
                    raise HTTPException(413, "Question payload is too large.")
                body.extend(chunk)
    except TimeoutError as exc:
        raise HTTPException(408, "Question took too long to upload.") from exc
    try:
        question = ChatQueryRequest.model_validate_json(body)
    except ValidationError as exc:
        raise HTTPException(422, "Enter a question of up to 2,000 characters.") from exc

    now = monotonic()
    while recent_requests and now - recent_requests[0] >= 60:
        recent_requests.popleft()
    if answer_slots.locked() or len(recent_requests) >= 20:
        raise HTTPException(429, "The demo is busy. Please try again shortly.", headers={"Retry-After": "5"})
    recent_requests.append(now)
    question.threshold = None
    question.conversation_id = None
    async with answer_slots:
        return await run_in_threadpool(demo_query, question)


@app.get("/")
@app.get("/explorer")
def index():
    return FileResponse(dist / "index.html")


@app.get("/campus.png")
def campus():
    return FileResponse(dist / "campus.png")


@app.get("/quill.svg")
def logo():
    return FileResponse(dist / "quill.svg")


app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
