from pydantic import BaseModel
from typing import Literal


class AccountCreate(BaseModel):
    account_type: Literal["savings", "current"]


class AccountUpdate(BaseModel):
    account_type: Literal["savings", "current"]