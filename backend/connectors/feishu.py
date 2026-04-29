import httpx
from backend.config import settings


async def push_feishu(title: str, content: str) -> dict:
    if not settings.feishu_webhook_url:
        return {"ok": False, "message": "未配置 FEISHU_WEBHOOK_URL，已跳过飞书推送。"}

    payload = {
        "msg_type": "text",
        "content": {"text": f"{title}\n\n{content}"}
    }

    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(settings.feishu_webhook_url, json=payload)
        return {"ok": resp.status_code < 400, "status_code": resp.status_code, "text": resp.text}
