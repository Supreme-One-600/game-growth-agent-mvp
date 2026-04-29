from __future__ import annotations

import httpx
from sqlalchemy.orm import Session
from backend.config import settings
from backend.models import AgentRun
from backend.services.token_meter import TokenMeter


class BaseAgent:
    name = "BaseAgent"
    system_prompt = "你是一个严谨的业务分析 AI Agent。"

    def __init__(self, db: Session | None = None):
        self.db = db

    async def call_llm(self, user_prompt: str, temperature: float = 0.6) -> tuple[str, int]:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        estimated_input_tokens = TokenMeter.estimate_messages(messages)

        if not settings.llm_api_key or settings.llm_api_key.startswith("replace"):
            result = self.mock_response(user_prompt)
            estimated_tokens = estimated_input_tokens + TokenMeter.estimate(result)
            self.save_run(user_prompt, result, estimated_tokens)
            return result, estimated_tokens

        url = settings.llm_base_url.rstrip("/") + "/chat/completions"
        payload = {
            "model": settings.llm_model,
            "messages": messages,
            "temperature": temperature,
        }
        headers = {"Authorization": f"Bearer {settings.llm_api_key}"}

        async with httpx.AsyncClient(timeout=90) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        result = data["choices"][0]["message"]["content"]
        usage = data.get("usage") or {}
        estimated_tokens = int(usage.get("total_tokens") or (estimated_input_tokens + TokenMeter.estimate(result)))
        self.save_run(user_prompt, result, estimated_tokens)
        return result, estimated_tokens

    def save_run(self, user_prompt: str, output: str, estimated_tokens: int):
        if not self.db:
            return
        run = AgentRun(
            agent_name=self.name,
            input_summary=user_prompt[:500],
            output=output,
            estimated_tokens=estimated_tokens,
        )
        self.db.add(run)
        self.db.commit()

    def mock_response(self, user_prompt: str) -> str:
        return f"""【离线模拟】{self.name} 已完成任务。

这是未配置真实 LLM_API_KEY 时的模拟输出，方便你先跑通系统。
收到的任务摘要：
{user_prompt[:500]}

建议你在 .env 中配置 LLM_BASE_URL、LLM_API_KEY、LLM_MODEL 后使用真实模型输出。
"""
