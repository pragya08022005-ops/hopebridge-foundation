"""Endpoints anyone can call: the website uses these."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..rate_limit import limit

router = APIRouter(prefix="/api", tags=["public"])


@router.post("/volunteers", status_code=201, response_model=schemas.Message,
             dependencies=[Depends(limit("volunteer", 5, 600))])
def register_volunteer(data: schemas.VolunteerIn, db: Session = Depends(get_db)):
    db.add(models.Volunteer(**data.model_dump()))  # SQLAlchemy parameterises values: no SQL injection
    db.commit()
    return {"message": "Thank you. Your volunteer registration has been received."}


@router.post("/contact", status_code=201, response_model=schemas.Message,
             dependencies=[Depends(limit("contact", 5, 600))])
def send_message(data: schemas.ContactIn, db: Session = Depends(get_db)):
    db.add(models.ContactMessage(**data.model_dump()))
    db.commit()
    return {"message": "Thank you. Your message has been received."}


@router.get("/campaigns", response_model=list[schemas.CampaignOut])
def list_campaigns(db: Session = Depends(get_db)):
    query = select(models.Campaign).where(models.Campaign.is_active).order_by(models.Campaign.id)
    return db.scalars(query).all()


@router.get("/stats", response_model=schemas.StatsOut)
def list_stats(db: Session = Depends(get_db)):
    rows = db.scalars(select(models.ImpactStat).order_by(models.ImpactStat.sort_order, models.ImpactStat.id)).all()
    return {f"{s}Stats": [r for r in rows if r.section == s] for s in ("about", "impact")}
