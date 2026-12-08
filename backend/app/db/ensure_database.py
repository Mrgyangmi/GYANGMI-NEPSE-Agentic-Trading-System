"""Create the application database if it does not exist yet.

Run before `alembic upgrade head` on hosts where the database server is shared and the
database itself may not exist (for example a TiDB Cloud cluster). Safe to run every start.
"""

from __future__ import annotations

import re

from sqlalchemy import create_engine, pool, text
from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db.session import connect_args


def main() -> None:
    url = make_url(get_settings().sync_database_url)
    name = url.database
    if not name or not re.fullmatch(r"[A-Za-z0-9_]+", name):
        raise SystemExit(f"Unsupported database name: {name!r}")
    engine = create_engine(
        url._replace(database=None), poolclass=pool.NullPool, connect_args=connect_args()
    )
    with engine.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci"
            )
        )
    engine.dispose()
    print(f"database ready: {name}")


if __name__ == "__main__":
    main()
