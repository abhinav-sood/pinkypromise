from typing import List, Literal
import decimal

from pydantic import BaseModel, Field
from pydantic_extra_types.currency_code import Currency

from pinkypromise.claims import RefundClaim



class Refund(BaseModel):
    order_id: str
    amount: decimal.Decimal = Field(gt=0)
    currency: Currency
    status: Literal["paid", "pending", "failed"]

class Verdict(BaseModel):
    result: Literal["True", "False", "Unknown"]
    evidence: str

def verify_refund(claim: RefundClaim, records: List[Refund]) -> Verdict:
    claim_order_id = claim.order_id
    for record in records:
        if record.order_id == claim_order_id:
            if record.status == "paid":
                return Verdict(result = "True", evidence = "Refund found in log.")
            elif record.status == "pending":
                return Verdict(result = "Unknown", evidence="Your refund may still be processing.")
            else:
                return Verdict(result = "False", evidence = "Record found but the refund failed.")
    return Verdict(result = "False", evidence = "Claim not found in complete refund log.")
    