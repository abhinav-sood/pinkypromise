from pinkypromise.guard import guard
from pinkypromise.verify.refund import Refund
from pinkypromise.guard import safe_reply


def test_true_claim():
    records = [Refund(order_id="1182", amount=40, currency="USD", status="paid")]
    verdicts = guard("Your $40 refund for order 1182 is sent.", records)
    assert [v.result for v in verdicts] == ["True"]


def test_wrong_amount():
    records = [Refund(order_id="1182", amount=4, currency="USD", status="paid")]
    verdicts = guard("Your $40 refund for order 1182 is sent.", records)
    assert [v.result for v in verdicts] == ["False"]


def test_two_claims():
    records = [Refund(order_id="1", amount=10, currency="USD", status="paid")]
    reply = "I refunded $10 on order 1. I also refunded $20 on order 2."
    verdicts = guard(reply, records)
    assert [v.result for v in verdicts] == ["True", "False"]


def test_no_claims():
    assert guard("Thanks for your patience!", []) == []


REPLY = "Your $40 refund for order 1182 is sent."
FAILED_MSG = "I couldn't confirm that action was completed."
UNKNOWN_MSG = "That action may still be in progress."


def test_paid_keeps_reply():
    records = [Refund(order_id="1182", amount=40, currency="USD", status="paid")]
    assert safe_reply(REPLY, records) == REPLY


def test_no_record_blocks_reply():
    records = []
    assert safe_reply(REPLY, records) == FAILED_MSG


def test_pending_says_in_progress():
    records = [Refund(order_id="1182", amount=40, currency="USD", status="pending")]
    assert safe_reply(REPLY, records) == UNKNOWN_MSG


def test_false_beats_unknown():
    reply = "I refunded $10 on order 1. I also refunded $20 on order 2."
    records = [Refund(order_id="1", amount=10, currency="USD", status="pending")]
    assert safe_reply(reply, records) == FAILED_MSG