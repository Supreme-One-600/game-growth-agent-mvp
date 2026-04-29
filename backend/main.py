from pathlib import Path
from fastapi import FastAPI, Depends, UploadFile, File
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from backend.db import Base, engine, get_db
from backend.schemas import CreativeRequest, CommunityRequest, FAQRequest, PushRequest
from backend.agents.creative_agent import CreativeAgent
from backend.agents.data_agent import DataAgent
from backend.agents.community_agent import CommunityAgent
from backend.agents.customer_service_agent import CustomerServiceAgent
from backend.agents.orchestrator import GrowthOrchestrator
from backend.connectors.feishu import push_feishu
from backend.connectors.wecom import push_wecom
from backend.connectors.ads import import_ads_csv
from backend.connectors.game_backend import import_feedback_csv
from backend.services.seed_data import seed
from backend.scheduler import start_scheduler

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI 游戏增长运营 Agent MVP",
    description="多 Agent + 飞书/企业微信 + 广告数据分析 + 游戏运营自动化",
    version="0.1.0",
)


@app.on_event("startup")
async def on_startup():
    start_scheduler()


@app.get("/", response_class=HTMLResponse)
async def index():
    return Path("frontend/index.html").read_text(encoding="utf-8")


@app.post("/api/seed")
async def seed_api(db: Session = Depends(get_db)):
    return seed(db)


@app.post("/api/creative/generate")
async def generate_creative(req: CreativeRequest, db: Session = Depends(get_db)):
    agent = CreativeAgent(db)
    result, tokens = await agent.generate(
        game_name=req.game_name,
        game_type=req.game_type,
        target_audience=req.target_audience,
        selling_points=req.selling_points,
        count=req.count,
    )
    return {"agent": agent.name, "estimated_tokens": tokens, "result": result}


@app.post("/api/ads/import")
async def import_ads(file: UploadFile = File(...), db: Session = Depends(get_db)):
    tmp = Path("/tmp") / file.filename
    tmp.write_bytes(await file.read())
    count = import_ads_csv(db, str(tmp))
    return {"imported": count}


@app.post("/api/feedback/import")
async def import_feedback(file: UploadFile = File(...), db: Session = Depends(get_db)):
    tmp = Path("/tmp") / file.filename
    tmp.write_bytes(await file.read())
    count = import_feedback_csv(db, str(tmp))
    return {"imported": count}


@app.post("/api/ads/analyze")
async def analyze_ads(db: Session = Depends(get_db)):
    agent = DataAgent(db)
    result, tokens = await agent.analyze(db)
    return {"agent": agent.name, "estimated_tokens": tokens, "result": result}


@app.post("/api/community/message")
async def community_message(req: CommunityRequest, db: Session = Depends(get_db)):
    agent = CommunityAgent(db)
    result, tokens = await agent.generate_message(
        game_name=req.game_name,
        user_segment=req.user_segment,
        scene=req.scene,
        activity_info=req.activity_info or "",
    )
    return {"agent": agent.name, "estimated_tokens": tokens, "result": result}


@app.post("/api/cs/answer")
async def cs_answer(req: FAQRequest, db: Session = Depends(get_db)):
    agent = CustomerServiceAgent(db)
    result, tokens = await agent.answer(
        game_name=req.game_name,
        question=req.question,
        faq_context=req.faq_context or "",
    )
    return {"agent": agent.name, "estimated_tokens": tokens, "result": result}


@app.post("/api/report/daily")
async def daily_report(db: Session = Depends(get_db)):
    orchestrator = GrowthOrchestrator(db)
    return await orchestrator.run_daily_loop()


@app.post("/api/report/daily/push")
async def daily_report_push(db: Session = Depends(get_db)):
    orchestrator = GrowthOrchestrator(db)
    result = await orchestrator.run_daily_loop()
    title = "游戏增长运营日报"
    content = result["daily_report"]

    feishu_ret = await push_feishu(title, content)
    wecom_ret = await push_wecom(title, content)

    return {
        "report": result,
        "push": {
            "feishu": feishu_ret,
            "wecom": wecom_ret,
        },
    }


@app.post("/api/push")
async def push(req: PushRequest):
    result = {}
    if "feishu" in req.targets:
        result["feishu"] = await push_feishu(req.title, req.content)
    if "wecom" in req.targets:
        result["wecom"] = await push_wecom(req.title, req.content)
    return result
