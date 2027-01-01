from collections.abc import Iterator

import psycopg
import pytest
from psycopg.rows import DictRow

from database import get_connection


@pytest.fixture
def db_cursor() -> Iterator[psycopg.Cursor[DictRow]]:
    with get_connection() as conn, conn.cursor() as cur:
        yield cur
