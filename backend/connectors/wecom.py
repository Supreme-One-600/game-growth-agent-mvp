import httpx
from backend.config import settings


async def push_wecom(title: str, content: str) -> dict:
    if not settings.wecom_webhook_url:
        return {"ok": False, "message": "未配置 WECOM_WEBHOOK_URL，已跳过企业微信推送。"}

    payload = {
        "msgtype": "text",
        "text": {"content": f"{title}\n\n{content}"}
    }

    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(settings.wecom_webhook_url, json=payload)
        return {"ok": resp.status_code < 400, "status_code": resp.status_code, "text": resp.text}
