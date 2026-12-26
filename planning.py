"""Transparent planning rules for the chemical procurement teaching prototype."""

from math import ceil, floor, isfinite
from statistics import mean


def trend_forecast(values, days):
    """Least squares trend, limited to 20% of the recent mean."""
    if len(values) < 3 or days < 1 or any(not isfinite(v) or v < 0 for v in values):
        raise ValueError("Forecast needs at least 3 nonnegative observations.")
    n = len(values)
    center = (n - 1) / 2
    average = mean(values)
    slope = sum((i - center) * (v - average) for i, v in enumerate(values))
    slope /= sum((i - center) ** 2 for i in range(n))
    return [
        max(0, min(average * 1.2, max(average * 0.8, average + slope * (n + d - center))))
        for d in range(days)
    ]


def forecast_mae(values):
    """One day ahead error on up to seven observations after the first five."""
    errors = []
    for i in range(max(5, len(values) - 7), len(values)):
        predicted = trend_forecast(values[max(0, i - 14):i], 1)[0]
        errors.append(abs(predicted - values[i]))
    return mean(errors) if errors else None


def make_plan(sales, oil, *, lead, review, finished_stock, committed_production,
              raw_stock, inbound, safety, usage, capacity, raw_price,
              holding_cost, sensitivity, extra_days, emergency=False, delay_limit=3):
    horizon = lead + review
    recent = sales[-14:]
    daily = trend_forecast(recent, horizon)
    sales_total = sum(daily)
    production = max(0, sales_total - finished_stock, committed_production)
    raw_need = production * usage
    base = max(0, ceil(raw_need + safety - raw_stock - inbound))
    oil_forecast = trend_forecast(oil[-7:], 7)
    oil_change = (oil_forecast[-1] / oil[-1] - 1) if oil[-1] > 0 else 0
    estimated_gain = raw_price * oil_change * sensitivity
    estimated_holding = holding_cost * extra_days / 2
    delay_days = 0
    deferred = 0
    if not emergency and oil_change <= -0.02:
        candidate_delay = min(review, delay_limit)
        # Assume uniform consumption and exclude undated inbound from this
        # safety check. Recheck actual stock before placing the later order.
        cover_until_arrival = raw_need / horizon * (lead + candidate_delay)
        needed_now = max(0, ceil(cover_until_arrival + safety - raw_stock))
        deferred = max(0, base - needed_now)
        if deferred:
            delay_days = candidate_delay
    order_now = base - deferred
    room = max(0, floor(capacity - raw_stock - inbound - order_now))
    extra = 0
    if not emergency and oil_change >= 0.02 and estimated_gain > estimated_holding:
        target = ceil(raw_need + safety + raw_need / horizon * extra_days - raw_stock - inbound)
        extra = min(room, max(0, target - base))
    return {
        "horizon": horizon, "daily": daily, "sales_total": sales_total,
        "production": production, "raw_need": raw_need, "base": base,
        "extra": extra, "deferred": deferred, "delay_days": delay_days,
        "quantity": order_now + extra, "oil_forecast": oil_forecast,
        "oil_change": oil_change, "estimated_gain": estimated_gain,
        "estimated_holding": estimated_holding, "mae": forecast_mae(sales),
        "capacity_warning": raw_stock + inbound + order_now + extra > capacity,
    }


def allocate(quotes, material, grade, deadline, quantity):
    """Rank eligible quotes by price and allocate whole tonnes to up to 3 suppliers."""
    eligible = sorted(
        (q for q in quotes if q["material"] == material and q["grade"] == grade
         and q["lead_days"] <= deadline and floor(q["capacity_t"]) > 0),
        key=lambda q: (q["price_sgd_t"], q["lead_days"], q["supplier"]),
    )[:3]
    if not eligible or quantity <= 0:
        return [], max(0, quantity)
    weights = [60, 30, 10]
    amounts = [min(floor(quantity * weights[i] / 100), floor(q["capacity_t"]))
               for i, q in enumerate(eligible)]
    remaining = quantity - sum(amounts)
    for i, q in enumerate(eligible):
        addition = min(remaining, floor(q["capacity_t"]) - amounts[i])
        amounts[i] += addition
        remaining -= addition
    orders = [{**q, "quantity_t": amount, "cost_sgd": amount * q["price_sgd_t"]}
              for q, amount in zip(eligible, amounts) if amount > 0]
    return orders, remaining
