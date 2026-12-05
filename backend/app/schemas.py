import datetime as dt
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

Channel = Literal["email", "social", "search", "display", "content"]
CampaignStatus = Literal["draft", "active", "paused", "completed"]
CustomerStatus = Literal["lead", "active", "churned"]
MAX_MONEY = 9_999_999_999


class In(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CampaignIn(In):
    name: str = Field(min_length=1, max_length=150)
    channel: Channel
    status: CampaignStatus = "draft"
    objective: str = Field(default="", max_length=1000)
    budget: float = Field(default=0, ge=0, le=MAX_MONEY)
    start_date: dt.date
    end_date: dt.date | None = None

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")
        return self


class CampaignOut(Out, CampaignIn):
    id: int


class MetricIn(In):
    day: dt.date
    impressions: int = Field(ge=0, le=2_000_000_000)
    clicks: int = Field(ge=0, le=2_000_000_000)
    conversions: int = Field(ge=0, le=2_000_000_000)
    spend: float = Field(ge=0, le=MAX_MONEY)
    revenue: float = Field(ge=0, le=MAX_MONEY)

    @model_validator(mode="after")
    def check_funnel(self):
        if self.clicks > self.impressions:
            raise ValueError("Clicks cannot exceed impressions")
        return self


class MetricOut(Out):
    id: int
    day: dt.date
    impressions: int
    clicks: int
    conversions: int
    spend: float
    revenue: float


class CustomerIn(In):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    company: str = Field(default="", max_length=100)
    status: CustomerStatus = "lead"
    total_spend: float = Field(default=0, ge=0, le=MAX_MONEY)


class CustomerOut(Out):
    id: int
    name: str
    email: str
    company: str
    status: str
    total_spend: float


class ContentIn(In):
    content_type: Literal["email", "social_post", "ad_copy", "blog_outline"]
    product: str = Field(min_length=2, max_length=500)
    audience: str = Field(min_length=2, max_length=300)
    tone: Literal["professional", "friendly", "playful", "urgent"] = "professional"
    extra: str = Field(default="", max_length=500)
