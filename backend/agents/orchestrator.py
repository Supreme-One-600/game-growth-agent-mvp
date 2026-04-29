from sqlalchemy.orm import Session
from backend.agents.creative_agent import CreativeAgent
from backend.agents.data_agent import DataAgent
from backend.agents.community_agent import CommunityAgent
from backend.agents.customer_service_agent import CustomerServiceAgent
from backend.agents.report_agent import ReportAgent
from backend.models import GeneratedTask


class GrowthOrchestrator:
    def __init__(self, db: Session):
        self.db = db
        self.creative = CreativeAgent(db)
        self.data = DataAgent(db)
        self.community = CommunityAgent(db)
        self.cs = CustomerServiceAgent(db)
        self.report = ReportAgent(db)

    async def run_daily_loop(self):
        ads_analysis, t1 = await self.data.analyze(self.db)
        report, t2 = await self.report.daily_report(self.db, ads_analysis=ads_analysis)

        task = GeneratedTask(
            title="根据日报执行广告素材与社群运营优化",
            owner_role="增长运营",
            priority="P0",
            detail=report,
        )
        self.db.add(task)
        self.db.commit()

        return {
            "ads_analysis": ads_analysis,
            "daily_report": report,
            "estimated_tokens": t1 + t2,
        }
