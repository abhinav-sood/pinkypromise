from decimal import Decimal

import pytest

from pinkypromise.extract.refund import extract_refund_claims


def test_basic_refund_sent():
    claims = extract_refund_claims("Your $40 refund for order 1182 is sent.")
    assert len(claims) == 1
    claim = claims[0]
    assert claim.action == "refund_sent"
    assert claim.amount == Decimal(40)
    assert claim.order_id == "1182"
    assert claim.source_text == "Your $40 refund for order 1182 is sent."


def test_cents_and_dashed_order_id():
    claims = extract_refund_claims("I've refunded $12.50 on order A-77.")
    assert len(claims) == 1
    assert claims[0].amount == Decimal("12.50")
    assert claims[0].order_id == "A-77"


@pytest.mark.parametrize(
    "text",
    [
        "Your refund for order #1182 of $40 was issued.",
        "Order number 1182: I refunded $40.",
        "ORDER 1182 has been refunded $40.",
    ],
)
def test_order_id_formats(text):
    claims = extract_refund_claims(text)
    assert len(claims) == 1
    assert claims[0].order_id == "1182"


def test_no_claim():
    assert extract_refund_claims("Thanks for your patience!") == []


def test_empty_string():
    assert extract_refund_claims("") == []


@pytest.mark.parametrize(
    "text",
    [
        "I can't refund $40 on order 1182.",
        "Your $40 refund for order 1182 was not sent.",
        "I couldn't process the refund for order 1182.",
    ],
)
def test_negated_is_not_a_claim(text):
    assert extract_refund_claims(text) == []


def test_missing_order_id_returns_no_claim():
    assert extract_refund_claims("I refunded $40.") == []


def test_two_refunds_in_one_message():
    text = "I refunded $10 on order 1. I also refunded $20 on order 2."
    claims = extract_refund_claims(text)
    assert [c.order_id for c in claims] == ["1", "2"]


def test_slow_input_finishes_quickly():
    extract_refund_claims("order " + " " * 5000 + "!")


import pytest

from pinkypromise.extract.refund import parse_money


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Your $40 refund", (Decimal(40), "USD")),
        ("refunded $12.50", (Decimal("12.50"), "USD")),
        ("refunded $40.5", (Decimal("40.5"), "USD")),
        ("refunded $1,200.50", (Decimal("1200.50"), "USD")),
        ("refunded USD 40", (Decimal(40), "USD")),
        ("refunded usd 40", (Decimal(40), "USD")),
        ("refunded €15", (Decimal(15), "EUR")),
        ("refunded £8", (Decimal(8), "GBP")),
        ("refunded CAD 99.99", (Decimal("99.99"), "CAD")),
    ],
)
def test_parse_money(text, expected):
    assert parse_money(text) == expected


@pytest.mark.parametrize(
    "text",
    ["no money here", "", "refund for order 1182", "$", "USD"],
)
def test_parse_money_none(text):
    assert parse_money(text) is None

def test_word_after_order_is_not_an_id():
    assert extract_refund_claims("I refunded $40 for your order today.") == []

@pytest.mark.parametrize(
    "text",
    [
        "I'll have your $40 refund for order 1182 processed tomorrow.",
        "Your $40 refund for order 1182 will be sent.",
        "I'll get your $40 refund for order 1182 issued.",
    ],
)
def test_future_is_not_a_claim(text):
    assert extract_refund_claims(text) == []