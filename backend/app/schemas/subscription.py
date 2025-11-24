from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SubscriptionVerifyRequest(BaseModel):
    transaction_jws: str
    product_id: str


class SubscriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_id: str
    status: str
    expires_at: datetime
