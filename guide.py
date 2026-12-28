"""AI Chatbot Engine powered by Google Gemini."""

from typing import Any, List, Optional
from google import genai
from google.genai import types
from google.genai.errors import APIError

from config import settings


class GuideError(Exception):
    """The guide couldn't answer. The message is safe to show to the user."""

    def __init__(self, message: str, busy: bool = False):
        super().__init__(message)
        self.busy = busy


class PakistanGuideBot:
    """Intelligent guide for Pakistan capitals, history, and travel."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        client: Any = None,
        history: Optional[List[dict]] = None,
    ):
        self.api_key = api_key or settings.api_key
        if client is None and not self.api_key:
            raise ValueError(
                "Gemini API key is missing! Please set GEMINI_API_KEY in your .env file "
                "or export it as an environment variable."
            )

        self.model_name = model_name or settings.model_name
        self.client = client or genai.Client(
            api_key=self.api_key,
            # Gemini is sometimes overloaded for a moment (error 503); try again before giving up.
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(attempts=4, http_status_codes=[500, 502, 503, 504])
            ),
        )
        self.chat_session: Any = None
        self._conversation_log: List[dict] = list(history or [])
        self._init_chat()

    def _init_chat(self) -> None:
        """Initialize or reset the Gemini multi-turn chat session."""
        config = types.GenerateContentConfig(
            system_instruction=settings.system_instruction,
            temperature=settings.temperature,
            max_output_tokens=settings.max_output_tokens,
            # Travel questions don't need long reasoning, which made answers take up to 30 seconds.
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        )
        self.chat_session = self.client.chats.create(
            model=self.model_name,
            config=config,
            history=[
                types.Content(role=turn["role"], parts=[types.Part(text=turn["text"])])
                for turn in self._conversation_log
            ],
        )

    def ask(self, question: str) -> str:
        """Send a message to Gemini and retrieve the response.

        Args:
            question: User's question or prompt.

        Returns:
            The model's answer as a formatted string.

        Raises:
            GuideError: If Gemini could not be reached or refused the request.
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
            if e.code == 429:
                raise GuideError("The guide is busy right now. Please try again in a minute.", busy=True) from e
            raise GuideError(f"Gemini could not answer (error {e.code}). Please try again.") from e
        except Exception as e:
            raise GuideError("Could not reach Gemini. Check the connection and try again.") from e

    def reset_conversation(self) -> None:
        """Clear conversation history and start a fresh session."""
        self._conversation_log.clear()
        self._init_chat()

    @property
    def history(self) -> List[dict]:
        """Return the logged conversation turns."""
        return list(self._conversation_log)
