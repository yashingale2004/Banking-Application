from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Literal


class LoanCreate(BaseModel):
    loan_type: Literal[
        "personal",
        "home",
        "education"
    ]

    amount: Decimal = Field(gt=0, le=10000000)
    tenure_months: int = Field(ge=1, le=480)


class EMIRequest(BaseModel):
    principal: Decimal = Field(gt=0)
    annual_rate: float = Field(ge=0, le=50)
    months: int = Field(ge=1, le=480)