import os
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import PlainTextResponse
from app.claude import ask_claude
from app.whatsapp import send_message

router = APIRouter()

# In-memory conversation store — key: phone number, value: message history list
# Cleared on server restart (fine for demo purposes)
conversations: dict = {}

# Maximum number of messages to keep per user (sliding window)
MAX_HISTORY = 20

# Deduplication: track message IDs we have already processed
# Meta can deliver the same webhook twice on network issues
processed_ids: set = set()

# Human handoff: phone numbers that have been escalated to a human agent
# Once in this set, Claude is bypassed for that user
handoff_users: set = set()

# The phrase Aria uses when escalating — we detect this to trigger handoff
ESCALATION_PHRASE = "connect you with one of our team members"


# ── GET /webhook ── Meta verification (called once during setup) ──────────────
@router.get("/webhook")
async def verify_webhook(request: Request):
    mode      = request.query_params.get("hub.mode")
    token     = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    verify_token = os.getenv("VERIFY_TOKEN")

    if mode == "subscribe" and token == verify_token:
        print("Webhook verified successfully!")
        return PlainTextResponse(content=challenge, status_code=200)
    else:
        print("Webhook verification failed: token mismatch")
        raise HTTPException(status_code=403, detail="Forbidden")


# ── POST /webhook ── Called by Meta on every incoming message ─────────────────
@router.post("/webhook")
async def receive_message(request: Request):
    """
    Receives Meta webhook events.
    Always returns 200 OK — returning anything else causes Meta to keep retrying.
    """
    body = await request.json()

    if body.get("object") != "whatsapp_business_account":
        return {"status": "ignored"}

    try:
        entry   = body["entry"][0]
        changes = entry["changes"][0]
        value   = changes["value"]

        # Status updates (delivered, read) have no "messages" key — ignore them
        if "messages" not in value:
            return {"status": "ok"}

        message = value["messages"][0]

        # Only handle text messages for now
        if message.get("type") != "text":
            return {"status": "ok"}

        message_id   = message["id"]
        sender_phone = message["from"]
        message_text = message["text"]["body"]

        # ── Deduplication ─────────────────────────────────────────────────────
        # Skip messages we have already processed
        if message_id in processed_ids:
            print(f"Duplicate message {message_id} — skipping")
            return {"status": "ok"}
        processed_ids.add(message_id)

        print(f"Message from {sender_phone}: {message_text}")

        # ── Human handoff ─────────────────────────────────────────────────────
        # If this user has been escalated, bypass Claude entirely
        if sender_phone in handoff_users:
            print(f"{sender_phone} is in handoff — bypassing Claude")
            await send_message(
                to=sender_phone,
                text="Our team has been notified and will be in touch with you shortly. "
                     "Thank you for your patience! 🙏"
            )
            return {"status": "ok"}

        # ── Normal flow: Claude handles the message ───────────────────────────
        history = conversations.get(sender_phone, [])
        history.append({"role": "user", "content": message_text})

        reply = await ask_claude(history)
        print(f"Claude reply: {reply}")

        history.append({"role": "assistant", "content": reply})

        # Sliding window: keep only the last MAX_HISTORY messages
        if len(history) > MAX_HISTORY:
            history = history[-MAX_HISTORY:]

        # Guard: Anthropic API requires history to start with a "user" message
        while history and history[0]["role"] != "user":
            history = history[1:]

        conversations[sender_phone] = history

        # ── Escalation detection ──────────────────────────────────────────────
        # If Aria decided to escalate, flag this user for human handoff
        if ESCALATION_PHRASE in reply:
            handoff_users.add(sender_phone)
            print(f"{sender_phone} escalated to human agent")

        await send_message(to=sender_phone, text=reply)

        return {"status": "ok"}

    except (KeyError, IndexError) as e:
        print(f"Failed to parse message: {e}")
        return {"status": "ok"}
