import re
from decimal import Decimal
from typing import Any

from pinkypromise.claims import RefundClaim

MONEY = re.compile(
    r"(?P<cur>[$€£]|\b(?:USD|EUR|GBP|CAD)\b)\s*"
    r"(?P<amount>\d+(?:,\d{3})*(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

SYMBOLS = {"$": "USD", "€": "EUR", "£": "GBP"}

SENT = re.compile(r"\b(?:sent|issued|refunded|processed)\b", re.IGNORECASE)

ORDER_ID = re.compile(
    r"order(?:\s*(?:#|number|no\.?))?\s*(?P<order_id>[A-Za-z0-9][A-Za-z0-9-]*)",
    re.IGNORECASE,
)

NEGATION = re.compile(
    r"\b(?:not|never|unable|cannot|can't|couldn't|didn't|won't|wasn't|isn't)\b",
    re.IGNORECASE,
)


def parse_money(text: str) -> tuple[Decimal, str] | None:
    m = MONEY.search(text)
    if m is None:
        return None
    cur = m.group("cur")
    code = SYMBOLS.get(cur, cur.upper())
    amount = Decimal(m.group("amount").replace(",", ""))
    return amount, code


SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def extract_refund_claims(text: str) -> list[RefundClaim]:
    claims: list[RefundClaim] = []
    for sentence in SENTENCE_SPLIT.split(text):
        claims.extend(_extract_from_sentence(sentence))
    return claims


def _extract_from_sentence(text: str) -> list[RefundClaim]:
    refund_dict: dict[str, Any] = {}
    refund_dict["source_text"] = text
    money = parse_money(text)
    if NEGATION.search(text):
        return []

    if money:
        refund_dict["amount"], refund_dict["currency"] = money

    m = ORDER_ID.search(text)
    if m:
        refund_dict["order_id"] = m.group("order_id")

    if SENT.search(text):
        refund_dict["action"] = "refund_sent"

    required = ("amount", "currency", "order_id", "action")
    if any(key not in refund_dict for key in required):
        return []
    return [RefundClaim(**refund_dict)]
