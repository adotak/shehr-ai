"""FastAPI web server for Shehr AI (Pakistan Capitals & Heritage Guide)."""

import logging
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Literal

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from cities import CITIES_DATA
from config import settings
from guide import GuideError, PakistanGuideBot

logger = logging.getLogger("shehr_ai")
STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_HISTORY = 20

app = FastAPI(
    title="Shehr AI - Pakistan Capitals & Heritage Guide",
    description="Conversational guide powered by Google Gemini",
    version="2.1.0",
)


class Message(BaseModel):
    role: Literal["user", "model"]
    text: str = Field(min_length=1, max_length=20_000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2_000, description="User question or prompt")
    # The browser keeps the conversation and sends it back each time. The server stores nothing, so
    # visitors can't see each other's chats, and it works on hosts that run several copies of the app.
    history: List[Message] = Field(default_factory=list, max_length=MAX_HISTORY)


class ChatResponse(BaseModel):
    answer: str


@lru_cache(maxsize=1)
def get_client():
    """One Gemini connection for the whole app. It holds no conversation."""
    return PakistanGuideBot().client


@app.get("/", include_in_schema=False)
def root() -> Response:
    index = STATIC_DIR / "index.html"
    # Vercel can serve static/ from its CDN and leave it out of the server bundle.
    return FileResponse(index) if index.exists() else RedirectResponse("/static/index.html")


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "online",
        "model": settings.model_name,
        "api_key_configured": bool(settings.api_key),
        "app": "Shehr AI",
    }


@app.get("/api/cities")
def get_cities() -> List[Dict[str, Any]]:
    """Featured capitals and ancient cities."""
    return CITIES_DATA


@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    """Answer one question, using only the conversation sent with it."""
    if not payload.message.strip():
        raise HTTPException(422, "Please type a question.")
    if not settings.api_key:
        raise HTTPException(503, "The guide isn't set up yet: the server has no GEMINI_API_KEY.")
    try:
        bot = PakistanGuideBot(client=get_client(), history=[m.model_dump() for m in payload.history])
        return ChatResponse(answer=bot.ask(payload.message))
    except GuideError as err:
        logger.warning("Gemini request failed: %s", err)
        raise HTTPException(429 if err.busy else 502, str(err)) from err


app.mount("/static", StaticFiles(directory=STATIC_DIR, check_dir=False), name="static")


def start() -> None:
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


if __name__ == "__main__":
    start()
