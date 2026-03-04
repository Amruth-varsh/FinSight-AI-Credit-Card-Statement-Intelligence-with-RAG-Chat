"""
categorizer.py — Uses Groq API to classify each transaction with category,
flags (is_emi, is_refund, is_interest, is_fee), and gst_amount.
"""

import json
from utils.groq_client import call_groq, strip_markdown_json

VALID_CATEGORIES = {
    "Food", "Travel", "Shopping", "Entertainment", "Utilities",
    "Healthcare", "Education", "EMI", "Fee", "Interest", "Refund", "Other"
}

CLASSIFY_PROMPT = """You are a financial transaction classifier for Indian credit card statements.

Given the list of transactions below, classify each one and return a JSON array with added fields.

For each transaction, add these fields:
- category     (string — MUST be exactly one of: Food, Travel, Shopping, Entertainment, Utilities, Healthcare, Education, EMI, Fee, Interest, Refund, Other)
- is_emi       (boolean — true if this is an EMI installment)
- is_refund    (boolean — true if this is a refund/reversal/cashback)
- is_interest  (boolean — true if this is interest/finance charge)
- is_fee       (boolean — true if this is a service fee, annual fee, late fee, etc.)
- gst_amount   (number or null — estimated GST component if it is a fee or tax-related; else null)

Classification guidance:
- Swiggy, Zomato, restaurants, cafes → Food
- MakeMyTrip, Uber, Ola, airlines, IRCTC, hotels → Travel
- Amazon, Flipkart, Myntra, Ajio, retail stores → Shopping
- Netflix, Spotify, BookMyShow, gaming → Entertainment
- Electricity, water, gas, internet, mobile recharge, DTH → Utilities
- Hospitals, pharmacies, clinics, MedPlus, Apollo → Healthcare
- Schools, colleges, Udemy, Coursera, tuition → Education
- EMI, installment, loan payment → EMI
- Annual fee, processing fee, late payment fee → Fee
- Finance charge, interest, cash advance charge → Interest
- Refund, reversal, cashback → Refund
- Anything else → Other

IMPORTANT:
- Return ONLY the JSON array (same order as input) with ALL original fields PLUS the new classification fields.
- Do NOT include any markdown or explanation.
- Every transaction in the input must appear in the output.

TRANSACTIONS:
{transactions_json}
"""

_DEFAULT_TAGS = {
    "category": "Other",
    "is_emi": False,
    "is_refund": False,
    "is_interest": False,
    "is_fee": False,
    "gst_amount": None,
}


def _apply_defaults(txn: dict) -> dict:
    """Ensure all classification fields exist with valid values."""
    for key, default in _DEFAULT_TAGS.items():
        txn.setdefault(key, default)
    return txn


def _validate_classified(result: list) -> list:
    """Validate and normalise each classified transaction."""
    for txn in result:
        if txn.get("category") not in VALID_CATEGORIES:
            txn["category"] = "Other"
        txn["is_emi"] = bool(txn.get("is_emi", False))
        txn["is_refund"] = bool(txn.get("is_refund", False))
        txn["is_interest"] = bool(txn.get("is_interest", False))
        txn["is_fee"] = bool(txn.get("is_fee", False))
        gst = txn.get("gst_amount")
        try:
            txn["gst_amount"] = float(gst) if gst is not None else None
        except (ValueError, TypeError):
            txn["gst_amount"] = None
    return result


def classify_transactions(transactions: list) -> list:
    """
    Classify all transactions via Groq in batches of 50.
    Returns the same list with added classification fields.
    """
    if not transactions:
        print("  [Categorizer] No transactions to classify. Skipping.")
        return []

    CHUNK_SIZE = 50
    classified = []

    for chunk_start in range(0, len(transactions), CHUNK_SIZE):
        chunk = transactions[chunk_start: chunk_start + CHUNK_SIZE]
        chunk_num = chunk_start // CHUNK_SIZE + 1
        total_chunks = (len(transactions) + CHUNK_SIZE - 1) // CHUNK_SIZE

        transactions_json = json.dumps(chunk, indent=2, ensure_ascii=False)
        prompt = CLASSIFY_PROMPT.format(transactions_json=transactions_json)

        try:
            raw_response = call_groq(
                prompt, max_tokens=8192,
                label=f"Categorizer chunk {chunk_num}/{total_chunks}"
            )
            cleaned = strip_markdown_json(raw_response)
            result = json.loads(cleaned)

            if not isinstance(result, list):
                print(f"  [Categorizer] Warning: Expected list, got {type(result)}. Using defaults.")
                classified.extend(_apply_defaults(txn) for txn in chunk)
                continue

            classified.extend(_validate_classified(result))

        except json.JSONDecodeError as e:
            print(f"  [Categorizer] ERROR: Failed to parse JSON for chunk {chunk_num} — {e}")
            classified.extend(_apply_defaults(txn) for txn in chunk)

        except Exception as e:
            print(f"  [Categorizer] Unexpected error for chunk {chunk_num}: {e}")
            raise

    return classified
