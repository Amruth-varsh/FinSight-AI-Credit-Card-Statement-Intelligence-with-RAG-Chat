import json
import os
from collections import Counter, defaultdict
from datetime import datetime

class StatementInsightsCalculator:
    def __init__(self, current_statement, mapping_all_statements=None):
        """
        current_statement: dict of the statement being analyzed
        mapping_all_statements: list of all statement dicts for trend analysis
        """
        self.statement = current_statement
        self.transactions = current_statement.get('transactions', [])
        self.all_statements = mapping_all_statements or [current_statement]
        
        # Sort all statements by period if possible for trend analysis
        # (Assuming statement_period might be null, use date of first transaction as proxy if needed)
        
    def calculate_spending(self):
        # Total spend this month (sum of all debit transactions, excluding fees/interest)
        total_spend = sum(
            t.get('amount', 0) for t in self.transactions 
            if t.get('type') == 'debit' and not t.get('is_fee') and not t.get('is_interest')
        )

        # Net spend (Total spend - Refunds)
        refunds_total = sum(t.get('amount', 0) for t in self.transactions if t.get('is_refund'))
        net_spend = total_spend - refunds_total
        
        # Category-wise spend
        category_spend = defaultdict(float)
        for t in self.transactions:
            if t.get('type') == 'debit' and not t.get('is_fee') and not t.get('is_interest'):
                cat = t.get('category') or 'Uncategorized'
                category_spend[cat] += t.get('amount', 0)
        
        sorted_category_spend = dict(sorted(category_spend.items(), key=lambda x: x[1], reverse=True))
        
        # Top 5 merchants
        merchant_spend = defaultdict(float)
        for t in self.transactions:
            if t.get('type') == 'debit':
                merchant = t.get('merchant') or 'Unknown'
                merchant_spend[merchant] += t.get('amount', 0)
        
        top_5_merchants = [
            {"merchant": m, "amount": round(a, 2)}
            for m, a in sorted(merchant_spend.items(), key=lambda x: x[1], reverse=True)[:5]
        ]
        
        # Recurring subscriptions 
        # Heuristic: merchants that appear more than once, same amount, but on DIFFERENT days (to avoid accidental duplicates)
        merchant_amount_dates = defaultdict(set)
        for t in self.transactions:
            if t.get('type') == 'debit':
                merchant = t.get('merchant')
                amount = t.get('amount')
                date = t.get('date')
                if merchant and amount and date:
                    merchant_amount_dates[(merchant, amount)].add(date)
        
        recurring = []
        for (merchant, amount), dates in merchant_amount_dates.items():
            if len(dates) > 1:
                recurring.append({
                    "merchant": merchant,
                    "amount": round(amount, 2),
                    "occurrences": len(dates)
                })
                    
        return {
            "total_spend": round(total_spend, 2),
            "net_spend": round(net_spend, 2),
            "category_breakdown": {k: round(v, 2) for k, v in sorted_category_spend.items()},
            "top_5_merchants": top_5_merchants,
            "recurring_subscriptions": recurring
        }

    def calculate_charges(self):
        interest_paid = sum(t.get('amount', 0) for t in self.transactions if t.get('is_interest'))
        
        # Distinguish Late Fees from Other Fees (GST, Overlimit, etc.)
        late_fees_paid = 0
        other_fees_paid = 0
        for t in self.transactions:
            if t.get('is_fee'):
                desc = (t.get('description') or '').upper()
                if 'LATE' in desc:
                    late_fees_paid += t.get('amount', 0)
                else:
                    other_fees_paid += t.get('amount', 0)
                    
        gst_paid = sum(t.get('gst_amount', 0) or 0 for t in self.transactions)
        refunds_received = sum(t.get('amount', 0) for t in self.transactions if t.get('is_refund'))
        
        return {
            "interest_paid": round(interest_paid, 2),
            "late_fees_paid": round(late_fees_paid, 2),
            "other_fees_paid": round(other_fees_paid, 2),
            "gst_paid": round(gst_paid, 2),
            "refunds_received": round(refunds_received, 2)
        }

    def calculate_emi(self):
        # Improved EMI detection: ignore transactions with 0 amount (conversions)
        emi_txns = [t for t in self.transactions if t.get('is_emi') and t.get('amount', 0) > 0]
        emi_count = len(emi_txns)
        emi_total = sum(t.get('amount', 0) for t in emi_txns)
        
        emi_list = [
            {"merchant": t.get('merchant', 'Unknown'), "amount": round(t.get('amount', 0), 2)}
            for t in emi_txns
        ]
        
        return {
            "emi_count": emi_count,
            "emi_total": round(emi_total, 2),
            "emi_transactions": emi_list
        }

    def calculate_credit(self):
        total_outstanding = self.statement.get('total_outstanding', 0) or 0
        credit_limit = self.statement.get('credit_limit', 0) or 1
        
        util_ratio = (total_outstanding / credit_limit) * 100
        
        status = "Low"
        if util_ratio > 60:
            status = "High"
        elif util_ratio >= 30:
            status = "Medium"
            
        return {
            "credit_utilization_percent": round(util_ratio, 2),
            "utilization_status": status
        }

    def calculate_risk(self):
        credit_limit = self.statement.get('credit_limit', 0) or 1
        risk_threshold = 0.20 * credit_limit
        
        daily_spend = defaultdict(float)
        for t in self.transactions:
            if t.get('type') == 'debit':
                date = t.get('date') or 'Unknown'
                daily_spend[date] += t.get('amount', 0)
        
        high_risk_days = [
            {"date": d, "amount": round(a, 2)}
            for d, a in daily_spend.items() if a > risk_threshold
        ]
        
        intl_keywords = ['$', '€', '£', '¥', 'USD', 'EUR', 'GBP', 'JPY', 'AED', 'SAR', 'SINGAPORE', 'USA', 'DUBAI', 'FCY']
        intl_txns = []
        for t in self.transactions:
            desc = (t.get('description') or '').upper()
            if any(k in desc for k in intl_keywords):
                intl_txns.append({
                    "date": t.get('date'),
                    "merchant": t.get('merchant'),
                    "amount": t.get('amount'),
                    "description": t.get('description')
                })
        
        late_fee_desc_warning = any(t.get('is_fee') and 'LATE' in (t.get('description') or '').upper() for t in self.transactions)
        
        return {
            "high_risk_days": high_risk_days,
            "international_transactions": intl_txns,
            "late_fee_warning": late_fee_desc_warning
        }

    def calculate_trends(self):
        if len(self.all_statements) < 2:
            return {"month_over_month": {}}
            
        current_name = self.statement.get('source_file')
        current_holder = self.statement.get('cardholder_name')
        
        # Only compare statements for the SAME cardholder
        peer_statements = [s for s in self.all_statements if s.get('cardholder_name') == current_holder]
        
        if len(peer_statements) < 2:
            return {"month_over_month": {}}

        try:
            # Find index in filtered peer statements
            peer_idx = -1
            for i, s in enumerate(peer_statements):
                if s.get('source_file') == current_name:
                    peer_idx = i
                    break
            
            if peer_idx > 0:
                prev_stmt = peer_statements[peer_idx - 1]
                
                prev_calc = StatementInsightsCalculator(prev_stmt)
                prev_spending = prev_calc.calculate_spending()
                curr_spending = self.calculate_spending()
                
                total_change_pct = 0
                if prev_spending['total_spend'] > 0:
                    total_change_pct = ((curr_spending['total_spend'] - prev_spending['total_spend']) / prev_spending['total_spend']) * 100
                
                cat_trends = {}
                all_cats = set(curr_spending['category_breakdown'].keys()) | set(prev_spending['category_breakdown'].keys())
                for cat in all_cats:
                    curr_val = curr_spending['category_breakdown'].get(cat, 0)
                    prev_val = prev_spending['category_breakdown'].get(cat, 0)
                    change = curr_val - prev_val
                    pct = 0
                    if prev_val > 0:
                        pct = (change / prev_val) * 100
                    cat_trends[cat] = {
                        "change_amount": round(change, 2),
                        "change_percent": round(pct, 2)
                    }
                
                return {
                    "month_over_month": {
                        "previous_statement": prev_stmt.get('source_file'),
                        "total_spend_change_percent": round(total_change_pct, 2),
                        "category_trends": cat_trends
                    }
                }
        except Exception:
            pass
            
        return {"month_over_month": {}}

    def get_all_insights(self):
        period = self.statement.get('statement_period')
        if not period and self.transactions:
            dates = [t.get('date') for t in self.transactions if t.get('date')]
            if dates:
                # Basic range if we can't parse perfectly
                period = f"{min(dates)} to {max(dates)}"

        res = {
            "statement_period": period or "Unknown",
            "cardholder_name": self.statement.get('cardholder_name') or "Unknown",
        }
        res.update(self.calculate_spending())
        res.update(self.calculate_charges())
        res.update(self.calculate_emi())
        res.update(self.calculate_credit())
        res.update(self.calculate_risk())
        res.update(self.calculate_trends())
        return res
