import pandas as pd
from sqlalchemy.orm import Session
from backend.models import AdMetric


def import_ads_csv(db: Session, csv_path: str) -> int:
    df = pd.read_csv(csv_path)
    count = 0
    for _, row in df.iterrows():
        metric = AdMetric(
            date=str(row["date"]),
            game_name=str(row["game_name"]),
            channel=str(row["channel"]),
            campaign=str(row["campaign"]),
            material_name=str(row["material_name"]),
            spend=float(row["spend"]),
            impressions=int(row["impressions"]),
            clicks=int(row["clicks"]),
            installs=int(row["installs"]),
            pay_users=int(row["pay_users"]),
            revenue=float(row["revenue"]),
        )
        db.add(metric)
        count += 1
    db.commit()
    return count
