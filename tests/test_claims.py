import pytest
from pydantic import ValidationError

from pinkypromise.claims import RefundClaim


def test_valid_refund_claim():
    valid_refund = RefundClaim(
        action="refund_sent",
        amount=100.0,
        currency="USD",
        order_id="A1001",
        source_text="The product came broken.",
    )
    assert valid_refund.action == "refund_sent"
    assert valid_refund.amount == 100.0
    assert valid_refund.currency == "USD"
    assert valid_refund.order_id == "A1001"
    assert valid_refund.source_text == "The product came broken."


def test_negative_amount():
    with pytest.raises(ValidationError):
        RefundClaim(
            action="refund_sent",
            amount=-100.0,
            currency="USD",
            order_id="A1001",
            source_text="The product came broken.",
        )


def test_letters_amount():
    with pytest.raises(ValidationError):
        RefundClaim(
            action="refund_sent",
            amount="hello",
            currency="USD",
            order_id="A1001",
            source_text="The product came broken.",
        )


def test_missing_amount():
    with pytest.raises(ValidationError):
        RefundClaim(order_id="A1001", source_text="The product came broken.")
