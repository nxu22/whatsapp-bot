# WhatsApp AI Agent 🤖

A production-ready AI customer service agent for WhatsApp, built with FastAPI and Claude (Anthropic). When a user sends a WhatsApp message, the agent receives it via Meta's Cloud API webhook, generates an intelligent reply using Claude AI, and sends it back — all in real time.

> **Portfolio demo** — built to showcase WhatsApp Business API + AI chatbot integration skills.

---

## How It Works

```
User sends WhatsApp message
        │
        ▼
Meta's Servers
        │  HTTP POST (webhook)
        ▼
FastAPI Server  (this project)
        │
        ▼
Claude AI (Anthropic)
        │  generates reply
        ▼
FastAPI Server
        │  HTTP POST to Meta Send API
        ▼
User receives AI reply on WhatsApp
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| AI Model | Claude Haiku (Anthropic API) |
| Messaging | Meta WhatsApp Cloud API |
| HTTP Client | httpx (async) |
| Server | Uvicorn |

---

## Project Structure

```
whatsapp-agent/
├── .env.example          # Environment variable template
├── .gitignore            # Keeps secrets out of git
├── requirements.txt      # Python dependencies
└── app/
    ├── main.py           # FastAPI app entry point, loads env vars
    ├── webhook.py        # Handles incoming messages + webhook verification
    ├── claude.py         # Anthropic Claude API integration
    └── whatsapp.py       # Sends replies via Meta Graph API
```

### File Responsibilities

**`main.py`** — Creates the FastAPI app and registers routes. Calls `load_dotenv()` first so all modules can read environment variables.

**`webhook.py`** — Two endpoints:
- `GET /webhook` — One-time verification handshake required by Meta
- `POST /webhook` — Receives every incoming WhatsApp message, parses the nested JSON payload, calls Claude, and sends the reply back

**`claude.py`** — Sends the user's message to Claude with a system prompt defining the AI's persona. Returns Claude's text response.

**`whatsapp.py`** — Makes an authenticated POST request to Meta's Graph API (`/messages`) to deliver the reply to the user's phone number.

---

## Getting Started

### Prerequisites
- Python 3.10+
- Meta WhatsApp Business account + App
- Anthropic API key
- ngrok (for local development)

### Installation

```bash
# Clone the repo
git clone https://github.com/nxu22/whatsapp-bot.git
cd whatsapp-bot

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```env
PHONE_NUMBER_ID=your_phone_number_id
WABA_ID=your_whatsapp_business_account_id
WHATSAPP_TOKEN=your_permanent_access_token
VERIFY_TOKEN=any_secret_string_you_choose
ANTHROPIC_API_KEY=your_anthropic_api_key
```

### Running Locally

**Terminal 1 — Start the server:**
```bash
uvicorn app.main:app --port 8000
```

**Terminal 2 — Expose it to the internet:**
```bash
ngrok http 8000
```

### Meta Webhook Setup

1. Go to [Meta Developer Dashboard](https://developers.facebook.com)
2. Navigate to your App → WhatsApp → Configuration
3. Set **Callback URL** to: `https://your-ngrok-url/webhook`
4. Set **Verify Token** to match your `.env` `VERIFY_TOKEN`
5. Click **Verify and Save**, then subscribe to **messages**

---

## Customization

To change the AI persona, edit the `SYSTEM_PROMPT` in `app/claude.py`:

```python
SYSTEM_PROMPT = """You are a helpful customer service assistant for [Your Business].
Be friendly, concise, and professional..."""
```

---

## Key Concepts Demonstrated

- **Webhook architecture** — handling Meta's verification handshake and real-time message events
- **Async Python** — non-blocking I/O with FastAPI + httpx for handling concurrent messages
- **LLM integration** — prompt engineering and Claude API usage
- **Security** — environment variable management, token verification
- **Defensive parsing** — always returning HTTP 200 to prevent Meta retry loops

---

## License

MIT
