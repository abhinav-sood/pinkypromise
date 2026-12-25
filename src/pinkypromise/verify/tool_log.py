from typing import Literal, Any

from pydantic import BaseModel, Field

from pinkypromise.claims import RefundClaim

class ToolCall(BaseModel):
    tool_name: str
    inputs: dict[str, Any]
    result: Literal["Success", "Fail"]
