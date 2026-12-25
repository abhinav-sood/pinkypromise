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
    r"order(?:\s*(?:#|number|no\.?))?\s*"
    r"(?P<order_id>(?=[A-Za-z-]*\d)[A-Za-z0-9][A-Za-z0-9-]*)",
    re.IGNORECASE,
)

NEGATION = re.compile(
    r"\b(?:not|never|unable|cannot|can't|couldn't|didn't|won't|wasn't|isn't)\b",
    re.IGNORECASE,
)

FUTURE = re.compile(
    r"\b(?:will|tomorrow|going to)\b|['’]ll\b",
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
    if NEGATION.search(text) or FUTURE.search(text) or not SENT.search(text):
        return []

    amounts = [parse_money(m.group()) for m in MONEY.finditer(text)]
    order_ids = [m.group("order_id") for m in ORDER_ID.finditer(text)]

    # One order: take the first amount. Several: each needs its own amount.
    if len(order_ids) > 1 and len(order_ids) != len(amounts):
        return []

    claims: list[RefundClaim] = []
    for money, order_id in zip(amounts, order_ids):
        if money is None:
            continue
        amount, currency = money
        data: dict[str, Any] = {
            "action": "refund_sent",
            "amount": amount,
            "currency": currency,
            "order_id": order_id,
            "source_text": text,
        }
        claims.append(RefundClaim(**data))
    return claims
