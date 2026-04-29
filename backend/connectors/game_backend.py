from sqlalchemy.orm import Session
from backend.models import PlayerFeedback


def import_feedback_csv(db: Session, csv_path: str) -> int:
    import pandas as pd

    df = pd.read_csv(csv_path)
    count = 0
    for _, row in df.iterrows():
        feedback = PlayerFeedback(
            date=str(row["date"]),
            game_name=str(row["game_name"]),
            source=str(row["source"]),
            user_segment=str(row["user_segment"]),
            content=str(row["content"]),
        )
        db.add(feedback)
        count += 1
    db.commit()
    return count
