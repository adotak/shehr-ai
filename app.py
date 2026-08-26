"""FastAPI Web Server for Shehr AI (Pakistan Capitals & Heritage Guide)."""

from pathlib import Path
from typing import Any, Dict, List
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from config import settings
from guide import PakistanGuideBot

app = FastAPI(
    title="Shehr AI - Pakistan Capitals & Heritage Guide",
    description="Intelligent Conversational Guide powered by Google Gemini",
    version="2.0.0",
)

# Enable CORS for local testing/embedding
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global bot instance
try:
    bot = PakistanGuideBot()
except Exception as e:
    bot = None  # Will report error on health check or first request


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User question or prompt")


class ChatResponse(BaseModel):
    answer: str
    turn: int
    history_count: int


# Curated dataset of Pakistan's historic & present capitals
CITIES_DATA: List[Dict[str, Any]] = [
    {
        "id": "islamabad",
        "name": "Islamabad",
        "urdu": "اسلام آباد",
        "role": "Federal Capital (1967–Present)",
        "badge": "Current Capital",
        "icon": "🏛️",
        "description": "Master-planned modern metropolis at the foothills of Margalla Hills, known for the Faisal Mosque and lush greenery.",
        "prompt": "Tell me about the master plan, architecture, and landmarks of Islamabad.",
    },
    {
        "id": "karachi",
        "name": "Karachi",
        "urdu": "کراچی",
        "role": "First Federal Capital (1947–1959)",
        "badge": "First Capital",
        "icon": "🌊",
        "description": "The City of Lights, Pakistan's founding capital, coastal economic powerhouse, and resting place of Quaid-e-Azam.",
        "prompt": "Why was Karachi chosen as the first capital of Pakistan in 1947 and when did it change?",
    },
    {
        "id": "rawalpindi",
        "name": "Rawalpindi",
        "urdu": "راولپنڈی",
        "role": "Interim Federal Capital (1959–1969)",
        "badge": "Interim Capital",
        "icon": "🏰",
        "description": "Historic garrison city that served as the transitional interim capital while Islamabad was being built.",
        "prompt": "Explain Rawalpindi's role as the interim capital of Pakistan in the 1960s.",
    },
    {
        "id": "lahore",
        "name": "Lahore",
        "urdu": "لاہور",
        "role": "Punjab Capital & Mughal Seat",
        "badge": "Cultural Heart",
        "icon": "🕌",
        "description": "The cultural capital of Pakistan, famed for Badshahi Mosque, Lahore Fort, Mughal gardens, and culinary traditions.",
        "prompt": "What makes Lahore the cultural capital of Pakistan? Highlight its Mughal heritage.",
    },
    {
        "id": "peshawar",
        "name": "Peshawar",
        "urdu": "پشاور",
        "role": "Khyber Pakhtunkhwa Capital",
        "badge": "City of Flowers",
        "icon": "🌸",
        "description": "One of South Asia's oldest living cities, gateway to the Khyber Pass with Qissa Khwani Bazaar and rich Gandharan roots.",
        "prompt": "Tell me about the ancient history of Peshawar and the famous Qissa Khwani Bazaar.",
    },
    {
        "id": "quetta",
        "name": "Quetta",
        "urdu": "کوئٹہ",
        "role": "Balochistan Capital",
        "badge": "Fruit Garden",
        "icon": "🏔️",
        "description": "High-altitude valley surrounded by dramatic mountains, celebrated for orchards, Hanna Lake, and Bolan Pass history.",
        "prompt": "Describe the history, geography, and attractions of Quetta.",
    },
    {
        "id": "taxila",
        "name": "Taxila",
        "urdu": "ٹیکسلا",
        "role": "Ancient Gandhara Capital",
        "badge": "UNESCO Heritage",
        "icon": "🏺",
        "description": "World-renowned ancient center of Buddhist learning, Gandharan art, and archaeological ruins dating back over 2,500 years.",
        "prompt": "What was the significance of Taxila in ancient Gandharan civilization and world history?",
    },
    {
        "id": "thatta",
        "name": "Thatta",
        "urdu": "ٹھٹہ",
        "role": "Historic Sindh Capital",
        "badge": "Medieval Capital",
        "icon": "👑",
        "description": "Medieval capital of Sindh dynasties, home to the UNESCO Makli Necropolis and Shah Jahan Mosque's intricate blue tilework.",
        "prompt": "Tell me about the history of Thatta as Sindh's medieval capital and the Makli Necropolis.",
    },
]

STATIC_DIR = Path(__file__).resolve().parent / "static"


@app.get("/")
async def root() -> FileResponse:
    """Serve the single-page application."""
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend static files not found.")
    return FileResponse(index_file)


@app.get("/api/health")
async def health_check() -> Dict[str, Any]:
    """Health and status check."""
    return {
        "status": "online",
        "model": settings.model_name,
        "api_key_configured": bool(settings.api_key),
        "app": "Shehr AI",
    }


@app.get("/api/cities")
async def get_cities() -> List[Dict[str, Any]]:
    """Retrieve curated list of featured capitals and ancient cities."""
    return CITIES_DATA


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest) -> ChatResponse:
    """Process a chat question with the Gemini bot."""
    global bot
    if bot is None:
        try:
            bot = PakistanGuideBot()
        except Exception as err:
            raise HTTPException(
                status_code=500,
                detail=f"Bot initialization error: {err}. Please check your GEMINI_API_KEY.",
            )

    answer = bot.ask(payload.message)
    turns = len(bot.history) // 2

    return ChatResponse(
        answer=answer,
        turn=turns,
        history_count=len(bot.history),
    )


@app.post("/api/reset")
async def reset_endpoint() -> Dict[str, str]:
    """Reset conversational session."""
    global bot
    if bot:
        bot.reset_conversation()
    return {"status": "success", "message": "Conversation history reset."}


@app.get("/api/history")
async def history_endpoint() -> List[Dict[str, str]]:
    """Retrieve current conversation turns."""
    global bot
    if bot:
        return bot.history
    return []


# Mount static assets directory
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def start() -> None:
    """Start the Uvicorn ASGI server."""
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


if __name__ == "__main__":
    start()
