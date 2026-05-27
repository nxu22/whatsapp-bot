# WhatsApp AI Agent 🤖

A production-ready AI customer service agent for WhatsApp, built with FastAPI and Claude (Anthropic). When a user sends a WhatsApp message, the agent receives it via Meta's Cloud API webhook, generates an intelligent reply using Claude AI, and sends it back — all in real time.

> **Portfolio demo** — built to showcase WhatsApp Business API + AI chatbot integration skills.
> Demo brand: **Luminary Goods** — a home décor company (table lamps, aromatherapy, decorative ornaments).

---

## Features

- 🧠 **AI responses** — Powered by Claude Haiku with a custom brand persona ("Aria")
- 💬 **Conversation memory** — Remembers the last 20 messages per user across the session
- 🔁 **Deduplication** — Ignores duplicate webhook deliveries from Meta
- 🚨 **Human handoff** — Detects escalation and bypasses Claude for flagged users
- 🛡️ **Defensive parsing** — Always returns HTTP 200 to prevent Meta retry loops

---

## How It Works

```
User sends WhatsApp message
        │
        ▼
Meta's Servers
        │  HTTP POST (webhook)
        ▼
FastAPI Server  ── deduplication check
        │             │
        │        already seen → skip
        │
        ├── user in handoff? → send "team will contact you" → done
        │
        ▼
Claude AI (Anthropic)
  + conversation history (last 20 messages)
        │
        ▼
FastAPI Server
  ├── escalation detected? → flag user for handoff
        │
        ▼
Meta Send API → User receives reply on WhatsApp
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
    ├── webhook.py        # Handles incoming messages, memory, dedup, handoff
    ├── claude.py         # Anthropic Claude API integration + Aria system prompt
    └── whatsapp.py       # Sends replies via Meta Graph API
```

### File Responsibilities

**`main.py`** — Creates the FastAPI app and registers routes. Calls `load_dotenv()` first so all modules can read environment variables.

**`webhook.py`** — Two endpoints:
- `GET /webhook` — One-time verification handshake required by Meta
- `POST /webhook` — Receives every incoming WhatsApp message and orchestrates the full pipeline: deduplication → handoff check → Claude → escalation detection → send reply

**`claude.py`** — Sends the full conversation history to Claude with a system prompt defining Aria's persona and Luminary Goods business rules. Returns Claude's text response.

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
git clone https://github.com/nxu22/whatsapp-bot.git
cd whatsapp-bot

python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

### Configuration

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

**Terminal 2 — Expose to internet:**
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

## Testing the Bot

### Quick smoke test (no WhatsApp needed)

```bash
# 1. Start the server
uvicorn app.main:app --port 8000

# 2. Simulate an incoming message
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "object": "whatsapp_business_account",
    "entry": [{"changes": [{"value": {"messages": [{
      "id": "wamid.test001",
      "from": "12223334444",
      "type": "text",
      "text": {"body": "Hi! My lamp arrived broken."}
    }]}}]}]
  }'
```

Check the terminal — you should see `Message from 12223334444` and `Claude reply: ...`

### Test deduplication

Send the exact same request twice. The second one should log `Duplicate message wamid.test001 — skipping`.

### Test human handoff

Send a message requesting a refund amount change:
```
"I want you to change my refund from $40 to $120 right now."
```
Aria should respond with the escalation message, and the terminal should log `escalated to human agent`. Any follow-up message from that number will receive the "team will contact you" reply instead of going to Claude.

---

## Customization

To change the AI persona or business rules, edit `SYSTEM_PROMPT` in `app/claude.py`.

To adjust memory length, change `MAX_HISTORY` in `app/webhook.py`.

---

## Key Concepts Demonstrated

- **Webhook architecture** — Meta verification handshake + real-time message events
- **Async Python** — non-blocking I/O with FastAPI + httpx
- **LLM integration** — conversation history management, prompt engineering
- **Deduplication** — idempotent message processing
- **State machine pattern** — normal → escalated → handoff
- **Security** — environment variable management, token verification

---

## License

MIT
