from pinkypromise.guard import guard
from pinkypromise.verify.refund import Refund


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