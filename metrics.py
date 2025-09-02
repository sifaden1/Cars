
from fastapi import HTTPException
from datetime import date

def to_usd(amount: float, currency: str, fx: float | None) -> float:
    if currency == "USD":
        return amount
    if currency == "LYD":
        if not fx or fx <= 0:
            raise HTTPException(400, "FX (USD->LYD) is required")
        return amount / fx
    raise HTTPException(400, "Unknown currency")

def to_lyd(amount: float, currency: str, fx: float | None) -> float:
    if currency == "LYD":
        return amount
    if currency == "USD":
        if not fx or fx <= 0:
            raise HTTPException(400, "FX (USD->LYD) is required")
        return amount * fx
    raise HTTPException(400, "Unknown currency")

def compute_metrics(vehicle, costs, target_margin: float = 0.2):
    fx = vehicle.fx_usd_lyd

    total_cost_usd = sum(to_usd(c.amount, c.currency, fx) for c in costs)
    total_cost_lyd = sum(to_lyd(c.amount, c.currency, fx) for c in costs)

    rev_amt = None
    rev_cur = None
    if vehicle.sold_price is not None:
        rev_amt, rev_cur = vehicle.sold_price, vehicle.sold_currency
    elif vehicle.ask_price is not None:
        rev_amt, rev_cur = vehicle.ask_price, vehicle.ask_currency

    revenue_usd = to_usd(rev_amt, rev_cur, fx) if rev_amt is not None else None
    revenue_lyd = to_lyd(rev_amt, rev_cur, fx) if rev_amt is not None else None

    profit_usd = (revenue_usd - total_cost_usd) if revenue_usd is not None else None
    profit_lyd = (revenue_lyd - total_cost_lyd) if revenue_lyd is not None else None

    margin = (profit_usd / revenue_usd) if revenue_usd and revenue_usd != 0 else None
    roi = (profit_usd / total_cost_usd) if total_cost_usd != 0 and profit_usd is not None else None

    breakeven_usd = total_cost_usd
    breakeven_lyd = total_cost_lyd

    if target_margin >= 1.0:
        raise HTTPException(400, "target_margin must be < 1.0")
    target_price_usd = total_cost_usd / (1 - target_margin)
    target_price_lyd = total_cost_lyd / (1 - target_margin)

    def parse_d(s):
        try:
            from datetime import date
            return date.fromisoformat(s) if s else None
        except Exception:
            return None

    purchase_date = parse_d(vehicle.purchase_date)
    end_date = parse_d(vehicle.sold_date) or date.today()
    days_in_inventory = (end_date - purchase_date).days if purchase_date else None

    return {
        "fx_usd_lyd": fx,
        "totals": {"usd": round(total_cost_usd, 2), "lyd": round(total_cost_lyd, 2)},
        "revenue": {"usd": round(revenue_usd, 2) if revenue_usd is not None else None,
                    "lyd": round(revenue_lyd, 2) if revenue_lyd is not None else None},
        "profit": {"usd": round(profit_usd, 2) if profit_usd is not None else None,
                   "lyd": round(profit_lyd, 2) if profit_lyd is not None else None},
        "margin_pct": round(margin * 100, 2) if margin is not None else None,
        "roi_pct": round(roi * 100, 2) if roi is not None else None,
        "breakeven": {"usd": round(breakeven_usd, 2), "lyd": round(breakeven_lyd, 2)},
        "target_price": {"usd": round(target_price_usd, 2), "lyd": round(target_price_lyd, 2)},
        "days_in_inventory": days_in_inventory
    }
