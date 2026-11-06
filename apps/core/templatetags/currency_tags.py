from decimal import Decimal
from typing import Any

from django import template

register = template.Library()


def format_south_asian_number(val: int) -> str:
    """Format an integer using the South Asian numbering system (e.g. 45,00,000)."""
    s = str(abs(val))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        remaining = s[:-3]
        groups = []
        while len(remaining) > 2:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            groups.insert(0, remaining)
        formatted = ",".join(groups) + "," + last3

    return f"-{formatted}" if val < 0 else formatted


@register.filter(name="bdt")
def bdt(value: Any, show_symbol: bool = True) -> str:
    """Format a price in Bangladeshi Taka (BDT) with South Asian grouping.

    Examples:
        4500000 -> "৳ 45,00,000"
        None -> "Call for price"
        0 -> "Call for price"
    """
    if value is None or value == "":
        return "Call for price"
    try:
        if isinstance(value, str):
            val = int(round(float(value.replace(",", "").strip())))
        elif isinstance(value, (int, float, Decimal)):
            val = int(round(float(value)))
        else:
            return "Call for price"
    except (ValueError, TypeError):
        return "Call for price"

    if val <= 0:
        return "Call for price"

    formatted = format_south_asian_number(val)
    return f"৳ {formatted}" if show_symbol else formatted


@register.filter(name="bdt_num")
def bdt_num(value: Any) -> str:
    """Return South-Asian formatted number without the currency symbol."""
    return bdt(value, show_symbol=False)


@register.filter(name="format_km")
def format_km(value: Any) -> str:
    """Format mileage in km."""
    if value is None or value == "":
        return "0 km"
    try:
        val = int(value)
        return f"{val:,} km"
    except (ValueError, TypeError):
        return f"{value} km"
