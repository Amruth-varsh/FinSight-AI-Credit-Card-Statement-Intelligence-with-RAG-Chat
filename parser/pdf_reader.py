"""
pdf_reader.py — Reads a PDF file and returns combined raw text from all pages.
"""

import pdfplumber
from pathlib import Path


def read_pdf(pdf_path: str) -> str:
    """
    Reads a PDF file and extracts text from all pages, combining them into
    a single string.

    Args:
        pdf_path: Absolute or relative path to the PDF file.

    Returns:
        A single string containing the combined text of all pages.
    """
    pdf_path = Path(pdf_path)
    print(f"  [PDF Reader] Opening: {pdf_path.name}")

    all_text = []

    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        print(f"  [PDF Reader] Total pages found: {total_pages}")

        for i, page in enumerate(pdf.pages, start=1):
            print(f"  [PDF Reader] Extracting text from page {i}/{total_pages} ...")
            page_text = page.extract_text()
            if page_text:
                all_text.append(page_text)
            else:
                print(f"  [PDF Reader] Warning: Page {i} returned no text (may be image-based).")

    combined_text = "\n\n".join(all_text)
    print(f"  [PDF Reader] Done. Extracted {len(combined_text)} characters total.")
    return combined_text
