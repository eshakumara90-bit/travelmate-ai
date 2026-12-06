"""Receipt OCR / text extraction and structured expense parsing."""
import re
from datetime import date
from typing import Any, Dict

from ..ml.predictor import ml_service


def parse_receipt_text(raw_text: str) -> Dict[str, Any]:
    """Extract merchant title, total amount, date, and ML-predicted expense category from receipt text."""
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    merchant = lines[0][:120] if lines else "Travel Receipt Expense"

    amount_matches = re.findall(r"(?:total|amount|rs\.?|inr|₹)\s*[:\-]?\s*([\d,]+(?:\.\d{1,2})?)", raw_text, re.IGNORECASE)
    if not amount_matches:
        amount_matches = re.findall(r"(\d+(?:\.\d{1,2})?)", raw_text)

    amount = 0.0
    if amount_matches:
        parsed_nums = [float(a.replace(",", "")) for a in amount_matches]
        amount = max(parsed_nums)

    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", raw_text)
    parsed_date = date_match.group(1) if date_match else date.today().isoformat()

    category = ml_service.categorize_expense(f"{merchant} {raw_text[:200]}")

    return {
        "title": merchant,
        "amount_inr": round(amount, 2),
        "expense_date": parsed_date,
        "predicted_category": category,
        "raw_text_preview": raw_text[:300],
    }
