"""AI Chatbot Engine powered by Google Gemini."""

from typing import Any, List, Optional
from google import genai
from google.genai import types
from google.genai.errors import APIError

from config import settings


class PakistanGuideBot:
    """Intelligent guide for Pakistan capitals, history, and travel."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or settings.api_key
        if not self.api_key:
            raise ValueError(
                "Gemini API key is missing! Please set GEMINI_API_KEY in your .env file "
                "or export it as an environment variable."
            )

        self.model_name = model_name or settings.model_name
        self.client = genai.Client(api_key=self.api_key)
        self.chat_session: Any = None
        self._conversation_log: List[dict] = []
        self._init_chat()

    def _init_chat(self) -> None:
        """Initialize or reset the Gemini multi-turn chat session."""
        config = types.GenerateContentConfig(
            system_instruction=settings.system_instruction,
            temperature=settings.temperature,
            max_output_tokens=settings.max_output_tokens,
        )
        self.chat_session = self.client.chats.create(
            model=self.model_name,
            config=config,
        )

    def ask(self, question: str) -> str:
        """Send a message to Gemini and retrieve the response.

        Args:
            question: User's question or prompt.

        Returns:
            The model's answer as a formatted string.
        """
        if not question or not question.strip():
            return "Please provide a valid question."

        try:
            response = self.chat_session.send_message(question.strip())
            answer_text = response.text or "I could not generate an answer at this time."

            self._conversation_log.append({"role": "user", "text": question.strip()})
            self._conversation_log.append({"role": "model", "text": answer_text})
            return answer_text

        except APIError as e:
            return f"❌ Gemini API Error ({e.code}): {e.message}"
        except Exception as e:
            return f"❌ Unexpected error occurred: {str(e)}"

    def reset_conversation(self) -> None:
        """Clear conversation history and start a fresh session."""
        self._conversation_log.clear()
        self._init_chat()

    @property
    def history(self) -> List[dict]:
        """Return the logged conversation turns."""
        return list(self._conversation_log)
