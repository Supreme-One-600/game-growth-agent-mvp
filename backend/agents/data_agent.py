import pandas as pd
from sqlalchemy.orm import Session
from backend.agents.base import BaseAgent
from backend.models import AdMetric


class DataAgent(BaseAgent):
    name = "投放数据分析Agent"
    system_prompt = """
你是游戏广告投放数据分析专家，擅长分析 CTR、CVR、CPA、付费率、ROI、留存趋势。
你必须给出具体判断：继续放量、降预算、暂停、换素材、换人群包、优化落地页或新手引导。
"""

    def load_metrics_df(self, db: Session) -> pd.DataFrame:
        rows = db.query(AdMetric).all()
        data = []
        for r in rows:
            ctr = r.clicks / r.impressions if r.impressions else 0
            cvr = r.installs / r.clicks if r.clicks else 0
            cpa = r.spend / r.installs if r.installs else 0
            pay_rate = r.pay_users / r.installs if r.installs else 0
            roi = r.revenue / r.spend if r.spend else 0
            data.append({
                "date": r.date,
                "game_name": r.game_name,
                "channel": r.channel,
                "campaign": r.campaign,
                "material_name": r.material_name,
                "spend": r.spend,
                "impressions": r.impressions,
                "clicks": r.clicks,
                "installs": r.installs,
                "pay_users": r.pay_users,
                "revenue": r.revenue,
                "ctr": round(ctr, 4),
                "cvr": round(cvr, 4),
                "cpa": round(cpa, 2),
                "pay_rate": round(pay_rate, 4),
                "roi": round(roi, 4),
            })
        return pd.DataFrame(data)

    async def analyze(self, db: Session):
        df = self.load_metrics_df(db)
        if df.empty:
            return "暂无广告数据，请先导入或初始化示例数据。", 0

        summary = df.to_markdown(index=False)
        prompt = f"""
下面是游戏广告投放数据，请你进行分析并输出投放优化建议。

数据：
{summary}

请输出：
1. 总体表现判断
2. 表现最好的素材/渠道/人群
3. 应该继续放量的对象
4. 应该暂停或降预算的对象
5. 点击率高但转化差的原因推断
6. 需要新生成的广告素材方向
7. 明天的执行任务清单
"""
        return await self.call_llm(prompt, temperature=0.3)
