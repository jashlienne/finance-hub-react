def entry_row(e) -> dict:
    """One statement row as JSON. Money stays Decimal; the API renders it as a string."""
    return {
        "id": str(e.pk), "provider": e.provider, "external_id": e.external_id, "order_ref": e.order_ref,
        "occurred_on": e.occurred_on, "amount": e.amount, "fee": e.fee, "base_amount": e.base_amount,
        "surcharge": e.surcharge, "expected_amount": e.expected_amount, "variance": e.variance,
        "delivery_margin": e.delivery_margin, "status": e.status, "details": e.details,
        "archived": e.archived_at is not None,
    }
