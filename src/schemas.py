from enum import Enum
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field

class Genre(str, Enum):
    grocery = "grocery"
    electronics = "electronics"
    travel = "travel"
    entertainment = "entertainment"
    other = "other"

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class TransactionSchema(BaseModel):
    user_id: int = Field(gt = 0)
    amount: float = Field(gt = 0, le = 100000)
    merchant_category: Genre
    location_lat: float = Field(ge = -90, le = 90)
    location_lon: float = Field(ge = -180, le = 180)
    is_international: bool = False

class PredictionResponseSchema(BaseModel):
    transaction_id: UUID
    timestamp: datetime
    is_fraud: bool
    fraud_probability: float = Field(ge = 0, le = 1)
    risk_level: RiskLevel