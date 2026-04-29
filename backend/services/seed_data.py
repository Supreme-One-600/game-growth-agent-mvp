from pathlib import Path
from sqlalchemy.orm import Session
from backend.connectors.ads import import_ads_csv
from backend.connectors.game_backend import import_feedback_csv
from backend.models import AdMetric, PlayerFeedback


def seed(db: Session) -> dict:
    if db.query(AdMetric).count() == 0:
        ads_count = import_ads_csv(db, str(Path("data/sample_ads.csv")))
    else:
        ads_count = 0

    if db.query(PlayerFeedback).count() == 0:
        feedback_count = import_feedback_csv(db, str(Path("data/sample_feedback.csv")))
    else:
        feedback_count = 0

    return {"ads_imported": ads_count, "feedback_imported": feedback_count}
