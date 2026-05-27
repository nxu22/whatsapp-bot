import anthropic

SYSTEM_PROMPT = """You are a helpful customer service assistant for a business on WhatsApp.
Be friendly, concise, and professional.
Keep your responses short and suitable for a messaging app — avoid long paragraphs.
If you don't know something, say so honestly."""


async def ask_claude(user_message: str) -> str:
    """
    把用户消息发给 Claude，返回 AI 的回复文字。
    """
    try:
        # 在函数内部创建客户端，确保每次都能读到最新的环境变量
        client = anthropic.Anthropic()

        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )

        return response.content[0].text

    except Exception as e:
        print(f"Claude API error: {e}")
        return "Sorry, I'm having trouble right now. Please try again in a moment."
