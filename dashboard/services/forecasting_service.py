from __future__ import annotations

import pandas as pd
import streamlit as st

try:
    from prophet import Prophet
except Exception:  # pragma: no cover - optional dependency guard for first app boot
    Prophet = None

from dashboard.services.metrics_service import monthly_business_metrics


@st.cache_data(ttl=3600, show_spinner="Training revenue and order forecasts...")
def build_forecast(data: pd.DataFrame, target: str = "revenue", periods: int = 90) -> pd.DataFrame:
    monthly = monthly_business_metrics(data)
    source = monthly[["month", target]].rename(columns={"month": "ds", target: "y"})
    source = source[source["y"] > 0]

    if len(source) < 3:
        return pd.DataFrame(columns=["ds", "yhat", "yhat_lower", "yhat_upper"])

    if Prophet is None:
        return _fallback_forecast(source, periods)

    model = Prophet(
        interval_width=0.9,
        changepoint_prior_scale=0.08,
        seasonality_mode="multiplicative",
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False,
    )
    model.fit(source)
    future = model.make_future_dataframe(periods=periods, freq="D")
    forecast = model.predict(future)
    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]]


def _fallback_forecast(source: pd.DataFrame, periods: int) -> pd.DataFrame:
    daily = source.set_index("ds").resample("D").interpolate("linear").reset_index()
    trend = daily["y"].rolling(14, min_periods=1).mean()
    future_dates = pd.date_range(daily["ds"].max() + pd.Timedelta(days=1), periods=periods, freq="D")
    growth = daily["y"].pct_change().replace([float("inf"), -float("inf")], 0).fillna(0).tail(6).mean()
    last_value = float(trend.iloc[-1])
    future_values = [max(last_value * ((1 + growth) ** i), 0) for i in range(1, periods + 1)]
    future = pd.DataFrame({"ds": future_dates, "yhat": future_values})
    future["yhat_lower"] = future["yhat"] * 0.85
    future["yhat_upper"] = future["yhat"] * 1.15
    history = daily.rename(columns={"y": "yhat"})
    history["yhat_lower"] = history["yhat"]
    history["yhat_upper"] = history["yhat"]
    return pd.concat([history[["ds", "yhat", "yhat_lower", "yhat_upper"]], future], ignore_index=True)


def forecast_summary(forecast: pd.DataFrame, horizon_days: int) -> dict[str, float]:
    if forecast.empty:
        return {"forecast_total": 0.0, "daily_average": 0.0, "confidence_width": 0.0}
    future = forecast.tail(horizon_days)
    return {
        "forecast_total": float(future["yhat"].clip(lower=0).sum()),
        "daily_average": float(future["yhat"].clip(lower=0).mean()),
        "confidence_width": float((future["yhat_upper"] - future["yhat_lower"]).mean()),
    }
