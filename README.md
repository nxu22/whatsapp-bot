# Luminary Goods — WhatsApp Customer Service Agent 🪔

Aria is the official WhatsApp customer service agent for **Luminary Goods**, a home décor brand shipping table lamps, aromatherapy products, decorative ornaments, and cushions to customers across North America and Europe.

Customers can reach Aria directly on WhatsApp for order support, shipping updates, and return requests — and receive instant, intelligent replies at any hour.

---

## What Aria Can Help With

| Topic | Details |
|-------|---------|
| 📦 **Shipping** | North America: 7–12 business days · Europe: 8–14 business days · tracking number provided |
| 🔄 **Returns & Exchanges** | 30-day return window · unused & original packaging required |
| 💸 **Refunds** | Processed within 3–5 business days after return is received |
| 💳 **Payments** | Credit card and PayPal accepted |
| 🙋 **Human support** | Complex cases are escalated to a live agent automatically |

---

## How It Works

```
Customer sends a WhatsApp message
             │
             ▼
     Meta WhatsApp Cloud API
             │
             ▼
      FastAPI Webhook Server
      ├── duplicate check
      ├── human handoff check
             │
             ▼
     Claude AI (Anthropic)
     with full conversation history
             │
             ▼
      FastAPI Webhook Server
      └── escalation detection
             │
             ▼
  Customer receives reply on WhatsApp
```

---

## Agent Behaviour

**Aria** is designed to handle real customer service scenarios:

- Responds in a friendly, professional, and concise tone suited for messaging
- Remembers the context of the ongoing conversation (up to 20 messages)
- Automatically escalates to a human agent when:
  - A customer requests a refund amount change
  - A complaint cannot be resolved within policy
  - The customer's tone becomes confrontational
- Once escalated, Aria steps aside and the live agent takes over
- Never fabricates order details, tracking numbers, or refund amounts

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python) |
| AI Model | Claude Haiku — Anthropic |
| Messaging | Meta WhatsApp Cloud API |
| HTTP Client | httpx (async) |
| Server | Uvicorn |

---

## Reliability Features

- **Deduplication** — Meta occasionally delivers the same webhook twice; duplicate messages are detected and ignored
- **Always returns HTTP 200** — prevents Meta from retrying and flooding the agent with repeated events
- **Sliding window memory** — conversation history is capped at 20 messages per user to keep responses fast and costs predictable
- **Graceful error handling** — if the AI layer fails, customers receive a friendly fallback message instead of a blank response

---

## Project Structure

```
├── app/
│   ├── main.py        — server entry point
│   ├── webhook.py     — message routing, memory, dedup, handoff logic
│   ├── claude.py      — AI layer: system prompt + Anthropic API call
│   └── whatsapp.py    — outbound message delivery via Meta Graph API
├── .env.example       — environment variable template
└── requirements.txt   — Python dependencies
```

---

## Setup

```bash
git clone https://github.com/nxu22/luminary-goods-whatsapp-agent.git
cd luminary-goods-whatsapp-agent

python -m venv .venv
source .venv/bin/activate   # Mac/Linux
.venv\Scripts\activate      # Windows

pip install -r requirements.txt
cp .env.example .env        # fill in your credentials
```

**Required environment variables:**

```env
PHONE_NUMBER_ID=your_whatsapp_phone_number_id
WABA_ID=your_whatsapp_business_account_id
WHATSAPP_TOKEN=your_access_token
VERIFY_TOKEN=your_webhook_verify_token
ANTHROPIC_API_KEY=your_anthropic_api_key
```

**Run locally with ngrok:**

```bash
# Terminal 1
uvicorn app.main:app --port 8000

# Terminal 2
ngrok http 8000
# Copy the https URL → paste as Webhook Callback URL in Meta Developer Dashboard
```

---

## Adapting for Your Business

Aria's knowledge and personality are defined entirely in `app/claude.py` (`SYSTEM_PROMPT`). To deploy this agent for a different brand:

1. Replace the brand name, product descriptions, and policies in the system prompt
2. Update `PHONE_NUMBER_ID` and `WHATSAPP_TOKEN` with the new business credentials
3. Adjust `MAX_HISTORY` in `webhook.py` if needed

No other code changes are required.

---

*Built with FastAPI · Claude (Anthropic) · Meta WhatsApp Cloud API*
