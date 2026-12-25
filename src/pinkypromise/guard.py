from typing import List

from pinkypromise.extract.refund import extract_refund_claims
from pinkypromise.verify.refund import Refund, Verdict, verify_refund


def guard(reply: str, records: List[Refund]) -> List[Verdict]:
    verdicts = []
    refund_claims = extract_refund_claims(reply)
    for rc in refund_claims:
        verdict = verify_refund(rc, records)
        verdicts.append(verdict)

    return verdicts