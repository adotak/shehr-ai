"""Configuration module for Pakistan Capitals & Heritage Guide."""

from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

# Automatically locate .env file relative to this script directory or current working directory
SCRIPT_DIR = Path(__file__).resolve().parent
ENV_PATH = SCRIPT_DIR / ".env"

if ENV_PATH.exists():
    load_dotenv(dotenv_path=ENV_PATH)
else:
    load_dotenv()


def _setting(name: str, default: str) -> str:
    """Read a setting. One left blank, as in a copied .env.example, counts as not set."""
    return os.getenv(name, "").strip() or default


@dataclass(frozen=True)
class Settings:
    """Application settings and model hyperparameters."""

    api_key: str = _setting("GEMINI_API_KEY", "")
    model_name: str = _setting("GEMINI_MODEL", "gemini-3.5-flash-lite")
    # Used when the first model is overloaded, too slow or over its free limit.
    backup_model: str = _setting("GEMINI_BACKUP_MODEL", "gemini-3.6-flash")
    max_output_tokens: int = int(_setting("MAX_OUTPUT_TOKENS", "1500"))

    # System instruction tailored for Pakistan's historical and present capitals
    system_instruction: str = (
        "You are an expert, engaging, and culturally informed guide specializing in the "
        "capital cities of Pakistan (both past and present), including Karachi, Rawalpindi, "
        "and Islamabad, as well as provincial capitals (Lahore, Peshawar, Quetta, Karachi, "
        "Gilgit, Muzaffarabad) and historical ancient capitals (such as Taxila, Mansura, Thatta).\n\n"
        "Your focus areas:\n"
        "- Historical milestones, founding dates, architectural marvels, and transition of capitals.\n"
        "- Geography, climate, culture, cuisine, and key tourist landmarks.\n"
        "- Practical travel advice, heritage facts, and itineraries.\n\n"
        "Guidelines:\n"
        "1. Provide rich, accurate, and structured responses using markdown headings, bullet points, and bold text.\n"
        "2. Be concise: usually under 200 words, longer only when the user asks for detail or an itinerary.\n"
        "3. Keep the tone warm, welcoming, and knowledgeable.\n"
        "4. If a question is entirely unrelated to Pakistan, its cities, history, culture, or geography, "
        "politely guide the user back to exploring Pakistan's capitals and heritage."
    )


settings = Settings()
