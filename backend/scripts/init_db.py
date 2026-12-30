"""Create the tables and load your frontend's current content. Safe to run again.
Usage: python -m scripts.init_db"""
from sqlalchemy import select

from app import models
from app.database import Base, SessionLocal, engine

CAMPAIGNS = [
    ("Books for every child", "Stock ten village reading corners.", "Sample money pledged towards books and shelves.",
     "1497486751825-1233686d5d80", 6800, 10000, None, ["Stock ten reading corners", "Run weekly reading circles"]),
    ("Plant 5,000 trees", "Restore shade and green cover.", "Sample count of saplings planted, not survival.",
     "1542601906990-b4d3fb778b09", 2100, 5000, "trees", ["Plant native saplings", "Train local caretakers"]),
    ("Skills for women", "Fund places on a training programme.", "Sample count of places funded, not course completions.",
     "1573164713988-8665fc963095", 164, 200, "places", ["Offer 200 training places", "Teach digital and money skills"]),
]
STATS = {
    "about": [(8, "Years of service"), (32, "Villages reached"), (45, "Partner schools")],
    "impact": [(25000, "People reached"), (120, "Community projects"), (850, "Volunteers"), (60, "Educational initiatives")],
}


def seed(db) -> None:
    if not db.scalar(select(models.Campaign.id).limit(1)):
        for title, text, meaning, img, raised, goal, unit, goals in CAMPAIGNS:
            db.add(models.Campaign(title=title, text=text, meaning=meaning, img=img, raised=raised, goal=goal,
                                   unit=unit, objectives=[models.CampaignObjective(text=g) for g in goals]))
    if not db.scalar(select(models.ImpactStat.id).limit(1)):
        for section, rows in STATS.items():
            db.add_all(models.ImpactStat(section=section, value=v, label=l, sort_order=i)
                       for i, (v, l) in enumerate(rows))
    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(engine)  # creates missing tables; it does not alter existing ones
    with SessionLocal() as session:
        seed(session)
    print("Database ready.")
