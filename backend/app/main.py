"""Quill FastAPI application entrypoint."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import CORS_ORIGINS
from app.routers import admin, chat, knowledge, playground
from app.services.runtime import get_runtime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("askora.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    rt = get_runtime()
    stats = rt.sync_index(force_recompute=False)
    logger.info(
        "Quill ready: %s FAQs (%s passages) indexed in %.1fms (cache hits=%s, misses=%s)",
        stats.get("total_faqs"),
        stats.get("total_passages"),
        stats.get("rebuild_ms", 0.0),
        stats.get("cache_hits"),
        stats.get("cache_misses"),
    )
    yield


app = FastAPI(
    title="Quill — Semantic Knowledge Assistance API",
    version="1.0.0",
    description="Intelligent FAQ retrieval platform powered by local multilingual embeddings, NLTK preprocessing, and BM25 hybrid scoring.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(knowledge.router)
app.include_router(admin.router)
app.include_router(playground.router)

# Serve production frontend build if present
_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _FRONTEND_DIST.exists() and (_FRONTEND_DIST / "index.html").exists():
    assets_dir = _FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        candidate = (_FRONTEND_DIST / full_path).resolve()
        if full_path and candidate.is_relative_to(_FRONTEND_DIST.resolve()) and candidate.exists() and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(_FRONTEND_DIST / "index.html"))
