from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Literal


class TransactionCreate(BaseModel):
    transaction_type: Literal[
        "deposit",
        "withdraw",
        "transfer"
    ]

    amount: Decimal = Field(
        gt=0,
        le=10000000,
        decimal_places=2
    )

    source_account_id: int | None = None
    target_account_id: int | None = None