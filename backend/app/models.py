"""Database tables. One class is one table; one attribute is one column."""
from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    """Staff accounts only. The public never creates accounts."""
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('admin', 'editor')", name="valid_role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))  # never the password itself
    role: Mapped[str] = mapped_column(String(20), default="editor")
    is_active: Mapped[bool] = mapped_column(default=True)


class Volunteer(Base):
    __tablename__ = "volunteers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254), index=True)
    phone: Mapped[str] = mapped_column(String(30))
    interest: Mapped[str] = mapped_column(String(50))
    skills: Mapped[str] = mapped_column(Text)
    availability: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(254))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Campaign(Base):
    __tablename__ = "campaigns"
    __table_args__ = (
        CheckConstraint("goal > 0", name="goal_positive"),
        CheckConstraint("raised >= 0", name="raised_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120), unique=True)
    text: Mapped[str] = mapped_column(String(500))
    meaning: Mapped[str] = mapped_column(String(300))  # what the progress bar represents
    img: Mapped[str] = mapped_column(String(80))  # Unsplash photo id used by the frontend
    raised: Mapped[int] = mapped_column(default=0)
    goal: Mapped[int]
    unit: Mapped[str | None] = mapped_column(String(30))  # empty means money
    is_active: Mapped[bool] = mapped_column(default=True)
    updated_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))

    # one campaign has many objectives; deleting the campaign deletes them too
    objectives: Mapped[list["CampaignObjective"]] = relationship(
        cascade="all, delete-orphan", order_by="CampaignObjective.id", lazy="selectin"
    )

    @property
    def goals(self) -> list[str]:
        return [o.text for o in self.objectives]


class CampaignObjective(Base):
    __tablename__ = "campaign_objectives"

    id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("campaigns.id", ondelete="CASCADE"), index=True)
    text: Mapped[str] = mapped_column(String(200))


class ImpactStat(Base):
    __tablename__ = "impact_stats"
    __table_args__ = (
        CheckConstraint("section IN ('about', 'impact')", name="valid_section"),
        CheckConstraint("value >= 0", name="value_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    section: Mapped[str] = mapped_column(String(10))
    label: Mapped[str] = mapped_column(String(80))
    value: Mapped[int]
    sort_order: Mapped[int] = mapped_column(default=0)
