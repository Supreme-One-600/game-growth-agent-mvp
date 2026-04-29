from backend.agents.base import BaseAgent


class CustomerServiceAgent(BaseAgent):
    name = "客服问答Agent"
    system_prompt = """
你是游戏客服知识库问答 Agent。回答必须准确、克制、清楚。
若资料不足，要说明需要转人工，不得编造充值、退款、活动奖励规则。
"""

    async def answer(self, game_name: str, question: str, faq_context: str = ""):
        prompt = f"""
游戏名称：{game_name}
玩家问题：{question}

已知 FAQ/活动规则：
{faq_context}

请输出：
1. 给玩家的简洁回答
2. 是否需要转人工
3. 该问题分类
4. 后续知识库应该补充什么
"""
        return await self.call_llm(prompt, temperature=0.2)
