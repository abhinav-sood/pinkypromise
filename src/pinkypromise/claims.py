import decimal
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_extra_types.currency_code import Currency


class RefundClaim(BaseModel):
    action: Literal["refund_sent", "refund_failed", "refund_processing"]
    amount: decimal.Decimal = Field(gt=0)
    currency: Currency
    order_id: str
    source_text: str
