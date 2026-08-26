"""Populate the DB with synthetic customers/orders/subscriptions using Faker.

Products are loaded from config/company.yaml so seeded orders/subscriptions
stay consistent with whatever products you define there.
"""

from __future__ import annotations

import datetime
import random

from faker import Faker
from sqlalchemy.orm import Session

from acme_support.config import load_company_config
from acme_support.db.models import Customer, Order, OrderItem, Product, Subscription

fake = Faker()


def seed_products(session: Session) -> list[Product]:
    company = load_company_config()
    products = []
    for p in company["products"]:
        product = Product(
            sku=p["sku"],
            name=p["name"],
            category=p["category"],
            monthly_price=p.get("monthly_price"),
            description=p["description"],
        )
        session.add(product)
        products.append(product)
    session.flush()
    return products


def seed_customers(session: Session, count: int) -> list[Customer]:
    customers = []
    for _ in range(count):
        customer = Customer(
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            email=fake.unique.email(),
            phone=fake.phone_number(),
            signup_date=fake.date_between(start_date="-3y", end_date="today"),
            plan_tier=random.choice(["basic", "standard", "premium"]),
        )
        session.add(customer)
        customers.append(customer)
    session.flush()
    return customers


def seed_orders_and_subscriptions(
    session: Session, customers: list[Customer], products: list[Product]
) -> None:
    for customer in customers:
        for _ in range(random.randint(0, 3)):
            order_products = random.sample(products, k=random.randint(1, 2))
            order = Order(
                customer_id=customer.id,
                order_date=fake.date_between(start_date=customer.signup_date, end_date="today"),
                status=random.choice(["placed", "shipped", "delivered", "cancelled", "refunded"]),
                total_amount=0.0,
            )
            session.add(order)
            session.flush()

            total = 0.0
            for product in order_products:
                unit_price = product.monthly_price or round(random.uniform(50, 900), 2)
                quantity = 1
                session.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=unit_price,
                    )
                )
                total += unit_price * quantity
            order.total_amount = round(total, 2)

        for product in random.sample(products, k=random.randint(0, 2)):
            start = fake.date_between(start_date=customer.signup_date, end_date="today")
            status = random.choice(["active", "active", "active", "cancelled", "paused"])
            session.add(
                Subscription(
                    customer_id=customer.id,
                    product_id=product.id,
                    status=status,
                    start_date=start,
                    end_date=None
                    if status == "active"
                    else fake.date_between(start_date=start, end_date="today"),
                    auto_renew=status == "active",
                )
            )


def seed_database(session: Session, num_customers: int = 500) -> None:
    products = seed_products(session)
    customers = seed_customers(session, num_customers)
    seed_orders_and_subscriptions(session, customers, products)
    session.commit()
