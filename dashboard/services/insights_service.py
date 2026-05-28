from __future__ import annotations

import pandas as pd

from dashboard.services.anomaly_service import anomaly_alerts, detect_business_anomalies
from dashboard.services.metrics_service import category_revenue, monthly_business_metrics


def generate_business_insights(data: pd.DataFrame) -> list[dict[str, str]]:
    insights: list[dict[str, str]] = []
    monthly = monthly_business_metrics(data)
    if len(monthly) >= 2:
        latest = monthly.iloc[-1]
        previous = monthly.iloc[-2]
        revenue_growth = _growth(latest["revenue"], previous["revenue"])
        order_growth = _growth(latest["orders"], previous["orders"])
        insights.append(
            {
                "title": "Revenue Momentum",
                "body": f"Monthly revenue changed {revenue_growth:.1f}% while order volume moved {order_growth:.1f}%.",
                "recommendation": "Use this signal to tune inventory allocation and paid acquisition pacing for the next cycle.",
                "severity": "success" if revenue_growth >= 0 else "warning",
            }
        )

    categories = category_revenue(data, limit=2)
    if not categories.empty:
        top = categories.iloc[0]
        insights.append(
            {
                "title": "Category Concentration",
                "body": f"{top['product_category_name']} is the leading category with R$ {top['revenue']:,.0f} in attributed revenue.",
                "recommendation": "Protect supply and delivery reliability for the category driving the most commercial leverage.",
                "severity": "info",
            }
        )

    anomalies = anomaly_alerts(detect_business_anomalies(data), limit=1)
    if anomalies:
        alert = anomalies[0]
        insights.append({**alert, "severity": "critical"})

    review_score = data["review_score"].replace(0, pd.NA).dropna().mean()
    delivery_days = data["delivery_days"].dropna().mean()
    if pd.notna(review_score):
        insights.append(
            {
                "title": "Experience Quality",
                "body": f"Average review score is {review_score:.2f}/5 with mean delivery time of {delivery_days:.1f} days.",
                "recommendation": "Prioritize late-delivery cohorts and low-rating categories to improve repeat purchase probability.",
                "severity": "success" if review_score >= 4 else "warning",
            }
        )
    return insights


def _growth(current: float, previous: float) -> float:
    if previous == 0:
        return 0.0
    return ((current - previous) / previous) * 100
