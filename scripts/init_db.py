"""Create the database tables defined in abcd_support.db.models.

Seeding is deliberately not here yet. The old seeder invented customers with
Faker, which is wrong now: the rows have to match the account ids, order ids
and product names that ABCD conversations actually reference, or the Sprint 4
tools will look up records that do not exist.

Next step is a seeder that reads abcd_v1.1.json and materialises the entities
it mentions.
"""

from __future__ import annotations

from abcd_support.config import DATA_DIR
from abcd_support.db.models import Base, get_engine


def main() -> None:
    (DATA_DIR / "db").mkdir(parents=True, exist_ok=True)

    engine = get_engine()
    Base.metadata.create_all(engine)

    print(f"Created tables: {', '.join(sorted(Base.metadata.tables))}")


if __name__ == "__main__":
    main()
