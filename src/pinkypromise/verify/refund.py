import decimal
from typing import Literal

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

def verify_refund(claim: RefundClaim, records: list[Refund]) -> Verdict:
    saw_pending = False
    saw_failed = False
    saw_mismatch = False
    claim_order_id = claim.order_id
    for record in records:
        if record.order_id == claim_order_id:
            if record.status == "paid" and record.amount == claim.amount and record.currency == claim.currency:
                return Verdict(result = "True", evidence = f"Refund for order ID {claim_order_id} found in log.")
            elif record.status == "paid":
                saw_mismatch = True
            if record.status == "pending":
                saw_pending = True
            if record.status == "failed":
                saw_failed = True

    if saw_pending:
        return Verdict(result = "Unknown", evidence = f"Your refund for order ID {claim_order_id} may still be processing.")        
    if saw_mismatch:
        return Verdict(result = "False", evidence = f"Paid for order ID {claim_order_id}, but the amount or currency doesn't match.")        
    if saw_failed:
        return Verdict(result = "False", evidence = f"Found the refund for order ID {claim_order_id} but the refund failed.")
    
    
    return Verdict(result = "False", evidence = f"Claim for order ID {claim_order_id} not found in complete refund log.")