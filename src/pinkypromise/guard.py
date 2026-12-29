
from pinkypromise.extract.refund import extract_refund_claims
from pinkypromise.verify.refund import Refund, Verdict, verify_refund


def guard(reply: str, records: list[Refund]) -> list[Verdict]:
    verdicts = []
    refund_claims = extract_refund_claims(reply)
    for rc in refund_claims:
        verdict = verify_refund(rc, records)
        verdicts.append(verdict)

    return verdicts

def safe_reply(reply: str, records: list[Refund]) -> str:
    saw_failed = False
    saw_unknown = False
    verdicts = guard(reply=reply, records=records)
    for verdict in verdicts:
        if verdict.result == "False":
            saw_failed = True
        if verdict.result == "Unknown":
            saw_unknown = True
    if saw_failed:
        return "I couldn't confirm that action was completed."
    if saw_unknown:
        return "That action may still be in progress."
    return reply