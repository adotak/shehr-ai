# 🕌 Shehr AI (شہر) — Pakistan Capitals & Heritage AI Guide

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Google GenAI SDK](https://img.shields.io/badge/Google%20GenAI-2.9.0%2B-green.svg?logo=google)](https://ai.google.dev/)
[![Gemini](https://img.shields.io/badge/Model-Gemini%203.6%20Flash-orange.svg)](https://ai.google.dev/gemini-api/docs/models/gemini)
[![Rich](https://img.shields.io/badge/CLI-Rich%20Terminal%20UI-purple.svg)](https://rich.readthedocs.io/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

An intelligent, interactive AI travel and heritage companion powered by **Google Gemini** and the modern **Google GenAI SDK**.

This assistant specializes in exploring the rich history, geography, landmarks, and cultural heritage of Pakistan's **federal, provincial, and historical ancient capitals** (such as Karachi, Rawalpindi, Islamabad, Lahore, Peshawar, Quetta, Gilgit, Taxila, Thatta, and Mansura).

---

## 🌟 Key Features

- 🧠 **Native Gemini Multi-Turn Sessions**: Leverages `client.chats.create()` for genuine conversational memory without manual, bloated payload reconstruction.
- 🎯 **First-Class System Instructions**: Configured via `GenerateContentConfig` to provide culturally accurate, well-researched, and structured responses.
- 🎨 **Rich Terminal Interface**: Formatted markdown rendering, syntax highlighting, status spinners, clean panels, and structured history tables.
- ⚡ **Multiple Flexible Operating Modes**:
  1. **Continuous Interactive Chat** (default) with special in-session commands.
  2. **Fixed Question Count Mode** (for guided interviews and Q&A challenges).
  3. **Single CLI Query Mode** for instant one-shot terminal answers.
- 🛡️ **Robust Error & Platform Handling**: Gracefully handles missing API keys, rate limits, network timeouts, and Windows UTF-8 console encoding automatically.
- ⚙️ **Configurable & Extensible**: Easily configure temperature, max tokens, and model choices via `.env` or CLI arguments.

---

## 📁 Project Structure

```text
├── app.py                # FastAPI Web Server with REST API endpoints
├── static/               # Frontend Assets
│   ├── index.html        # Glassmorphic Single Page App layout
│   ├── style.css         # Pakistani Emerald & Gold design system
│   └── app.js            # Chat logic, marked.js parser, TTS audio narration
├── config.py             # Typed settings, .env auto-loader, and system prompt configuration
├── guide.py              # PakistanGuideBot service class managing Gemini chat sessions
├── main.py               # Main CLI application with Rich terminal interface
├── trip.py               # Standard PEP 8 lowercase entrypoint (alias to main.py)
├── Trip.py               # Legacy entrypoint (backward-compatibility alias)
├── requirements.txt      # Dependency specifications
├── .env.example          # Environment variable template
├── .gitignore            # Git exclusion rules
├── LICENSE               # MIT License
└── README.md             # Project documentation and user guide
```

---

## 🚀 Quick Start

### 1. Clone & Navigate to Project
```bash
git clone https://github.com/adotak/shehr-ai.git
cd shehr-ai
```

### 2. Install Dependencies
Ensure you have Python 3.10+ installed, then install the required packages:
```bash
pip install -r requirements.txt
```

### 3. Configure Your Gemini API Key
Create a `.env` file in the root directory (or copy from `.env.example`):
```bash
# Windows PowerShell
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and add your Google Gemini API key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-3.6-flash
TEMPERATURE=0.2
MAX_OUTPUT_TOKENS=1500
```
> 🔑 Get a Gemini API key for free at [Google AI Studio](https://aistudio.google.com/).

---

## 💻 Usage

### 🌐 1. Modern Web Application (FastAPI + Glassmorphism UI)
Start the web server and open the interactive Web UI in your browser:
```bash
python app.py
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser to experience:
- 🏛️ **Interactive City Explorer Cards** (Islamabad, Karachi, Rawalpindi, Lahore, Peshawar, Quetta, Taxila, Thatta).
- 🔊 **Text-to-Speech (TTS) Narration** with one-click voice playback.
- 📋 **One-Click Markdown & Code Copying**.
- 💬 **Real-Time Gemini 3.6 Flash Multi-Turn Conversations**.

---

### 🖥️ 2. Terminal Interactive Chat Mode
Start an ongoing conversation with contextual memory in your terminal:
```bash
python trip.py
```
*(You can also use `python main.py` or `python Trip.py`)*

#### In-Session Commands:
| Command | Action |
| :--- | :--- |
| `/help` | Show command assistance menu |
| `/history` | Display a formatted summary table of all conversation turns |
| `/reset` | Clear conversation memory and begin a fresh session |
| `exit` / `quit` / `q` | Exit the application |

---

### 🔢 3. Fixed Question Count Mode
Ask a specific number of questions in sequence:
```bash
python trip.py --count 3
```

---

### ⚡ 4. Single Query Mode (One-Shot)
Ask a direct question directly from the command line:
```bash
python trip.py "What was the capital of Pakistan before Islamabad?"
```

---

### 4. Custom Model Flag
Switch models on the fly:
```bash
python trip.py --model gemini-3.6-flash "Tell me about the ancient ruins of Taxila"
```

---

## 🏗️ Architecture & Optimization Comparison

| Aspect | Original Implementation | Optimized Implementation |
| :--- | :--- | :--- |
| **SDK Standard** | Legacy unstructured `generate_content` payload | Modern `genai.Client` & `client.chats.create()` |
| **System Instruction** | Manually injected as user turn on every iteration (token waste) | Native `GenerateContentConfig(system_instruction=...)` |
| **Conversation History** | Manual list manipulation (`history.append(...)`) | Managed natively by SDK chat session |
| **User Interface** | Plain `input()` / `print()` with raw list dump | `Rich` markdown panels, spinners, and tables |
| **Modes** | Hardcoded fixed loop only | Continuous Chat, Fixed Count, and Direct CLI Query |
| **Error Handling** | Unhandled exceptions and crashes | Informative API / network alerts, graceful exit |
| **Windows Console** | `UnicodeEncodeError` on emojis / utf-8 | Automatic UTF-8 stream reconfiguration |
| **Configuration** | Hardcoded model name | Centralized dataclass in `config.py` + `.env` |

---

## 🔧 Configuration Reference (`.env`)

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `GEMINI_API_KEY` | `string` | *(Required)* | Your Google Gemini API authentication key |
| `GEMINI_MODEL` | `string` | `gemini-3.6-flash` | Gemini model name |
| `TEMPERATURE` | `float` | `0.2` | Creativity temperature (0.0 = deterministic, 1.0 = creative) |
| `MAX_OUTPUT_TOKENS` | `int` | `1500` | Maximum token length per model response |

---

## 📜 License

This project is open-source under the [MIT License](LICENSE).
