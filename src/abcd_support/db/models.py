"""Database schema for the entities ABCD conversations refer to.

ABCD agents take actions against a backing system: `verify-identity`,
`pull-up-account`, `update-order`, `offer-refund`, `subscription-status`.
Those actions need somewhere to read from, and that is what these tables are
for. In Sprint 4 the MCP tools query this database, so the values here have to
match what the conversations actually mention or every tool call misses.

Field choices below come from ABCD's `ontology.json`, specifically the
`values.enumerable` and `values.non_enumerable` blocks:

    personal        account_id, email, phone, pin_number, username
    order           full_address, order_id, street_address, zip_code
    membership      guest, bronze, silver, gold
    payment_method  credit card, debit card, paypal
    shipping        delivered, in transit, order received, out for delivery
    product         {calvin klein, guess, michael kors, tommy hilfiger}
                    x {boots, jacket, jeans, shirt}

TODO: verify against abcd_v1.1.json before seeding. The ontology lists the
value space, but the conversations are the source of truth for which
combinations actually occur and what the id formats look like.
"""

from __future__ import annotations

import datetime

from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from abcd_support.config import get_settings


class Base(DeclarativeBase):
    pass


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    phone: Mapped[str]
    pin_number: Mapped[str]
    membership_level: Mapped[str]  # guest | bronze | silver | gold

    orders: Mapped[list["Order"]] = relationship(back_populates="customer")
    subscriptions: Mapped[list["Subscription"]] = relationship(back_populates="customer")


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand: Mapped[str]  # calvin klein | guess | michael kors | tommy hilfiger
    item_type: Mapped[str]  # boots | jacket | jeans | shirt
    name: Mapped[str] = mapped_column(unique=True)  # "guess boots"
    price: Mapped[float]


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(unique=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    order_date: Mapped[datetime.date]
    # ABCD shipping_option values, not a generic order status
    shipping_status: Mapped[str]  # order received | in transit | out for delivery | delivered
    payment_method: Mapped[str]  # credit card | debit card | paypal
    street_address: Mapped[str]
    zip_code: Mapped[str]
    total_amount: Mapped[float]

    customer: Mapped[Customer] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[int]
    unit_price: Mapped[float]

    order: Mapped[Order] = relationship(back_populates="items")
    product: Mapped[Product] = relationship()


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    status: Mapped[str]  # active | expired | pending
    due_amount: Mapped[float]
    due_date: Mapped[datetime.date]
    start_date: Mapped[datetime.date]

    customer: Mapped[Customer] = relationship(back_populates="subscriptions")


def get_engine():
    settings = get_settings()
    return create_engine(settings.database_url)


def get_session_factory(engine=None):
    engine = engine or get_engine()
    return sessionmaker(bind=engine)
