import json
from pathlib import Path

class JSONChunker:
    def __init__(self, outputs_dir="outputs"):
        self.outputs_dir = Path(outputs_dir)

    def load_all_data(self):
        chunks = []
        
        # 1. Process Raw Statement JSONs
        for json_file in self.outputs_dir.glob("*.json"):
            if json_file.name.startswith("insights_"):
                continue
                
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    chunks.extend(self._chunk_statement(data))
            except Exception as e:
                print(f"Error chunking {json_file.name}: {e}")

        # 2. Process Insights JSONs
        for json_file in self.outputs_dir.glob("insights_*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    chunks.extend(self._chunk_insights(data))
            except Exception as e:
                print(f"Error chunking {json_file.name}: {e}")

        return [c for c in chunks if c.strip()]

    def _chunk_statement(self, data):
        sc = []
        name = data.get('cardholder_name', 'The cardholder')
        period = data.get('statement_period', 'Unknown period')
        
        # Header chunks
        sc.append(f"Statement for {name} covering {period}.")
        sc.append(f"Total outstanding amount for {name} is Rs.{data.get('total_outstanding')}.")
        sc.append(f"Credit limit for {name} is Rs.{data.get('credit_limit')}.")
        sc.append(f"Minimum due for the period is Rs.{data.get('minimum_due')} with due date {data.get('due_date')}.")
        if data.get('reward_points') is not None:
            sc.append(f"Reward points for {name} are {data.get('reward_points')}.")
        if data.get('available_limit') is not None:
            sc.append(f"Available credit limit for {name} is Rs.{data.get('available_limit')}.")
        
        # Transaction chunks
        for t in data.get('transactions', []):
            date = t.get('date', 'Unknown date')
            merchant = t.get('merchant', 'Unknown merchant')
            amount = t.get('amount', 0)
            category = t.get('category', 'Uncategorized')
            t_type = t.get('type', 'transaction')
            
            chunk = f"On {date}, {name} spent Rs.{amount} at {merchant} ({category}). This was a {t_type} transaction."
            if t.get('is_emi'):
                chunk += " This was an EMI payment."
            if t.get('is_interest'):
                chunk += " This was an interest charge."
            if t.get('is_fee'):
                chunk += " This was a fee."
            sc.append(chunk)
            
        return sc

    def _chunk_insights(self, data):
        ic = []
        name = data.get('cardholder_name', 'The cardholder')
        period = data.get('statement_period', 'the statement period')
        
        ic.append(f"Total spend for {name} during {period} was Rs.{data.get('total_spend')}.")
        ic.append(f"Net spend after refunds for {name} was Rs.{data.get('net_spend')}.")
        ic.append(f"Credit utilization for {name} is {data.get('credit_utilization_percent')}% which is considered {data.get('utilization_status')}.")
        
        # Category breakdown
        for cat, amt in data.get('category_breakdown', {}).items():
            ic.append(f"In the {cat} category, {name} spent a total of Rs.{amt} during {period}.")
            
        # Fees and interest
        ic.append(f"Total interest paid by {name} was Rs.{data.get('interest_paid')}.")
        ic.append(f"Total late fees paid by {name} was Rs.{data.get('late_fees_paid')}.")
        ic.append(f"Total other charges (like GST or overlimit fees) for {name} were Rs.{data.get('other_fees_paid')}.")
        ic.append(f"Total GST paid by {name} was Rs.{data.get('gst_paid')}.")
        
        # EMI
        ic.append(f"There were {data.get('emi_count')} EMI transactions for {name} totalling Rs.{data.get('emi_total')}.")
        
        # Top Merchants
        top_merchants = data.get('top_5_merchants', [])
        if top_merchants:
            merchant_list = ", ".join([f"{m['merchant']} (amounting to Rs.{m['amount']})" for m in top_merchants])
            ic.append(f"Financial summary highlight: The top 5 merchants (highest spending) for {name} during the period {period} were {merchant_list}.")
        
        # Risk
        for risk_day in data.get('high_risk_days', []):
            ic.append(f"High risk spending pattern detected for {name} on {risk_day['date']}: Rs.{risk_day['amount']} spent in a single day.")
            
        return ic
