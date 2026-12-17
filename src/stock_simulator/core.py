"""Core stock-scenario simulation for ARA 1214 (deterministic, offline).

Model (30 days by default):
- Daily demand = demandPerDay * a fixed weekly factor (Mon..Sun pattern,
  repeated). No randomness: same input, same output, byte for byte.
- Each day: scheduled arrivals land first, then a single reorder review
  (if on-hand + pipeline <= reorderPoint, one order of orderQty is placed,
  arriving at the start of day + leadDays; leadDays=0 arrives immediately),
  then demand is served from on-hand stock.
- Unmet demand is lost (stockout), not backordered.
- Costs: holding (end-of-day stock * holdingCostPerUnitDay), ordering
  (orders * orderCost) and stockout (lost units * stockoutCostPerUnit).
  totalCost is the sum of those three. Purchase cost (units ordered *
  unitCost) and ending inventory value are reported separately.
- Service level = units served / units demanded (1.0 if demand is zero).
- Recommendation: lowest totalCost among scenarios with service >= 95%;
  if none reaches 95%, the lowest totalCost overall.
"""

DAYS = 30
REFERENCE_DATE = "2026-12-17"
# Fixed weekly demand pattern (Mon..Sun): weekday peak, quiet weekend.
DEMAND_FACTORS = [1.00, 1.08, 0.94, 1.15, 1.32, 0.62, 0.48]
SERVICE_TARGET = 0.95

FIELDS = ("demandPerDay", "leadDays", "onHand", "orderQty", "reorderPoint",
          "holdingCostPerUnitDay", "orderCost", "stockoutCostPerUnit",
          "unitCost")


def _validate(s):
    if not isinstance(s, dict):
        raise ValueError("scenario must be an object")
    name = s.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("scenario needs a non-empty name")
    out = {"name": name.strip()}
    for f in FIELDS:
        v = s.get(f)
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{name}: {f} must be a number")
        if v < 0:
            raise ValueError(f"{name}: {f} must be >= 0")
        out[f] = float(v)
    if out["leadDays"] != int(out["leadDays"]) or out["leadDays"] > 60:
        raise ValueError(f"{name}: leadDays must be an integer 0..60")
    out["leadDays"] = int(out["leadDays"])
    return out


def simulate(scenario, days=DAYS):
    """Simulate one scenario dict; returns metrics plus the daily series."""
    s = _validate(scenario)
    if not isinstance(days, int) or days <= 0:
        raise ValueError("days must be a positive integer")
    on_hand = s["onHand"]
    pipeline = {}  # arrival day -> units
    demanded = served = lost = 0.0
    orders = 0
    units_ordered = 0.0
    holding = 0.0
    stock_sum = 0.0
    max_stock = on_hand
    daily = []
    for day in range(days):
        arrivals = pipeline.pop(day, 0.0)
        on_hand += arrivals
        ordered = 0.0
        in_pipeline = sum(pipeline.values())
        if s["orderQty"] > 0 and on_hand + in_pipeline <= s["reorderPoint"]:
            ordered = s["orderQty"]
            orders += 1
            units_ordered += ordered
            if s["leadDays"] == 0:
                on_hand += ordered
                arrivals += ordered
            else:
                pipeline[day + s["leadDays"]] = \
                    pipeline.get(day + s["leadDays"], 0.0) + ordered
        demand = s["demandPerDay"] * DEMAND_FACTORS[day % 7]
        met = min(on_hand, demand)
        on_hand -= met
        demanded += demand
        served += met
        lost += demand - met
        holding += on_hand * s["holdingCostPerUnitDay"]
        stock_sum += on_hand
        max_stock = max(max_stock, on_hand)
        daily.append({
            "day": day + 1,
            "demand": round(demand, 2),
            "served": round(met, 2),
            "stockout": round(demand - met, 2),
            "arrivals": round(arrivals, 2),
            "ordered": round(ordered, 2),
            "onHand": round(on_hand, 2),
        })
    ordering = orders * s["orderCost"]
    stockout = lost * s["stockoutCostPerUnit"]
    service = served / demanded if demanded > 0 else 1.0
    return {
        "name": s["name"],
        "days": days,
        "totalDemand": round(demanded, 2),
        "served": round(served, 2),
        "stockoutUnits": round(lost, 2),
        "serviceLevel": round(service, 4),
        "orders": orders,
        "unitsOrdered": round(units_ordered, 2),
        "holdingCost": round(holding, 2),
        "orderingCost": round(ordering, 2),
        "stockoutCost": round(stockout, 2),
        "purchaseCost": round(units_ordered * s["unitCost"], 2),
        "totalCost": round(holding + ordering + stockout, 2),
        "endingStock": round(on_hand, 2),
        "endingValue": round(on_hand * s["unitCost"], 2),
        "averageStock": round(stock_sum / days, 2),
        "maxStock": round(max_stock, 2),
        "daily": daily,
    }


def analyze(scenarios, days=DAYS):
    """Simulate every scenario and pick the recommended one."""
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError("scenarios must be a non-empty list")
    results = [simulate(s, days=days) for s in scenarios]
    names = [r["name"] for r in results]
    if len(set(names)) != len(names):
        raise ValueError("scenario names must be unique")
    eligible = [r for r in results if r["serviceLevel"] >= SERVICE_TARGET]
    pool = eligible or results
    best = min(pool, key=lambda r: (r["totalCost"], -r["serviceLevel"],
                                    r["name"]))
    return {
        "date": REFERENCE_DATE,
        "days": days,
        "serviceTarget": SERVICE_TARGET,
        "scenarios": results,
        "recommended": best["name"],
        "recommendedMeetsTarget": bool(eligible),
    }


def demo_scenarios():
    """Fixed fictional demo (2026-12-17): same product, four policies."""
    base = {"demandPerDay": 40, "leadDays": 3,
            "holdingCostPerUnitDay": 0.05, "orderCost": 45,
            "stockoutCostPerUnit": 6, "unitCost": 12}
    return [
        dict(base, name="Lean", onHand=80, orderQty=120, reorderPoint=60),
        dict(base, name="Balanced", onHand=160, orderQty=200,
             reorderPoint=140),
        dict(base, name="Safe", onHand=300, orderQty=240, reorderPoint=220),
        dict(base, name="Bulk saver", onHand=500, orderQty=600,
             reorderPoint=200),
    ]


def chart_svg(scenarios=None):
    """Deterministic SVG: inventory + demand curve of the recommended
    scenario over the simulated days."""
    summary = analyze(scenarios if scenarios is not None else demo_scenarios())
    best = next(r for r in summary["scenarios"]
                if r["name"] == summary["recommended"])
    daily = best["daily"]
    w, h, ml, mr, mt, mb = 960, 540, 70, 30, 70, 60
    iw, ih = w - ml - mr, h - mt - mb
    max_stock = max([d["onHand"] for d in daily] + [1.0])
    max_demand = max([d["demand"] for d in daily] + [1.0])
    n = len(daily)

    def x(i):
        return ml + iw * i / max(n - 1, 1)

    def y_stock(v):
        return mt + ih * (1 - v / max_stock)

    def y_demand(v):
        return mt + ih * (1 - v / max_demand)

    stock_pts = " ".join(f"{x(i):.1f},{y_stock(d['onHand']):.1f}"
                         for i, d in enumerate(daily))
    demand_pts = " ".join(f"{x(i):.1f},{y_demand(d['demand']):.1f}"
                          for i, d in enumerate(daily))
    area = (f"{ml:.1f},{mt + ih:.1f} " + stock_pts +
            f" {x(n - 1):.1f},{mt + ih:.1f}")
    grid = []
    for k in range(5):
        gy = mt + ih * k / 4
        val = max_stock * (1 - k / 4)
        grid.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml + iw}" '
                    f'y2="{gy:.1f}" stroke="#ffffff" stroke-opacity="0.12"/>'
                    f'<text x="{ml - 10}" y="{gy + 4:.1f}" fill="#cbb8e8" '
                    f'font-size="13" text-anchor="end">{val:.0f}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="system-ui,sans-serif">
<rect width="{w}" height="{h}" rx="24" fill="#160b28"/>
<text x="{ml}" y="40" fill="#f3eaff" font-size="24" font-weight="700">ARA 1214 · Stock Simulator — {best['name']}</text>
<text x="{ml}" y="62" fill="#cbb8e8" font-size="14">Recommended scenario · {n} days · service {best['serviceLevel'] * 100:.1f}% · total cost {best['totalCost']:.2f}</text>
{''.join(grid)}
<polygon points="{area}" fill="#c084fc" fill-opacity="0.22"/>
<polyline points="{stock_pts}" fill="none" stroke="#c084fc" stroke-width="3.5" stroke-linejoin="round"/>
<polyline points="{demand_pts}" fill="none" stroke="#fbbf24" stroke-width="2.5" stroke-dasharray="7 6" stroke-linejoin="round"/>
<text x="{ml}" y="{h - 22}" fill="#cbb8e8" font-size="13">day 1</text>
<text x="{ml + iw}" y="{h - 22}" fill="#cbb8e8" font-size="13" text-anchor="end">day {n}</text>
<line x1="{ml + iw - 330}" y1="{mt + 6}" x2="{ml + iw - 296}" y2="{mt + 6}" stroke="#c084fc" stroke-width="3.5"/>
<text x="{ml + iw - 288}" y="{mt + 11}" fill="#f3eaff" font-size="14">inventory (units, left axis)</text>
<line x1="{ml + iw - 330}" y1="{mt + 32}" x2="{ml + iw - 296}" y2="{mt + 32}" stroke="#fbbf24" stroke-width="2.5" stroke-dasharray="7 6"/>
<text x="{ml + iw - 288}" y="{mt + 37}" fill="#f3eaff" font-size="14">daily demand (own scale)</text>
</svg>
"""
