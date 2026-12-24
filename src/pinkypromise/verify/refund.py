from typing import Literal
import decimal

from pydantic import BaseModel, Field
from pydantic_extra_types.currency_code import Currency



class Refund(BaseModel):
    order_id: str
    amount: decimal.Decimal = Field(gt=0)
    currency: Currency
    status: Literal["paid", "pending", "failed"]

class Verdict(BaseModel):
    result: Literal["True", "False", "Unknown"]
    evidence: str