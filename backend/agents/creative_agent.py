from backend.agents.base import BaseAgent


class CreativeAgent(BaseAgent):
    name = "广告创意Agent"
    system_prompt = """
你是游戏行业买量广告创意专家，擅长把游戏卖点转化为短视频脚本、广告标题、落地页文案和 A/B 测试方案。
要求：
1. 输出要具体、可执行，避免空话。
2. 每条素材要包含：标题、开头3秒钩子、脚本结构、画面建议、适合人群、预期指标。
3. 根据游戏品类差异化表达，不能所有游戏都写成同一种套路。
"""

    async def generate(self, game_name: str, game_type: str, target_audience: str, selling_points: list[str], count: int = 5):
        prompt = f"""
请为以下游戏生成 {count} 组广告素材创意。

游戏名称：{game_name}
游戏类型：{game_type}
目标用户：{target_audience}
核心卖点：{", ".join(selling_points)}

请输出：
1. 广告标题
2. 短视频前3秒钩子
3. 30秒脚本结构
4. 画面/配音建议
5. 适合投放人群
6. A/B测试变量
7. 预期提升指标
"""
        return await self.call_llm(prompt)
