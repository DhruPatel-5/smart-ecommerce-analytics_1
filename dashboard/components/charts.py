from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLORWAY = ["#38bdf8", "#a78bfa", "#34d399", "#f59e0b", "#fb7185", "#22d3ee"]


def apply_enterprise_theme(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(4,10,24,0.35)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#dbeafe"},
        colorway=COLORWAY,
        margin={"l": 20, "r": 20, "t": 28, "b": 24},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        hoverlabel={"bgcolor": "#0f172a", "font_size": 13, "bordercolor": "rgba(148,163,184,.3)"},
        xaxis={"gridcolor": "rgba(148,163,184,.12)", "zerolinecolor": "rgba(148,163,184,.18)"},
        yaxis={"gridcolor": "rgba(148,163,184,.12)", "zerolinecolor": "rgba(148,163,184,.18)"},
    )
    return fig


def revenue_trend_chart(monthly: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["revenue"],
            mode="lines+markers",
            name="Revenue",
            line={"width": 4, "color": "#38bdf8", "shape": "spline"},
            fill="tozeroy",
            fillcolor="rgba(56,189,248,.16)",
        )
    )
    fig.add_trace(
        go.Bar(
            x=monthly["month"],
            y=monthly["orders"],
            name="Orders",
            yaxis="y2",
            marker={"color": "rgba(167,139,250,.38)", "line": {"width": 0}},
        )
    )
    fig.update_layout(
        yaxis_title="Revenue",
        yaxis2={"overlaying": "y", "side": "right", "showgrid": False, "title": "Orders"},
        bargap=0.35,
    )
    return apply_enterprise_theme(fig)


def category_bar_chart(category: pd.DataFrame) -> go.Figure:
    fig = px.bar(
        category.sort_values("revenue"),
        x="revenue",
        y="product_category_name",
        orientation="h",
        color="revenue",
        color_continuous_scale=["#1e293b", "#38bdf8", "#a78bfa"],
    )
    fig.update_traces(marker_line_width=0, hovertemplate="%{y}<br>Revenue: R$ %{x:,.0f}<extra></extra>")
    fig.update_layout(coloraxis_showscale=False, xaxis_title=None, yaxis_title=None)
    return apply_enterprise_theme(fig)


def state_revenue_chart(states: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        states,
        x="orders",
        y="revenue",
        size="revenue",
        color="customer_state",
        text="customer_state",
        size_max=42,
    )
    fig.update_traces(textposition="top center", marker={"opacity": 0.84, "line": {"color": "white", "width": 1}})
    fig.update_layout(xaxis_title="Orders", yaxis_title="Revenue")
    return apply_enterprise_theme(fig)


def forecast_chart(history: pd.DataFrame, forecast: pd.DataFrame, target: str) -> go.Figure:
    actual = history.rename(columns={"month": "ds", target: "y"})
    cutoff = actual["ds"].max() if not actual.empty else None
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=actual["ds"],
            y=actual["y"],
            mode="lines+markers",
            name="Actual",
            line={"color": "#38bdf8", "width": 3, "shape": "spline"},
        )
    )
    if not forecast.empty:
        future = forecast[forecast["ds"] >= cutoff] if cutoff is not None else forecast
        fig.add_trace(
            go.Scatter(
                x=future["ds"],
                y=future["yhat_upper"],
                mode="lines",
                line={"width": 0},
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=future["ds"],
                y=future["yhat_lower"],
                mode="lines",
                fill="tonexty",
                fillcolor="rgba(167,139,250,.18)",
                line={"width": 0},
                name="Confidence interval",
                hoverinfo="skip",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=future["ds"],
                y=future["yhat"],
                mode="lines",
                name="Forecast",
                line={"color": "#a78bfa", "width": 4, "dash": "dot", "shape": "spline"},
            )
        )
    fig.update_layout(yaxis_title=target.replace("_", " ").title(), xaxis_title=None)
    return apply_enterprise_theme(fig)


def segmentation_scatter(segments: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        segments,
        x="x",
        y="y",
        color="segment",
        size="total_spend",
        hover_data=["total_spend", "orders", "avg_order_value", "avg_review"],
        size_max=24,
    )
    fig.update_layout(xaxis_title="PCA 1", yaxis_title="PCA 2")
    return apply_enterprise_theme(fig)


def anomaly_chart(anomalies: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=anomalies["order_purchase_timestamp"],
            y=anomalies["revenue"],
            mode="lines",
            name="Daily revenue",
            line={"color": "#38bdf8", "width": 2, "shape": "spline"},
        )
    )
    flagged = anomalies[anomalies["is_anomaly"]]
    fig.add_trace(
        go.Scatter(
            x=flagged["order_purchase_timestamp"],
            y=flagged["revenue"],
            mode="markers",
            name="Anomaly",
            marker={"color": "#fb7185", "size": 11, "symbol": "diamond", "line": {"color": "white", "width": 1}},
        )
    )
    fig.update_layout(yaxis_title="Revenue", xaxis_title=None)
    return apply_enterprise_theme(fig)


def sales_revenue_area_chart(monthly: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["revenue"],
            mode="lines+markers",
            name="Revenue",
            line={"color": "#38bdf8", "width": 4, "shape": "spline"},
            marker={"size": 8, "color": "#a78bfa", "line": {"color": "white", "width": 1}},
            fill="tozeroy",
            fillcolor="rgba(56,189,248,.18)",
            hovertemplate="%{x|%b %Y}<br>Revenue: R$ %{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["revenue"].rolling(3, min_periods=1).mean(),
            mode="lines",
            name="3-month trend",
            line={"color": "#34d399", "width": 2, "dash": "dot", "shape": "spline"},
            hovertemplate="%{x|%b %Y}<br>Trend: R$ %{y:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(yaxis_title="Revenue", xaxis_title=None)
    return apply_enterprise_theme(fig)


def daily_orders_chart(daily: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=daily["date"],
            y=daily["orders"],
            name="Daily orders",
            marker={"color": "rgba(167,139,250,.42)", "line": {"width": 0}},
            hovertemplate="%{x|%d %b %Y}<br>Orders: %{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=daily["date"],
            y=daily["rolling_orders"],
            mode="lines",
            name="7-day average",
            line={"color": "#38bdf8", "width": 3, "shape": "spline"},
            hovertemplate="%{x|%d %b %Y}<br>7-day avg: %{y:,.1f}<extra></extra>",
        )
    )
    fig.update_layout(yaxis_title="Orders", xaxis_title=None, bargap=0.12)
    return apply_enterprise_theme(fig)


def category_performance_chart(category: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    ordered = category.sort_values("revenue")
    fig.add_trace(
        go.Bar(
            x=ordered["revenue"],
            y=ordered["product_category_name"],
            orientation="h",
            name="Revenue",
            marker={
                "color": ordered["revenue"],
                "colorscale": [[0, "#1e293b"], [0.55, "#38bdf8"], [1, "#a78bfa"]],
                "line": {"width": 0},
            },
            customdata=ordered[["orders", "share"]],
            hovertemplate="%{y}<br>Revenue: R$ %{x:,.0f}<br>Orders: %{customdata[0]:,.0f}<br>Share: %{customdata[1]:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(xaxis_title=None, yaxis_title=None)
    return apply_enterprise_theme(fig)


def revenue_heatmap_chart(heatmap: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=go.Heatmap(
            z=heatmap.values,
            x=[f"{int(hour):02d}:00" for hour in heatmap.columns],
            y=heatmap.index,
            colorscale=[[0, "#0f172a"], [0.45, "#0ea5e9"], [1, "#a78bfa"]],
            hovertemplate="%{y} %{x}<br>Revenue: R$ %{z:,.0f}<extra></extra>",
            colorbar={"title": "Revenue", "thickness": 12},
        )
    )
    fig.update_layout(xaxis_title="Hour of day", yaxis_title=None)
    return apply_enterprise_theme(fig)


def order_status_stacked_chart(status: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=status["order_status"],
            y=status["orders"],
            name="Orders",
            marker={"color": "#38bdf8"},
            hovertemplate="%{x}<br>Orders: %{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=status["order_status"],
            y=status["revenue"],
            name="Revenue",
            yaxis="y2",
            marker={"color": "rgba(167,139,250,.55)"},
            hovertemplate="%{x}<br>Revenue: R$ %{y:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(
        yaxis_title="Orders",
        yaxis2={"overlaying": "y", "side": "right", "showgrid": False, "title": "Revenue"},
        bargap=0.28,
    )
    return apply_enterprise_theme(fig)


def payment_method_donut(payment_mix: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=payment_mix["payment_type"],
                values=payment_mix["revenue"],
                hole=0.62,
                marker={"colors": COLORWAY, "line": {"color": "rgba(255,255,255,.18)", "width": 1}},
                textinfo="label+percent",
                hovertemplate="%{label}<br>Revenue: R$ %{value:,.0f}<extra></extra>",
            )
        ]
    )
    fig.update_layout(showlegend=False, annotations=[{"text": "Payment<br>Mix", "showarrow": False, "font": {"size": 16}}])
    return apply_enterprise_theme(fig)


def revenue_anomaly_indicator_chart(anomalies: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=anomalies["date"],
            y=anomalies["revenue"],
            mode="lines",
            name="Revenue",
            line={"color": "#38bdf8", "width": 2, "shape": "spline"},
            hovertemplate="%{x|%d %b %Y}<br>Revenue: R$ %{y:,.0f}<extra></extra>",
        )
    )
    flagged = anomalies[anomalies["is_anomaly"]]
    fig.add_trace(
        go.Scatter(
            x=flagged["date"],
            y=flagged["revenue"],
            mode="markers",
            name="Revenue anomaly",
            marker={"size": 12, "color": "#fb7185", "symbol": "diamond", "line": {"color": "white", "width": 1}},
            customdata=flagged[["anomaly_direction", "anomaly_score"]],
            hovertemplate="%{x|%d %b %Y}<br>%{customdata[0]}<br>Revenue: R$ %{y:,.0f}<br>Score: %{customdata[1]:.1f}<extra></extra>",
        )
    )
    fig.update_layout(yaxis_title="Revenue", xaxis_title=None)
    return apply_enterprise_theme(fig)
