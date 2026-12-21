"""Turns an order into the JSON row the frontend shows. Pure; used by the API and by the demo-data exporter."""


def order_row(meta: dict, fin) -> dict:
    return {
        "order_ref": meta["order_ref"],
        "ordered_at": meta["ordered_at"],
        "partner_id": meta["partner_id"],
        "partner_name": meta["partner_name"],
        "customer_name": meta["customer_name"],
        "food_subtotal": fin.food_subtotal,
        "platform_fee": fin.platform_fee,
        "customer_delivery_fee": fin.customer_delivery_fee,
        "total_amount": fin.total_amount,
        "commission_amount": fin.commission_amount,
        "partner_share": fin.partner_share,
        "lalamove_cost": fin.lalamove_cost,
        "delivery_margin": fin.delivery_margin,
        "mdr_amount": fin.mdr_amount,
        "platform_net": fin.platform_net,
        "tng_status": meta["tng_status"],
        "tng_transaction_id": meta["tng_transaction_id"],
        "delivery_status": meta["delivery_status"],
        "delivery_ref": meta["delivery_ref"],
        "payout_status": meta["payout_status"],
    }


# Money fields that only people allowed to see profit should receive.
PROFIT_FIELDS = ("commission_amount", "delivery_margin", "platform_net")


def hide_profit(row: dict) -> dict:
    return {k: v for k, v in row.items() if k not in PROFIT_FIELDS}
