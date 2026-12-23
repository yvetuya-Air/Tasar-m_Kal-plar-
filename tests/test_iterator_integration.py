"""Iterator kalibi icin SQLite entegrasyon testleri."""

import csv
import io

import pytest

from database import get_db
from patterns.book_catalog_iterator import BookCatalog
from test_books import app, signed_in


@pytest.fixture
def populated_catalog(app):
    with app.app_context():
        db = get_db()

        for index in range(1, 46):
            author = (
                "Test Author A"
                if index <= 25
                else "Test Author B"
            )

            db.execute(
                """
                INSERT INTO books (
                    title, author, book_type,
                    total_copies, shelf_location, language
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    f"Iterator Test Book {index:02d}",
                    author,
                    "physical",
                    3,
                    "A-01",
                    "Turkish",
                ),
            )

        db.commit()

    return app


def test_real_database_pagination(populated_catalog):
    with populated_catalog.app_context():
        books = list(BookCatalog("Iterator Test Book"))

        assert len(books) == 45

        actual_titles = {book.title for book, _ in books}
        expected_titles = {
            f"Iterator Test Book {i:02d}"
            for i in range(1, 46)
        }

        assert actual_titles == expected_titles


def test_real_database_no_duplicates(populated_catalog):
    with populated_catalog.app_context():
        books = list(BookCatalog("Iterator Test Book"))
        ids = [book.id for book, _ in books]

        assert len(ids) == 45
        assert len(ids) == len(set(ids))


def test_real_database_filters(populated_catalog):
    with populated_catalog.app_context():
        catalog = BookCatalog(
            "Iterator Test Book",
            {"author": "Test Author A"},
        )

        books = list(catalog)

        assert len(books) == 25
        assert all(
            book.author == "Test Author A"
            for book, _ in books
        )


def test_csv_multiple_pages(populated_catalog):
    client = signed_in(populated_catalog, "admin")

    response = client.get(
        "/kitaplar/export",
        query_string={"q": "Iterator Test Book"},
    )

    assert response.status_code == 200

    rows = list(csv.reader(io.StringIO(
        response.data.decode("utf-8-sig")
    )))

    assert len(rows) == 46
    assert len({row[0] for row in rows[1:]}) == 45

    assert {row[1] for row in rows[1:]} == {
        f"Iterator Test Book {i:02d}"
        for i in range(1, 46)
    }


def test_csv_filtered_export(populated_catalog):
    client = signed_in(populated_catalog, "admin")

    response = client.get(
        "/kitaplar/export",
        query_string={
            "q": "Iterator Test Book",
            "author": "Test Author A",
        },
    )

    assert response.status_code == 200

    rows = list(csv.reader(io.StringIO(
        response.data.decode("utf-8-sig")
    )))

    assert len(rows) == 26
    assert all(
        row[2] == "Test Author A"
        for row in rows[1:]
    )


def test_csv_formula_injection(app):
    with app.app_context():
        db = get_db()

        db.execute(
            """
            INSERT INTO books (
                title, author, book_type,
                total_copies, shelf_location
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            ("=1+1", "Formula Test Author",
             "physical", 1, "A-01"),
        )

        db.commit()

    client = signed_in(app, "admin")

    response = client.get(
        "/kitaplar/export",
        query_string={"q": "Formula Test Author"},
    )

    assert response.status_code == 200

    rows = list(csv.reader(io.StringIO(
        response.data.decode("utf-8-sig")
    )))

    assert len(rows) == 2
    assert rows[1][1] == "'=1+1"
