import os
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import PlainTextResponse
from app.claude import ask_claude
from app.whatsapp import send_message

router = APIRouter()


# ── GET /webhook ── Meta 验证你的服务器（只在第一次配置时调用）──────────────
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


# ── POST /webhook ── 每次用户发消息时 Meta 都会调用这里 ──────────────────────
@router.post("/webhook")
async def receive_message(request: Request):
    """
    接收 Meta 推送过来的消息。
    重要：无论发生什么，都要返回 200 OK。
    如果你返回非 200，Meta 会不断重试，导致消息被重复处理。
    """
    body = await request.json()

    # 第一层过滤：确认这是 WhatsApp 消息，不是其他类型的通知
    if body.get("object") != "whatsapp_business_account":
        return {"status": "ignored"}

    # 一层一层往里挖，拿到消息数组
    # 用 .get() + 默认值 [] 是为了防止某层不存在时报错（防御性编程）
    try:
        entry   = body["entry"][0]
        changes = entry["changes"][0]
        value   = changes["value"]

        # 有时 Meta 发来的是"状态更新"（已送达、已读），不是用户消息
        # 这种情况下 "messages" 字段不存在，直接忽略
        if "messages" not in value:
            return {"status": "ok"}

        message = value["messages"][0]

        # 只处理文字消息，忽略图片/语音/贴纸等
        if message.get("type") != "text":
            return {"status": "ok"}

        # 提取关键信息
        sender_phone = message["from"]               # 用户的手机号
        message_text = message["text"]["body"]       # 用户发的文字

        print(f"Message from {sender_phone}: {message_text}")

        # 把消息发给 Claude，拿到 AI 回复
        reply = await ask_claude(message_text)
        print(f"Claude reply: {reply}")

        # 把 Claude 的回复发回给用户的 WhatsApp
        await send_message(to=sender_phone, text=reply)

        return {"status": "ok"}

    except (KeyError, IndexError) as e:
        # 解析失败时打印错误，但仍然返回 200，避免 Meta 重试
        print(f"Failed to parse message: {e}")
        return {"status": "ok"}
