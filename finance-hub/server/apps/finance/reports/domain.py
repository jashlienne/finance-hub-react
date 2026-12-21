"""
Profit and loss and the dashboard waterfall. Pure Python, no Django.
Used by the API AND by the demo-data exporter, so the numbers can never differ.
"""
import csv
import io
from dataclasses import asdict, dataclass
from decimal import ROUND_HALF_UP, Decimal

ZERO = Decimal("0.00")


@dataclass(frozen=True)
class Summary:
    total_orders: int
    gross_merchandise_value: Decimal
    gross_food_sales: Decimal
    platform_fees: Decimal
    customer_delivery_fees: Decimal
    commission_earned: Decimal
    partner_payables: Decimal
    delivery_cost: Decimal
    delivery_margin: Decimal
    tng_mdr_total: Decimal
    opex_total: Decimal
    platform_revenue: Decimal      # commission + platform fees
    gross_retained: Decimal        # platform revenue + delivery margin
    net_profit: Decimal            # gross retained - MDR - OPEX
    net_margin_pct: Decimal        # net profit / GMV

    def as_dict(self):
        return asdict(self)


# Totals that reveal Mak-Online's profit. Hidden from anyone without VIEW_PROFIT_AND_CASH.
PROFIT_ONLY_TOTALS = ("commission_earned", "delivery_margin", "platform_revenue", "gross_retained", "net_profit", "net_margin_pct")


def summarize(orders, opex_total: Decimal) -> Summary:
    orders = list(orders)
    gmv = sum((o.total_amount for o in orders), ZERO)
    food = sum((o.food_subtotal for o in orders), ZERO)
    fees = sum((o.platform_fee for o in orders), ZERO)
    delivery_fees = sum((o.customer_delivery_fee for o in orders), ZERO)
    commission = sum((o.commission_amount for o in orders), ZERO)
    partner = sum((o.partner_share for o in orders), ZERO)
    cost = sum((o.lalamove_cost for o in orders if o.lalamove_cost is not None), ZERO)
    margin = sum((o.delivery_margin for o in orders), ZERO)
    mdr = sum((o.mdr_amount for o in orders), ZERO)
    revenue = commission + fees
    retained = revenue + margin
    net = retained - mdr - opex_total
    pct = (net / gmv * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if gmv > 0 else Decimal("0.0")
    return Summary(len(orders), gmv, food, fees, delivery_fees, commission, partner, cost, margin, mdr, opex_total,
                   revenue, retained, net, pct)


def build_waterfall(s: Summary):
    """The four columns of the dashboard. Labels live here once; the frontend only renders them."""

    def row(label, value):
        return {"label": label, "value": value}

    return [
        {"id": "inflow", "title": "1. Inflow from TNG", "profit_only": False,
         "rows": [row("Food sales", s.gross_food_sales), row("Platform fee", s.platform_fees), row("Delivery paid", s.customer_delivery_fees)],
         "total": row("Gross total", s.gross_merchandise_value)},
        {"id": "take", "title": "2. Mak-Online take", "profit_only": True,
         "rows": [row("Food commission", s.commission_earned), row("Platform fee", s.platform_fees), row("Delivery margin", s.delivery_margin)],
         "total": row("Net platform revenue", s.gross_retained)},
        {"id": "outflows", "title": "3. Partner outflows", "profit_only": False,
         "rows": [row("Partner share", s.partner_payables), row("Delivery (Lalamove)", s.delivery_cost), row("TNG MDR", s.tng_mdr_total)],
         "total": row("External outflows", s.partner_payables + s.delivery_cost + s.tng_mdr_total)},
        {"id": "profit", "title": "4. Operating profit", "profit_only": True,
         "rows": [row("Gross retained", s.gross_retained), row("Operating expenses", -s.opex_total), row("TNG MDR", -s.tng_mdr_total)],
         "total": row("Net profit", s.net_profit)},
    ]


def visible_summary(s: Summary, can_profit: bool) -> dict:
    """What a given viewer may receive. Enforced on the server, so hiding in the browser is never relied on."""
    totals = s.as_dict()
    waterfall = build_waterfall(s)
    if not can_profit:
        totals = {k: v for k, v in totals.items() if k not in PROFIT_ONLY_TOTALS}
        waterfall = [g for g in waterfall if not g["profit_only"]]
    return {"totals": totals, "waterfall": waterfall}


CSV_HEADER = ["Order ID", "Date", "Partner", "Food Subtotal", "Platform Fee", "Customer Delivery", "Total Amount",
              "Commission", "Partner Share", "Delivery Cost", "Delivery Margin", "TNG MDR", "Net Profit", "TNG Status"]


def _safe(text) -> str:
    """Stops spreadsheet formula injection: a name like =HYPERLINK(...) must stay plain text."""
    text = str(text)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def orders_csv(rows) -> str:
    """rows: list of order_row() dicts (profit fields included only if the exporter may see them)."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_HEADER)
    for r in rows:
        writer.writerow([
            _safe(r["order_ref"]), r["ordered_at"], _safe(r["partner_name"]), r["food_subtotal"], r["platform_fee"],
            r["customer_delivery_fee"], r["total_amount"], r.get("commission_amount", ""), r["partner_share"],
            "" if r["lalamove_cost"] is None else r["lalamove_cost"], r.get("delivery_margin", ""), r["mdr_amount"],
            r.get("platform_net", ""), r["tng_status"],
        ])
    return buffer.getvalue()
