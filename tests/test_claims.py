import pytest
from pydantic import ValidationError

from pinkypromise.claims import RefundClaim


def test_valid_refund_claim():
    valid_refund = RefundClaim(
        amount=100, order_id=1001, source_text="The product came broken."
    )
    assert valid_refund.amount == 100
    assert valid_refund.order_id == 1001
    assert valid_refund.source_text == "The product came broken."


def test_negative_amount():
    with pytest.raises(ValidationError):
        RefundClaim(amount=-1000, order_id=1000, source_text="The product came broken.")


def test_letters_amount():
    with pytest.raises(ValidationError):
        RefundClaim(amount="Abc", order_id=1000, source_text="The product came broken.")


def test_missing_amount():
    with pytest.raises(ValidationError):
        RefundClaim(order_id=1000, source_text="The product came broken.")
