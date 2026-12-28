import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from google.genai.errors import APIError

import app as web
import guide


class FakeClient:
    """Stands in for Gemini: records the conversation it was given."""

    def __init__(self):
        self.histories = []
        self.error = None
        self.down = ()  # models that fail
        self.models = []
        self.chats = self

    def create(self, model, config, history):
        self.models.append(model)
        self.histories.append([(c.role, c.parts[0].text) for c in history])
        return self

    def send_message(self, text):
        if self.models[-1] in self.down:
            raise APIError(503, {"error": {"message": "overloaded", "code": 503}})
        if self.error:
            raise self.error
        return SimpleNamespace(text=f"About {text}")


@pytest.fixture
def gemini(monkeypatch):
    fake = FakeClient()
    monkeypatch.setattr(web, "get_client", lambda: fake)
    monkeypatch.setattr(web, "settings", SimpleNamespace(api_key="test", model_name="m"))
    return fake


client = TestClient(web.app)


def test_pages_and_city_cards_load():
    assert client.get("/").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert len(client.get("/api/cities").json()) == 8


def test_each_visitor_only_gets_their_own_conversation(gemini):
    history = [{"role": "user", "text": "Tell me about Lahore"}, {"role": "model", "text": "It is old."}]
    r = client.post("/api/chat", json={"message": "How old?", "history": history})
    assert r.json() == {"answer": "About How old?"}
    client.post("/api/chat", json={"message": "Hello"})
    assert gemini.histories == [[("user", "Tell me about Lahore"), ("model", "It is old.")], []]
    assert client.get("/api/history").status_code == 404


def test_problems_are_reported_as_errors(gemini, monkeypatch):
    assert client.post("/api/chat", json={"message": "   "}).status_code == 422
    gemini.error = APIError(429, {"error": {"message": "quota", "code": 429}})
    assert client.post("/api/chat", json={"message": "Hi"}).status_code == 429
    gemini.error = OSError("secret internal detail")
    r = client.post("/api/chat", json={"message": "Hi"})
    assert r.status_code == 502 and "secret" not in r.text
    monkeypatch.setattr(web, "settings", SimpleNamespace(api_key="", model_name="m"))
    assert client.post("/api/chat", json={"message": "Hi"}).status_code == 503


def test_terminal_bot_remembers_and_resets(gemini):
    bot = guide.PakistanGuideBot(client=gemini)
    bot.ask("Quetta")
    assert len(bot.history) == 2
    bot.reset_conversation()
    assert bot.history == [] and gemini.histories[-1] == []


def test_backup_model_answers_when_the_first_is_overloaded(gemini):
    first, backup = guide.settings.model_name, guide.settings.backup_model
    gemini.down = (first,)
    bot = guide.PakistanGuideBot(client=gemini)
    assert bot.ask("Quetta") == "About Quetta"
    gemini.down = ()
    assert bot.ask("Lahore") == "About Lahore"
    assert gemini.models == [first, backup, first]
    assert gemini.histories[-1] == [("user", "Quetta"), ("model", "About Quetta")]


def test_starts_with_blank_settings_and_static_files_outside_the_bundle(tmp_path):
    here = Path(__file__).parent
    for source in ("app.py", "cities.py", "config.py", "guide.py"):
        shutil.copy(here / source, tmp_path)
    check = (
        "from fastapi.testclient import TestClient; import app; c = TestClient(app.app); "
        "assert c.get('/api/health').status_code == 200; "
        "assert c.get('/', follow_redirects=False).headers['location'] == '/static/index.html'"
    )
    blank = {name: "" for name in ("GEMINI_MODEL", "GEMINI_BACKUP_MODEL", "MAX_OUTPUT_TOKENS")}
    subprocess.run([sys.executable, "-c", check], cwd=tmp_path, env={**os.environ, **blank}, check=True)
