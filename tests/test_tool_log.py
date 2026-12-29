from pinkypromise.claims import RefundClaim
from pinkypromise.verify.tool_log import ToolCall, verify_tool_call

CLAIM = RefundClaim(
    action="refund_sent",
    amount=40,
    currency="USD",
    order_id="1182",
    source_text="I refunded $40 on order 1182.",
)


def refund_call(amount, result):
    return ToolCall(
        tool_name="refund_tool",
        inputs={"order_id": "1182", "amount": amount},
        result=result,
    )


def test_successful_call_is_true():
    assert verify_tool_call(CLAIM, [refund_call(40, "Success")]).result == "True"


def test_failed_call_is_false():
    verdict = verify_tool_call(CLAIM, [refund_call(40, "Fail")])
    assert verdict.result == "False"
    assert verdict.evidence == "Tool call failed."


def test_wrong_amount_is_false():
    verdict = verify_tool_call(CLAIM, [refund_call(4, "Success")])
    assert verdict.result == "False"
    assert verdict.evidence == "Mismatched amount."


def test_never_called_is_false():
    verdict = verify_tool_call(CLAIM, [])
    assert verdict.result == "False"
    assert verdict.evidence == "The corresponding tool was never called."