import re
from typing import Iterable

MONEY_RE = re.compile(r"(?:₹|Rs\.?|INR)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{1,2})?|[0-9]+(?:\.[0-9]{1,2})?)", re.I)
DATE_RE = re.compile(
    r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b"
)

TOTAL_HINTS = ("grand total", "total", "amount payable", "net amount", "balance due")
IGNORE_HINTS = ("subtotal", "tax", "gst", "cgst", "sgst", "discount", "change", "cash")

def _amounts(line: str) -> list[float]:
    values = []
    for match in MONEY_RE.finditer(line):
        raw = match.group(1).replace(",", "")
        try:
            values.append(float(raw))
        except ValueError:
            continue
    return values

def extract_bill_data(lines: Iterable[str]) -> dict:
    lines = [str(line).strip() for line in lines if str(line).strip()]
    joined = "\n".join(lines)

    merchant = lines[0] if lines else ""
    date_match = DATE_RE.search(joined)
    bill_date = date_match.group(0) if date_match else ""

    total = None
    # Prefer an amount on a line explicitly labelled as total.
    for line in lines:
        lower = line.lower()
        if any(hint in lower for hint in TOTAL_HINTS):
            amounts = _amounts(line)
            if amounts:
                total = amounts[-1]
                break

    # Fallback: last detected monetary value, clearly marked as an estimate.
    estimated = False
    if total is None:
        all_amounts = [amount for line in lines for amount in _amounts(line)]
        if all_amounts:
            total = all_amounts[-1]
            estimated = True

    items = []
    for line in lines:
        lower = line.lower()
        if any(hint in lower for hint in IGNORE_HINTS + TOTAL_HINTS):
            continue
        amounts = _amounts(line)
        if amounts:
            description = MONEY_RE.sub("", line).strip(" :-|")
            if description:
                items.append({"description": description, "amount": amounts[-1]})

    summary = {
        "merchant_name": merchant,
        "bill_date": bill_date,
        "total_amount": total,
        "total_is_estimated": estimated,
        "currency": "INR (assumed)",
    }
    return {"summary": summary, "items": items, "raw_text": lines}
