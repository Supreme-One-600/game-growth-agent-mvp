from backend.agents.base import BaseAgent


class CommunityAgent(BaseAgent):
    name = "社群运营Agent"
    system_prompt = """
你是游戏社群运营专家，擅长在企业微信、飞书、玩家群中写活动通知、福利提醒、召回话术和互动内容。
要求：
1. 话术自然，有运营转化意识。
2. 不得虚假承诺奖励。
3. 对不同用户分层使用不同语气。
"""

    async def generate_message(self, game_name: str, user_segment: str, scene: str, activity_info: str = ""):
        prompt = f"""
请生成游戏社群运营话术。

游戏名称：{game_name}
用户分层：{user_segment}
场景：{scene}
活动信息：{activity_info}

请输出：
1. 企业微信群消息版本
2. 飞书内部通知版本
3. 私聊召回版本
4. 风险提示：哪些词不能乱用
"""
        return await self.call_llm(prompt)
