from __future__ import annotations


def compact_number(value: float | int) -> str:
    value = float(value or 0)
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def currency_brl(value: float | int) -> str:
    return f"R$ {compact_number(value)}"


def percent(value: float | int) -> str:
    return f"{float(value or 0):.1f}%"
