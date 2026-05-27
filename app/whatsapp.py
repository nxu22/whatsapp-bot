import os
import httpx

# Meta Graph API 的基础 URL
GRAPH_API_URL = "https://graph.facebook.com/v18.0"


async def send_message(to: str, text: str) -> bool:
    """
    通过 Meta WhatsApp Cloud API 发送文字消息。

    参数:
        to:   收件人的手机号（国际格式，不含 +，例如 "8613800138000"）
        text: 要发送的消息内容

    返回:
        True = 发送成功，False = 发送失败
    """
    phone_number_id = os.getenv("PHONE_NUMBER_ID")
    token           = os.getenv("WHATSAPP_TOKEN")

    url = f"{GRAPH_API_URL}/{phone_number_id}/messages"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }

    # 使用 httpx 发送异步 HTTP 请求
    # async with 会在请求完成后自动关闭连接，释放资源
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, headers=headers, json=payload)

            if response.status_code == 200:
                print(f"Message sent to {to}")
                return True
            else:
                print(f"Failed to send message. Status: {response.status_code}")
                print(f"Response: {response.text}")
                return False

        except Exception as e:
            print(f"Error sending message: {e}")
            return False
