from dotenv import load_dotenv

# 必须在所有其他 import 之前调用！
# 这样后面导入的模块（包括 claude.py）才能读到 .env 里的变量
load_dotenv()

from fastapi import FastAPI
from app.webhook import router as webhook_router

app = FastAPI(title="WhatsApp AI Agent")

app.include_router(webhook_router)

@app.get("/")
async def root():
    return {"status": "WhatsApp AI Agent is running!"}
