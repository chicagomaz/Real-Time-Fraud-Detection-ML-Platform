from pydantic import BaseModel, Field
from typing import Optional, List


class TransactionRequest(BaseModel):
    transaction_id: str = Field(..., description="Unique transaction ID")
    user_id: str = Field(..., description="User ID")
    merchant_id: str = Field(..., description="Merchant ID")
    amount: float = Field(..., gt=0, description="Transaction amount")
    merchant_category: str = Field(..., description="Merchant category")
    timestamp: Optional[str] = Field(None, description="Transaction timestamp")
    location: Optional[str] = Field(None, description="Transaction location")
    device_id: Optional[str] = Field(None, description="Device ID")


class BatchTransactionRequest(BaseModel):
    transactions: List[TransactionRequest]


class FeatureRequest(BaseModel):
    entity_type: str
    entity_id: str
    features: Optional[List[str]] = None
