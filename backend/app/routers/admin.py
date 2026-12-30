"""Protected endpoints.
editor: manage campaigns and statistics.  admin: the same, plus personal data."""
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import require_role

router = APIRouter(prefix="/api/admin", tags=["admin"])
staff = require_role("admin", "editor")
admin_only = [Depends(require_role("admin"))]


def find(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(404, "Not found")
    return item


def save(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A campaign with that title already exists")


@router.get("/campaigns", response_model=list[schemas.CampaignOut], dependencies=[Depends(staff)])
def all_campaigns(db: Session = Depends(get_db)):
    return db.scalars(select(models.Campaign).order_by(models.Campaign.id)).all()


@router.post("/campaigns", status_code=201, response_model=schemas.CampaignOut)
def create_campaign(data: schemas.CampaignIn, db: Session = Depends(get_db), user: models.User = Depends(staff)):
    campaign = models.Campaign(**data.model_dump(exclude={"goals"}), updated_by_id=user.id)
    campaign.objectives = [models.CampaignObjective(text=g) for g in data.goals]
    db.add(campaign)
    save(db)
    return campaign


@router.patch("/campaigns/{campaign_id}", response_model=schemas.CampaignOut)
def update_campaign(campaign_id: int, data: schemas.CampaignUpdate,
                    db: Session = Depends(get_db), user: models.User = Depends(staff)):
    campaign = find(db, models.Campaign, campaign_id)
    changes = data.model_dump(exclude_unset=True)  # only what the client actually sent
    goals = changes.pop("goals", None)
    for field, value in changes.items():
        setattr(campaign, field, value)
    if goals is not None:
        campaign.objectives = [models.CampaignObjective(text=g) for g in goals]
    campaign.updated_by_id = user.id
    save(db)
    return campaign


@router.patch("/stats/{stat_id}", response_model=schemas.StatOut, dependencies=[Depends(staff)])
def update_stat(stat_id: int, data: schemas.StatUpdate, db: Session = Depends(get_db)):
    stat = find(db, models.ImpactStat, stat_id)
    stat.label, stat.value = data.label, data.value
    db.commit()
    return stat


def newest(db: Session, model, limit: int, offset: int):
    return db.scalars(select(model).order_by(model.id.desc()).limit(limit).offset(offset)).all()


@router.get("/volunteers", response_model=list[schemas.VolunteerOut], dependencies=admin_only)
def volunteers(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    return newest(db, models.Volunteer, limit, offset)


@router.get("/messages", response_model=list[schemas.ContactOut], dependencies=admin_only)
def messages(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    return newest(db, models.ContactMessage, limit, offset)


@router.delete("/volunteers/{item_id}", status_code=204, dependencies=admin_only)
def delete_volunteer(item_id: int, db: Session = Depends(get_db)):
    db.delete(find(db, models.Volunteer, item_id))
    db.commit()
    return Response(status_code=204)


@router.delete("/messages/{item_id}", status_code=204, dependencies=admin_only)
def delete_message(item_id: int, db: Session = Depends(get_db)):
    db.delete(find(db, models.ContactMessage, item_id))
    db.commit()
    return Response(status_code=204)
