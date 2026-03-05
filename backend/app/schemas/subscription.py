"""
Subscription schemas.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SubscriptionResponse(BaseModel):
    id: str
    plan: str
    status: str
    current_period_end: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class CheckoutRequest(BaseModel):
    plan: str  # "monthly" or "yearly"


class CheckoutResponse(BaseModel):
    checkout_url: str
