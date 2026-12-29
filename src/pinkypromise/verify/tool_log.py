from typing import List, Literal, Any

from pydantic import BaseModel, Field

from pinkypromise.claims import RefundClaim
from pinkypromise.verify.refund import Verdict


class ToolCall(BaseModel):
    tool_name: str
    inputs: dict[str, Any]
    result: Literal["Success", "Fail"]

def verify_tool_call(claim: RefundClaim, calls: List[ToolCall]) -> Verdict:
    saw_failed = False
    saw_mismatch = False
    for call in calls:
        if call.tool_name == "refund_tool" and call.inputs.get("order_id") == claim.order_id:
            if call.result == "Success" and call.inputs.get("amount") == claim.amount:
                return Verdict(result = "True", evidence = "Tool call matches the refund claim.")
            elif call.result == "Success":
                saw_mismatch = True
            else:
                saw_failed = True
    if saw_mismatch:
        return Verdict(result = "False", evidence = "Mismatched amount.")
    if saw_failed:
        return Verdict(result = "False", evidence = "Tool call failed.")
    else:
        return Verdict(result = "False", evidence = "The corresponding tool was never called.")
            
        
