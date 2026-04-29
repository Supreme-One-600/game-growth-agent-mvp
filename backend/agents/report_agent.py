from sqlalchemy.orm import Session
from backend.agents.base import BaseAgent
from backend.models import PlayerFeedback, AgentRun


class ReportAgent(BaseAgent):
    name = "日报复盘Agent"
    system_prompt = """
你是游戏增长团队负责人，擅长把广告数据、社群反馈、客服问题和 Agent 输出汇总成日报。
日报必须包含：今日概览、关键问题、优化动作、明日计划、风险提醒、Token消耗。
"""

    async def daily_report(self, db: Session, ads_analysis: str = ""):
        feedback_rows = db.query(PlayerFeedback).order_by(PlayerFeedback.id.desc()).limit(50).all()
        feedback_text = "\n".join([f"- [{r.source}/{r.user_segment}] {r.content}" for r in feedback_rows]) or "暂无玩家反馈"

        runs = db.query(AgentRun).order_by(AgentRun.id.desc()).limit(20).all()
        token_total = sum(r.estimated_tokens for r in runs)
        recent_runs = "\n".join([f"- {r.agent_name}: {r.output[:120]}..." for r in runs])

        prompt = f"""
请生成一份游戏增长运营日报。

【投放数据分析】
{ads_analysis}

【玩家反馈】
{feedback_text}

【近期 Agent 运行摘要】
{recent_runs}

【今日估算 Token 消耗】
{token_total}

请输出：
1. 今日核心结论
2. 广告投放表现
3. 玩家反馈与社群问题
4. 明日素材需求
5. 飞书/企业微信任务清单
6. 风险提醒
7. Token 消耗说明
"""
        return await self.call_llm(prompt, temperature=0.3)
