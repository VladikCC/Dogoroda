
import os
from datetime import datetime

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    DateTime,
)
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import declarative_base, sessionmaker


DATABASE_URL = os.environ["DATABASE_URL"]


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


Base = declarative_base()


class Product(Base):
    __tablename__ = "products"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    shop_product_id = Column(
        String,
        index=True,
        nullable=False,
    )

    title = Column(
        String,
        nullable=False,
    )

    price = Column(
        Float,
        nullable=False,
    )

    currency = Column(
        String,
        nullable=False,
        default="BYN",
    )

    product_url = Column(
        String,
        unique=True,
        nullable=False,
    )

    img_url = Column(
        String,
        nullable=True,
    )

    shop_name = Column(
        String,
        nullable=False,
        default="21vek",
    )

    updated_at = Column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
    )


def init_db():
    Base.metadata.create_all(bind=engine)


def save_products(products):
    by_url = {}
    for fields in products:
        row = dict(fields)
        row["price"] = float("".join(str(row["price"]).split()).replace(",", "."))
        row.setdefault("img_url", None)
        row.setdefault("currency", "BYN")
        by_url[row["product_url"]] = row

    if not by_url:
        return []

<<<<<<< HEAD
    # Take row locks in the same order even when two searches overlap.
=======
    # Take row locks in the same order when concurrent searches overlap.
>>>>>>> dev-a
    rows = [by_url[url] for url in sorted(by_url)]
    stored = {}
    updated_columns = ("shop_product_id", "title", "price", "currency", "img_url", "shop_name")

    with SessionLocal() as db, db.begin():
        insert = sqlite_insert if db.bind.dialect.name == "sqlite" else postgres_insert
        for offset in range(0, len(rows), 500):
            statement = insert(Product).values(rows[offset:offset + 500])
            updates = {column: getattr(statement.excluded, column) for column in updated_columns}
            updates["updated_at"] = datetime.now()
            statement = statement.on_conflict_do_update(
                index_elements=[Product.product_url], set_=updates,
            ).returning(Product)

            for product in db.scalars(statement):
                stored[product.product_url] = product
                db.expunge(product)

    return [stored[url] for url in by_url]


def save_product(
    *,
    shop_product_id: str,
    title: str,
    price: str | float,
    product_url: str,
    img_url: str | None = None,
    shop_name: str,
    currency: str = "BYN",
):
    return save_products([{
        "shop_product_id": shop_product_id,
        "title": title,
        "price": price,
        "product_url": product_url,
        "img_url": img_url,
        "shop_name": shop_name,
        "currency": currency,
    }])[0]
