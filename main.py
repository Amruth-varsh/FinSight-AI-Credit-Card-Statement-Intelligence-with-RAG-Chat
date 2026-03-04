"""
main.py — Entry point for the Credit Card Statement Intelligence system.

Processes all PDF files in the `data/` folder:
1. Reads raw text from each PDF
2. Extracts header info (cardholder name, limits, due dates, etc.)
3. Extracts all transactions
4. Classifies each transaction (category, flags, GST)
5. Combines everything into a structured JSON and saves to `outputs/`
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

from parser.pdf_reader import read_pdf
from parser.extractor import extract_header, extract_transactions
from parser.categorizer import classify_transactions

# Load .env (GROQ_API_KEY)
load_dotenv()

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

# Ensure output directory exists
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def process_statement(pdf_path: Path) -> dict:
    """
    Full pipeline for a single PDF statement.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        Combined result dict ready for JSON serialisation.
    """
    print(f"\n{'='*60}")
    print(f"  Processing: {pdf_path.name}")
    print(f"{'='*60}")

    # Step 1: Read raw text
    print("\n[Step 1] Reading PDF ...")
    raw_text = read_pdf(pdf_path)

    if not raw_text.strip():
        print(f"  WARNING: No text extracted from {pdf_path.name}. Skipping.")
        return {}

    # Step 2: Extract header
    print("\n[Step 2] Extracting header information ...")
    header = extract_header(raw_text)

    # Step 3: Extract transactions
    print("\n[Step 3] Extracting transactions ...")
    transactions = extract_transactions(raw_text)

    # Step 4: Classify transactions
    print("\n[Step 4] Classifying transactions ...")
    classified_transactions = classify_transactions(transactions)

    # Step 5: Combine into final output
    print("\n[Step 5] Combining results ...")
    output = {
        "source_file": pdf_path.name,
        "cardholder_name": header.get("cardholder_name"),
        "statement_period": header.get("statement_period"),
        "total_outstanding": header.get("total_outstanding"),
        "minimum_due": header.get("minimum_due"),
        "due_date": header.get("due_date"),
        "credit_limit": header.get("credit_limit"),
        "available_limit": header.get("available_limit"),
        "reward_points": header.get("reward_points"),
        "transactions": classified_transactions,
    }

    print(f"\n  Summary for {pdf_path.name}:")
    print(f"    Cardholder  : {output['cardholder_name']}")
    print(f"    Period      : {output['statement_period']}")
    print(f"    Outstanding : {output['total_outstanding']}")
    print(f"    Transactions: {len(classified_transactions)}")

    return output


def save_output(output: dict, pdf_path: Path) -> Path:
    """
    Saves the combined output dict as a JSON file in the outputs/ directory.

    Args:
        output: The combined result dict.
        pdf_path: Original PDF path (used to derive output filename).

    Returns:
        Path to the saved JSON file.
    """
    output_filename = pdf_path.stem + ".json"
    output_path = OUTPUT_DIR / output_filename

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n  [Saved] Output written to: {output_path}")
    return output_path


def main():
    print("\n" + "="*60)
    print("  Credit Card Statement Intelligence — Parsing Engine")
    print("="*60)

    # Find all PDF files in data/
    pdf_files = sorted(DATA_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"\n  No PDF files found in '{DATA_DIR}'.")
        print("  Please place your credit card statement PDFs in the data/ folder and re-run.")
        return

    print(f"\n  Found {len(pdf_files)} PDF file(s) to process:")
    for pdf in pdf_files:
        print(f"    - {pdf.name}")

    results_summary = []

    for idx, pdf_path in enumerate(pdf_files, start=1):
        print(f"\n\n[{idx}/{len(pdf_files)}] Starting: {pdf_path.name}")
        try:
            output = process_statement(pdf_path)
            if output:
                saved_path = save_output(output, pdf_path)
                results_summary.append({
                    "file": pdf_path.name,
                    "status": "success",
                    "output": str(saved_path),
                    "transactions": len(output.get("transactions", [])),
                })
            else:
                results_summary.append({
                    "file": pdf_path.name,
                    "status": "skipped (no text extracted)",
                    "output": None,
                    "transactions": 0,
                })
        except Exception as e:
            print(f"\n  ERROR processing {pdf_path.name}: {e}")
            results_summary.append({
                "file": pdf_path.name,
                "status": f"error: {e}",
                "output": None,
                "transactions": 0,
            })

    # Final summary
    print("\n\n" + "="*60)
    print("  PROCESSING COMPLETE — Summary")
    print("="*60)
    for r in results_summary:
        status_icon = "✓" if r["status"] == "success" else "✗"
        print(f"  {status_icon} {r['file']}")
        print(f"      Status       : {r['status']}")
        if r["output"]:
            print(f"      Output file  : {r['output']}")
        print(f"      Transactions : {r['transactions']}")

    print("\n  All done! Check the outputs/ folder for your JSON files.")

    # Trigger Part 2: Insights Engine
    print("\n" + "="*60)
    print("  Triggering Part 2: Insights Engine ...")
    print("="*60)
    from run_insights import run_insights
    run_insights()


if __name__ == "__main__":
    main()
