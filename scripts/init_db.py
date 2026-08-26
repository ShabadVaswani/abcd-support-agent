"""Create tables and seed synthetic data into the DB defined in .env."""

from __future__ import annotations

from acme_support.config import DATA_DIR
from acme_support.db.models import Base, get_engine, get_session_factory
from acme_support.db.seed import seed_database


def main() -> None:
    (DATA_DIR / "db").mkdir(parents=True, exist_ok=True)

    engine = get_engine()
    Base.metadata.create_all(engine)

    session_factory = get_session_factory(engine)
    with session_factory() as session:
        seed_database(session, num_customers=500)

    print("DB initialized and seeded.")


if __name__ == "__main__":
    main()
