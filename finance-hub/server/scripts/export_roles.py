"""
Writes client/src/context/roles.generated.json from the backend access rules.
Run after you change apps/finance/hub/access.py:   python scripts/export_roles.py
Pure Python: needs no database and no Django.
"""
import json
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from apps.finance.hub.access import FINANCE_ROLE_CAPABILITIES  # noqa: E402

OUT = BACKEND.parent / "client" / "src" / "context" / "roles.generated.json"


def main():
    data = {"finance": {role.value: sorted(c.value for c in caps) for role, caps in FINANCE_ROLE_CAPABILITIES.items()}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
