import math
from collections import defaultdict

TOKEN_KINDS = ("input", "output", "cache_read", "cache_write")


def _raw_call_cost(usage, price):
    """Unrounded numerator: sum of (tokens * price_per_million)."""
    return sum(
        usage.get(f"{kind}_tokens", 0) * price.get(kind, 0)
        for kind in TOKEN_KINDS
    )


def call_cost(usage, price):
    """The cost of one call in micro-dollars, as an int, rounded up."""
    return math.ceil(_raw_call_cost(usage, price) / 1_000_000)


def cost_report(calls, prices):
    """Totals by model and overall, and the models that could not be priced."""
    raw_by_model = defaultdict(int)
    unknown_models = set()
    raw_total = 0

    for call in calls:
        model = call["model"]
        if model not in prices:
            unknown_models.add(model)
            continue

        raw_cost = _raw_call_cost(call["usage"], prices[model])
        raw_by_model[model] += raw_cost
        raw_total += raw_cost

    return {
        "by_model": {
            model: math.ceil(raw / 1_000_000)
            for model, raw in raw_by_model.items()
        },
        "total": math.ceil(raw_total / 1_000_000),
        "unknown": sorted(unknown_models),
    }
