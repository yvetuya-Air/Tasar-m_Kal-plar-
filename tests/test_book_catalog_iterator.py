"""Kitap katalogu Iterator kalibi icin otomatik testler."""

import csv
import io

import pytest

from patterns.book_catalog_iterator import (
    BookCatalog,
    BookCatalogIterator,
)
from services import book_service
from test_books import app, signed_in


@pytest.fixture
def paginated_catalog(monkeypatch):
    records = list(range(1, 46))
    calls = []

    def search_books(query="", page=1, filters=None):
        calls.append((query, page, filters))
        start = (page - 1) * 20
        return records[start:start + 20], 45, page, 3

    monkeypatch.setattr(
        book_service, "search_books", search_books
    )

    return records, calls


def test_multiple_pages(paginated_catalog):
    records, calls = paginated_catalog

    assert list(BookCatalog()) == records
    assert [call[1] for call in calls] == [1, 2, 3]


def test_lazy_loading(paginated_catalog):
    records, calls = paginated_catalog

    iterator = iter(BookCatalog())

    assert calls == []
    assert next(iterator) == 1
    assert len(calls) == 1

    for _ in range(19):
        next(iterator)

    assert len(calls) == 1
    assert next(iterator) == 21
    assert len(calls) == 2


def test_empty_catalog(monkeypatch):
    monkeypatch.setattr(
        book_service,
        "search_books",
        lambda *args: ([], 0, 1, 1)
    )

    assert list(BookCatalog()) == []


def test_independent_iterators(paginated_catalog):
    catalog = BookCatalog()

    first = iter(catalog)
    second = iter(catalog)

    assert next(first) == 1
    assert next(first) == 2
    assert next(second) == 1


def test_stop_iteration(paginated_catalog):
    iterator = iter(BookCatalog())

    assert len(list(iterator)) == 45

    with pytest.raises(StopIteration):
        next(iterator)

    with pytest.raises(StopIteration):
        next(iterator)


def test_filters_forwarded(paginated_catalog):
    records, calls = paginated_catalog
    filters = {"stock": "available", "sort": "title"}

    list(BookCatalog("Python", filters))

    assert len(calls) == 3

    for query, page, received_filters in calls:
        assert query == "Python"
        assert received_filters == filters


def test_iterator_protocol():
    iterator = BookCatalogIterator()

    assert iter(iterator) is iterator


def test_admin_csv_export(app):
    client = signed_in(app, "admin")
    response = client.get("/kitaplar/export")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert "attachment" in response.headers[
        "Content-Disposition"
    ]

    content = response.data.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(content)))

    assert len(rows) > 1
    assert len(rows[0]) == 7
    assert rows[0][0] == "Kitap ID"
    assert all(len(row) == 7 for row in rows)


def test_member_export_forbidden(app):
    client = signed_in(app, "member")
    response = client.get("/kitaplar/export")

    assert response.status_code == 403


def test_anonymous_export_forbidden(app):
    client = app.test_client()
    response = client.get("/kitaplar/export")

    assert response.status_code in (302, 401, 403)


def test_admin_export_button(app):
    client = signed_in(app, "admin")
    response = client.get("/kitaplar")

    assert response.status_code == 200
    assert b"/kitaplar/export" in response.data


def test_member_export_button_hidden(app):
    client = signed_in(app, "member")
    response = client.get("/kitaplar")

    assert response.status_code == 200
    assert b"/kitaplar/export" not in response.data