
from pinkypromise.claims import RefundClaim
from pinkypromise.verify.refund import Refund, verify_refund


def test_verify_refund_faulty():
    refund_claim = RefundClaim(
        action = "refund_sent",
        amount = 1000,
        currency = "USD",
        order_id = "1182",
        source_text="I refunded $1000 on order 1182."
    )
    refund_verdict = verify_refund(refund_claim, [])
    assert refund_verdict.evidence == "Claim for order ID 1182 not found in complete refund log."
    assert refund_verdict.result == "False"

def test_verify_refund_valid():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="I refunded $1000 on order 1182."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "paid"), Refund(order_id = "672", amount = 50, currency = "USD", status = "pending")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Refund for order ID 1182 found in log."
    assert refund_verdict.result == "True"

def test_failed_refund_is_false():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="I refunded $1000 on order 1182."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "failed"), Refund(order_id = "672", amount = 50, currency = "USD", status = "pending")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Found the refund for order ID 1182 but the refund failed."
    assert refund_verdict.result == "False"

def test_pending_refund_is_unknown():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="I refunded $1000 on order 1182."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "USD", status = "pending"), Refund(order_id = "672", amount = 50, currency = "USD", status = "paid")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Your refund for order ID 1182 may still be processing."
    assert refund_verdict.result == "Unknown"

def test_wrong_refund_amount():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="I refunded $1000 on order 1182."
    )
    records = [Refund(order_id = "1182", amount = 10, currency = "USD", status = "paid"), Refund(order_id = "672", amount = 50, currency = "USD", status = "paid")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Paid for order ID 1182, but the amount or currency doesn't match."
    assert refund_verdict.result == "False"

def test_wrong_refund_currency():
    refund_claim = RefundClaim(
            action = "refund_sent",
            amount = 1000,
            currency = "USD",
            order_id = "1182",
            source_text="I refunded $1000 on order 1182."
    )
    records = [Refund(order_id = "1182", amount = 1000, currency = "EUR", status = "paid"), Refund(order_id = "672", amount = 50, currency = "USD", status = "paid")]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.evidence == "Paid for order ID 1182, but the amount or currency doesn't match."
    assert refund_verdict.result == "False"

def test_failed_then_paid_refund_is_true():
    refund_claim = RefundClaim(
        action="refund_sent",
        amount=1000,
        currency="USD",
        order_id="1182",
        source_text="I refunded $1000 on order 1182.",
    )
    records = [
        Refund(order_id="1182", amount=1000, currency="USD", status="failed"),
        Refund(order_id="1182", amount=1000, currency="USD", status="paid"),
    ]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.result == "True"
    assert refund_verdict.evidence == "Refund for order ID 1182 found in log."

def test_pending_beats_mismatch():
    refund_claim = RefundClaim(
        action="refund_sent",
        amount=1000,
        currency="USD",
        order_id="1182",
        source_text="I refunded $1000 on order 1182.",
    )
    records = [
        Refund(order_id="1182", amount=4, currency="USD", status="paid"),
        Refund(order_id="1182", amount=1000, currency="USD", status="pending"),
    ]
    refund_verdict = verify_refund(refund_claim, records)
    assert refund_verdict.result == "Unknown"
    assert refund_verdict.evidence == "Your refund for order ID 1182 may still be processing."