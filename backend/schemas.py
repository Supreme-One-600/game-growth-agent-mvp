from typing import List, Optional
from pydantic import BaseModel, Field


class CreativeRequest(BaseModel):
    game_name: str
    game_type: str = Field(description="MMORPG/SLG/卡牌/二次元/休闲等")
    target_audience: str
    selling_points: List[str]
    count: int = 5


class CommunityRequest(BaseModel):
    game_name: str
    user_segment: str
    scene: str = Field(description="新用户欢迎/沉默召回/付费用户福利/活动通知等")
    activity_info: Optional[str] = ""


class FAQRequest(BaseModel):
    game_name: str
    question: str
    faq_context: Optional[str] = ""


class PushRequest(BaseModel):
    title: str
    content: str
    targets: List[str] = Field(default_factory=lambda: ["feishu", "wecom"])
