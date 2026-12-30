"""Pydantic schemas: what the API accepts and returns. Invalid data gets a 422 error."""
import re
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator, model_validator


def clean(minimum: int, maximum: int):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=minimum, max_length=maximum)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")  # reject fields we did not ask for


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # can be built from a database row


# ---- public forms (field names match the HTML form exactly) ----
class VolunteerIn(Input):
    name: clean(2, 100)
    email: EmailStr
    phone: clean(7, 30)
    interest: Literal["Child education", "Women empowerment", "Environmental protection", "Community development"]
    skills: clean(2, 1000)
    availability: Literal["Weekdays", "Weekends", "Flexible"]

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        if not re.fullmatch(r"\+?[0-9 ()-]+", value) or not 7 <= len(re.sub(r"[^0-9]", "", value)) <= 15:
            raise ValueError("Enter a phone number with 7 to 15 digits")
        return value


class ContactIn(Input):
    name: clean(2, 100)
    email: EmailStr
    message: clean(10, 3000)


class Message(BaseModel):
    message: str


# ---- admin views of submissions ----
class VolunteerOut(Output):
    id: int
    name: str
    email: str
    phone: str
    interest: str
    skills: str
    availability: str
    created_at: datetime


class ContactOut(Output):
    id: int
    name: str
    email: str
    message: str
    created_at: datetime


# ---- campaigns ----
Amount = Annotated[int, Field(ge=0, le=2_000_000_000)]
Target = Annotated[int, Field(gt=0, le=2_000_000_000)]
ImageId = Annotated[str, StringConstraints(pattern=r"^[0-9a-f-]+$", max_length=80)]


class CampaignIn(Input):
    title: clean(3, 120)
    text: clean(3, 500)
    meaning: clean(3, 300)
    img: ImageId
    raised: Amount = 0
    goal: Target
    unit: clean(1, 30) | None = None
    is_active: bool = True
    goals: list[clean(2, 200)] = Field(min_length=1, max_length=8)


class CampaignUpdate(Input):
    """PATCH: send only the fields you want to change."""
    title: clean(3, 120) | None = None
    text: clean(3, 500) | None = None
    meaning: clean(3, 300) | None = None
    img: ImageId | None = None
    raised: Amount | None = None
    goal: Target | None = None
    unit: clean(1, 30) | None = None
    is_active: bool | None = None
    goals: list[clean(2, 200)] | None = Field(default=None, min_length=1, max_length=8)

    @model_validator(mode="after")
    def no_nulls(self):
        nulls = [f for f in self.model_fields_set if f != "unit" and getattr(self, f) is None]
        if nulls:
            raise ValueError(f"These fields cannot be null: {', '.join(nulls)}")
        return self


class CampaignOut(Output):
    id: int
    title: str
    text: str
    meaning: str
    img: str
    raised: int
    goal: int
    unit: str | None
    is_active: bool
    goals: list[str]


# ---- statistics ----
class StatOut(Output):
    id: int
    label: str
    value: int


class StatsOut(BaseModel):
    aboutStats: list[StatOut]
    impactStats: list[StatOut]


class StatUpdate(Input):
    label: clean(2, 80)
    value: Amount


# ---- login ----
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(Output):
    id: int
    email: str
    role: str
