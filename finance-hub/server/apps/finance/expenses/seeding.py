from .models import CostCategory
from .taxonomy import taxonomy_rows


def seed_default_categories() -> dict:
    """
    Copy the default list into the database. Safe to run again: an existing code is left exactly as it is
    (names, order and on/off state the boss has set are never overwritten). Returns {"created": n, "existing": n}.
    """
    created = existing = 0
    parents = {}
    for row in taxonomy_rows():                       # top-level rows come before their children
        obj, was_created = CostCategory.objects.get_or_create(
            code=row["code"],
            defaults={"name": row["name"], "sort_order": row["sort_order"],
                      "parent": parents.get(row["parent_code"]) if row["parent_code"] else None},
        )
        parents[row["code"]] = obj
        created += was_created
        existing += not was_created
    return {"created": created, "existing": existing}
