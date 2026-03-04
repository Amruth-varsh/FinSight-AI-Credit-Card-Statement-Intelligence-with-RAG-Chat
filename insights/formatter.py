class InsightsFormatter:
    @staticmethod
    def format(insights):
        """
        Ensures the insights dictionary follows the exact required structure.
        Handles missing keys gracefully.
        """
        return {
            "statement_period": insights.get("statement_period", "Unknown"),
            "cardholder_name": insights.get("cardholder_name", "Unknown"),
            "total_spend": insights.get("total_spend", 0.0),
            "net_spend": insights.get("net_spend", 0.0),
            "category_breakdown": insights.get("category_breakdown", {}),
            "top_5_merchants": insights.get("top_5_merchants", []),
            "recurring_subscriptions": insights.get("recurring_subscriptions", []),
            "interest_paid": insights.get("interest_paid", 0.0),
            "late_fees_paid": insights.get("late_fees_paid", 0.0),
            "other_fees_paid": insights.get("other_fees_paid", 0.0),
            "gst_paid": insights.get("gst_paid", 0.0),
            "refunds_received": insights.get("refunds_received", 0.0),
            "emi_count": insights.get("emi_count", 0),
            "emi_total": insights.get("emi_total", 0.0),
            "emi_transactions": insights.get("emi_transactions", []),
            "credit_utilization_percent": insights.get("credit_utilization_percent", 0.0),
            "utilization_status": insights.get("utilization_status", "Unknown"),
            "high_risk_days": insights.get("high_risk_days", []),
            "international_transactions": insights.get("international_transactions", []),
            "month_over_month": insights.get("month_over_month", {})
        }
