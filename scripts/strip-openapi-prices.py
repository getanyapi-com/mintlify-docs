"""Remove AnyAPI customer prices from the OpenAPI snapshot on stdin.

Prices are owned by AnyAPI's production database and change without a deploy,
so a committed copy goes stale. Each run operation keeps its **Catalog:** link
to the live price. Writes compact JSON (Mintlify skips a spec over about 20 MiB).
"""
import json
import re
import sys

PRICE_PARAGRAPH = re.compile(r"\n*\*\*Price:\*\*.*?(?=\n\n|$)", re.S)

spec = json.load(sys.stdin)
for item in spec.get("paths", {}).values():
    for op in item.values():
        if not isinstance(op, dict):
            continue
        if isinstance(op.get("description"), str):
            op["description"] = PRICE_PARAGRAPH.sub("", op["description"]).strip()
        info = op.get("x-payment-info")
        if isinstance(info, dict):
            info.pop("price", None)
            for rail in info.get("rails", []):
                if isinstance(rail, dict):
                    rail.pop("pricing", None)
json.dump(spec, sys.stdout, separators=(",", ":"))
