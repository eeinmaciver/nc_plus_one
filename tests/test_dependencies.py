import pytest
from dependencies import get_db_connection, get_db
from db.connection import get_connection


def test_get_db_connection_yields_connection():
    with get_db_connection() as conn:
        assert conn is not None
        assert not conn.closed


def test_get_db_connection_closes_after_context():
    conn = None
    with get_db_connection() as c:
        conn = c
        assert not conn.closed
    assert conn.closed


def test_get_db_connection_closes_on_exception():
    conn = None
    try:
        with get_db_connection() as c:
            conn = c
            raise ValueError("test error")
    except ValueError:
        pass
    assert conn.closed


def test_get_db_dependency_yields_connection():
    gen = get_db()
    conn = next(gen)
    assert conn is not None
    assert not conn.closed
    gen.close()
    assert conn.closed


def test_get_db_dependency_closes_on_exception():
    gen = get_db()
    conn = next(gen)
    assert not conn.closed
    try:
        gen.throw(ValueError("test error"))
    except ValueError:
        pass
    assert conn.closed