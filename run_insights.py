import json
import os
import sys
from pathlib import Path
from insights.calculator import StatementInsightsCalculator
from insights.formatter import InsightsFormatter
from dotenv import load_dotenv

# Set encoding for Windows terminal to handle symbols like ₹
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        # Fallback for older python versions if needed
        pass

load_dotenv(override=True)

# Paths
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "outputs"

def run_insights():
    """
    Standalone script to run Part 2 (Insights Engine) on existing JSON files in outputs/
    """
    print("\n" + "="*60)
    print("  Credit Card Statement Intelligence — Insights Engine")
    print("="*60)

    if not OUTPUT_DIR.exists():
        print(f"Error: {OUTPUT_DIR} directory not found.")
        return

    # Find all original JSON files (ignore insights_ files)
    json_files = [
        f for f in OUTPUT_DIR.glob("*.json") 
        if not f.name.startswith("insights_")
    ]
    
    if not json_files:
        print("No processed statement JSONs found in outputs/.")
        return

    print(f"Found {len(json_files)} statement(s) to analyze.")

    # Load all statements for trend analysis
    all_statements = []
    for f in json_files:
        try:
            with open(f, 'r', encoding='utf-8') as jf:
                data = json.load(jf)
                data["source_file"] = f.name
                all_statements.append(data)
        except Exception as e:
            print(f"Error loading {f.name}: {e}")

    # Sort statements by name (as proxy for time if date parsing is complex)
    all_statements.sort(key=lambda x: x.get('source_file'))
    
    for stmt in all_statements:
        source_name = stmt["source_file"]
        print(f"\n>>> Generating insights for: {source_name}")
        
        # 1. Calculate
        calc = StatementInsightsCalculator(stmt, all_statements)
        raw_insights = calc.get_all_insights()
        
        # 2. Format
        formatted_insights = InsightsFormatter.format(raw_insights)
        
        # 3. Save Insights JSON
        insights_filename = f"insights_{source_name}"
        insights_path = OUTPUT_DIR / insights_filename
        with open(insights_path, 'w', encoding='utf-8') as f:
            json.dump(formatted_insights, f, indent=2, ensure_ascii=False)
        print(f"  [Saved] Insights JSON: {insights_path.name}")
        
        # 4. Print to terminal
        print("\n" + "-"*50)
        print(f"FINANCIAL SUMMARY: {formatted_insights['cardholder_name']} | {formatted_insights['statement_period']}")
        print("-"*50)
        print(f"Total Spend: ₹{formatted_insights['total_spend']}")
        print(f"Net Spend:   ₹{formatted_insights['net_spend']}")
        print(f"Utilization: {formatted_insights['credit_utilization_percent']}% ({formatted_insights['utilization_status']})")
        print("-" * 50)
        print("Top Merchants:")
        for m in formatted_insights['top_5_merchants']:
            print(f"  - {m['merchant']}: ₹{m['amount']}")
        print("-" * 50)

if __name__ == "__main__":
    run_insights()
