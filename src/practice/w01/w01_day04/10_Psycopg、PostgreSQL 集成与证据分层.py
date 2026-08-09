import importlib.util

print("sqlalchemy=", importlib.util.find_spec("sqlalchemy") is not None)
print("psycopg=", importlib.util.find_spec("psycopg") is not None)



import os


def require_postgres_url() -> str:
    url = os.environ.get("DATABASE_URL", "")
    if not url.startswith("postgresql+psycopg://"):
        raise RuntimeError("real PostgreSQL URL required")
    return url


if __name__ == "__main__":
    try:
        print(require_postgres_url())
    except RuntimeError as exc:
        print(exc)

import os
import unittest

try:
    from sqlalchemy import create_engine, text
except ModuleNotFoundError:
    create_engine = text = None


@unittest.skipUnless(
    create_engine is not None and os.environ.get("DATABASE_URL", "").startswith(
        "postgresql+psycopg://"
    ),
    "真实 PostgreSQL 环境未就绪",
)
class PostgreSQLSmokeTest(unittest.TestCase):
    def test_identity_and_round_trip(self) -> None:
        engine = create_engine(os.environ["DATABASE_URL"])
        self.addCleanup(engine.dispose)
        with engine.begin() as connection:
            database, user = connection.execute(
                text("select current_database(), current_user")
            ).one()
            value = connection.execute(text("select 1")).scalar_one()
        self.assertTrue(database)
        self.assertTrue(user)
        self.assertEqual(value, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
