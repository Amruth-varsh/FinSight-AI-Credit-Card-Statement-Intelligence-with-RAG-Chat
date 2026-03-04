"""
extractor.py — Uses Groq API to extract header info and raw transactions
from credit card statement text.
"""

import json
from utils.groq_client import call_groq, strip_markdown_json


# ---------------------------------------------------------------------------
# Header Extraction
# ---------------------------------------------------------------------------

HEADER_PROMPT = """You are an expert credit card statement parser.

Given the raw text of a credit card statement below, extract the following fields and return them as a valid JSON object:

- cardholder_name       (string or null)
- statement_period      (string like "01 Jan 2024 - 31 Jan 2024", or null)
- total_outstanding     (number or null)
- minimum_due           (number or null)
- due_date              (string like "15 Feb 2024", or null)
- credit_limit          (number or null)
- available_limit       (number or null)
- reward_points         (number or null — null if not present)

Rules:
- Return ONLY a JSON object. Do NOT include any explanation or markdown.
- If a field is not present in the text, set it to null.
- All monetary values should be plain numbers (no currency symbols, no commas).

RAW STATEMENT TEXT:
\"\"\"
{raw_text}
\"\"\"
"""

_HEADER_FALLBACK = {
    "cardholder_name": None,
    "statement_period": None,
    "total_outstanding": None,
    "minimum_due": None,
    "due_date": None,
    "credit_limit": None,
    "available_limit": None,
    "reward_points": None,
}


def extract_header(raw_text: str) -> dict:
    """Extract statement header fields from raw PDF text via Groq."""
    prompt = HEADER_PROMPT.format(raw_text=raw_text[:20_000])

    try:
        raw_response = call_groq(prompt, max_tokens=1024, label="Extractor")
        cleaned = strip_markdown_json(raw_response)
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"  [Extractor] ERROR: Failed to parse header JSON — {e}")
        return dict(_HEADER_FALLBACK)


# ---------------------------------------------------------------------------
# Transaction Extraction
# ---------------------------------------------------------------------------

TRANSACTION_PROMPT = """You are an expert credit card statement parser.

Given the raw text of a credit card statement below, extract EVERY transaction and return them as a valid JSON array.

Each transaction object must have exactly these fields:
- date         (string, e.g. "03 Jan 2024")
- description  (string — full original description from statement)
- merchant     (string — cleaned, human-readable merchant name; remove order numbers, codes, extra symbols)
- amount       (number — always positive; do NOT include currency symbols or commas)
- type         (string — "debit" if money was spent/charged, "credit" if money was refunded/paid back)

Rules:
- Return ONLY a JSON array. No explanation, no markdown fences.
- Include ALL transactions: purchases, refunds, payments, fees, interest, EMIs — everything.
- Do NOT skip any transaction.
- If the date is ambiguous, use the most logical interpretation for the statement period.
- amount must always be a positive number regardless of debit or credit.

RAW STATEMENT TEXT:
\"\"\"
{raw_text}
\"\"\"
"""


def extract_transactions(raw_text: str) -> list:
    """Extract every transaction from the raw statement text via Groq."""
    prompt = TRANSACTION_PROMPT.format(raw_text=raw_text[:30_000])

    try:
        raw_response = call_groq(prompt, max_tokens=8192, label="Extractor")
        cleaned = strip_markdown_json(raw_response)
        transactions = json.loads(cleaned)
        if not isinstance(transactions, list):
            print("  [Extractor] Warning: Expected a list, got something else. Wrapping.")
            transactions = [transactions] if isinstance(transactions, dict) else []
        return transactions
    except json.JSONDecodeError as e:
        print(f"  [Extractor] ERROR: Failed to parse transaction JSON — {e}")
        return []
