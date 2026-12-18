import os

from sqlalchemy import Engine, create_engine


def make_engine(url: str | None = None) -> Engine:
    if url is None:
        url = os.environ["GEO_DATABASE_URL"]
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=4,
        max_overflow=2,
        pool_timeout=3,
        connect_args={
            "connect_timeout": 3,
            "options": "-c statement_timeout=5000",
        },
    )
