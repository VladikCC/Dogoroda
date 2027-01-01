"""Rebuild optional IDF statistics offline, using the existing product table."""
import argparse
from pathlib import Path

from sqlalchemy import select

from database.db_config import Product, SessionLocal
from .weights import build_weights


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with SessionLocal() as db:
        titles = db.scalars(select(Product.title).execution_options(yield_per=1000))
        weights = build_weights(titles)
    weights.save(args.output)
    print(f'{weights.count} titles, {len(weights.values)} tokens')


if __name__ == '__main__':
    main()
