import re
from pinkypromise.claims import RefundClaim

def extract_refund_claims(text: str) -> list[RefundClaim]:
    refund_dict = {}
    refund_dict["source_text"] = text
    amount_match = re.search(r"\$([\d,]+(?:\.\d{1,2})?)", text)
    if amount_match:
        refund_dict["amount"] = amount_match

    currency_match = re.search(r"(?:\$|\b(?:USD|EUR|GBP|CAD)\b)\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", text)
    if currency_match:
        refund_dict["currency"] = currency_match

    order_id_match = re.search(r"order(?:\s*(?:#|number|no\.?))?\s*(?P<order_id>[A-Za-z0-9][A-Za-z0-9-]*)", text, re.IGNORECASE)
    if order_id_match:
        refund_dict["order_id"]= order_id_match

    SENT = re.compile(r"\b(?:sent|issued|refunded|processed)\b", re.IGNORECASE)
    if SENT:
        refund_dict["action"]  = "refund_sent"

    extracted_refund = [RefundClaim(**refund_dict)]

    return extracted_refund


    
