import pytest
from pydantic import ValidationError

from pinkypromise.claims import RefundClaim
from pinkypromise.verify.refund import Refund, verify_refund, RefundClaim

def test_verify_refund_faulty():
    refund_claim = RefundClaim(
        action = "refund_sent",
        amount = 1000,
        currency = "USD",
        order_id = "1182",
        source_text="The product came broken."
    )
    refund_verdict = verify_refund(refund_claim, [])
    assert refund_verdict.evidence == "Claim not found in complete refund log."
    assert refund_verdict.result == "False"

def test_verify_refund_valid():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="The product came broken."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "paid"), Refund(order_id = "672", amount = 50, currency = "USD", status = "pending")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Refund found in log."
    assert refund_verdict.result == "True"

def test_failed_refund_is_false():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="The product came broken."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "failed"), Refund(order_id = "672", amount = 50, currency = "USD", status = "pending")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Record found but the refund failed."
    assert refund_verdict.result == "False"

def test_pending_refund_is_unknown():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="The product came broken."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "pending"), Refund(order_id = "672", amount = 50, currency = "USD", status = "paid")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Your refund may still be processing."
    assert refund_verdict.result == "Unknown"