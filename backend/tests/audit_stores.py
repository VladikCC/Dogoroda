"""Fresh read-only storefront checks with isolated local product persistence.

Run from the root with the project's Python environment:
    PYTHONPATH=backend python backend/tests/audit_stores.py --output /tmp/stores.csv
The previous audit supplies positive control queries, not current results.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import math
import os
from pathlib import Path
import socket
import tempfile
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "documentations/search-review-2026-12-29"
NEW_QUERIES = {
    "almony": ["Hansgrohe", "смеситель"],
    "justmobile": ["Samsung", "Canon"],
    "moderno": ["диван", "кровать"],
    "semjaigraj": ["мяч", "шарик"],
    "medicalmarket": ["кровать", "коляска"],
    "medoptica": ["тонометр", "ингалятор"],
    "santehboom": ["смеситель", "FRAP F2249"],
    "kseon": ["HP", "CF233A"],
    "texnomir": ["Samsung", "Apple iPhone 13"],
}


def plan_queries(registry):
    candidates = defaultdict(dict)
    for filename in ("live.csv", "expanded.csv"):
        with (HISTORY / filename).open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream, delimiter=";"):
                count = int(row["saved"])
                if count:
                    query = row["query"]
                    candidates[row["shop"]][query] = count
    with (HISTORY / "store-summary.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter=";"):
            if int(row["api"] or 0):
                candidates[row["shop"]][row["query"]] = int(row["api"])
    plan = {}
    for shop in sorted(registry):
        if shop in NEW_QUERIES:
            plan[shop] = NEW_QUERIES[shop]
        else:
            # Small positive result sets keep the audit light on stores.
            queries = sorted(candidates[shop], key=lambda q: (candidates[shop][q], q.casefold()))
            plan[shop] = queries[:2]
        if not plan[shop]:
            raise ValueError(f"No positive control query for {shop}")
    return plan


def dns_available():
    for host in ("www.21vek.by", "medoptica.by"):
        try:
            socket.getaddrinfo(host, 443)
            return True
        except OSError:
            pass
    return False


def valid_offer(row):
    try:
        parts = urlsplit(row.product_url)
        return bool(row.title.strip() and math.isfinite(float(row.price)) and float(row.price) > 0
                    and parts.scheme in ("https", "http") and parts.hostname and row.currency == "BYN")
    except (AttributeError, TypeError, ValueError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--shops", nargs="+", help="Only check these registered IDs")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="buybye-store-audit-") as directory:
        # Never use the application's production database, even if set in the shell.
        os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(directory) / "offers.sqlite")
        from database.db_config import init_db
        from parsers import SHOP_PARSERS
        from parsers.catalog import shop_catalog

        registered = [shop["id"] for category in shop_catalog() for shop in category["shops"]]
        assert Counter(registered) == Counter(SHOP_PARSERS.keys())
        selected = args.shops or list(SHOP_PARSERS)
        if set(selected) - set(SHOP_PARSERS):
            parser.error("Unknown shop: " + ", ".join(sorted(set(selected) - set(SHOP_PARSERS))))
        plan = plan_queries(dict.fromkeys(selected))
        init_db()
        dns_ok = dns_available()
        if not dns_ok:
            records = [(shop, query, "network_unavailable", 0, 0, "", "")
                       for shop, queries in plan.items() for query in queries]
        else:
            def check(pair):
                shop, queries = pair
                records = []
                for query in queries:
                    start = time.monotonic()
                    try:
                        rows = SHOP_PARSERS[shop](query, True, 10)
                        invalid = sum(not valid_offer(row) for row in rows)
                        urls = [row.product_url for row in rows]
                        invalid += len(urls) - len(set(urls))
                        status = ("invalid" if invalid else "partial" if getattr(rows, "failed", False)
                                  else "source_limit" if getattr(rows, "source_limit", None)
                                  else "more_pages" if getattr(rows, "next_page", None)
                                  else "partial" if getattr(rows, "incomplete", False)
                                  else "ok" if rows else "empty")
                        records.append((shop, query, status, len(rows), invalid,
                                        round(time.monotonic() - start, 3), ""))
                    except Exception as exc:
                        # Keep exception class only: URLs can contain session parameters.
                        records.append((shop, query, "error", 0, 0,
                                        round(time.monotonic() - start, 3), type(exc).__name__))
                    time.sleep(0.5)
                return records

            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                records = [row for batch in pool.map(check, plan.items()) for row in batch]
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("shop", "query", "status", "offers", "invalid", "seconds", "error"))
            writer.writerows(records)
        print(f"{len(plan)} shops, {len(records)} queries: {dict(Counter(row[2] for row in records))}")
        return 0 if all(row[2] == "ok" for row in records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
