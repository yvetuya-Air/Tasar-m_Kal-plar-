import pytest

from test_books import app, signed_in
from database import get_db
from patterns.circulation_facade import LibraryCirculationFacade
from services import book_service, loan_service, reservation_service


def test_facade_coordinates_services(monkeypatch):
    calls = []

    def inventory(book_id):
        calls.append(("book", book_id))
        return {
            "id": book_id,
            "title": "Test Kitap",
            "total_copies": 10,
            "available_copies": 4,
        }

    def active_loans(book_id):
        calls.append(("loan", book_id))
        return 6

    def reservations(book_id):
        calls.append(("reservation", book_id))
        return 3

    monkeypatch.setattr(
        book_service, "get_book_inventory", inventory
    )
    monkeypatch.setattr(
        loan_service, "count_active_loans", active_loans
    )
    monkeypatch.setattr(
        reservation_service,
        "count_waiting_reservations",
        reservations,
    )

    result = LibraryCirculationFacade().circulation_summary(1)

    assert result == {
        "book_id": 1,
        "title": "Test Kitap",
        "total_copies": 10,
        "available_copies": 4,
        "active_loans": 6,
        "waiting_reservations": 3,
    }

    assert calls == [
        ("book", 1),
        ("loan", 1),
        ("reservation", 1),
    ]


def test_facade_missing_book(monkeypatch):
    monkeypatch.setattr(
        book_service,
        "get_book_inventory",
        lambda book_id: None,
    )

    with pytest.raises(LookupError):
        LibraryCirculationFacade().circulation_summary(999999)


def test_admin_can_view_summary(app):
    with app.app_context():
        book_id = get_db().execute(
            "SELECT id FROM books ORDER BY id LIMIT 1"
        ).fetchone()[0]

    client = signed_in(app)
    response = client.get(f"/kitaplar/{book_id}/dolasim")

    assert response.status_code == 200
    assert "Kitap Dolaşım Özeti".encode("utf-8") in response.data
    assert "Aktif Ödünç Sayısı".encode("utf-8") in response.data


def test_member_cannot_view_summary(app):
    client = signed_in(app, "member")
    response = client.get("/kitaplar/1/dolasim")

    assert response.status_code == 403


def test_anonymous_cannot_view_summary(app):
    client = app.test_client()
    response = client.get("/kitaplar/1/dolasim")

    assert response.status_code == 302


def test_summary_missing_book_returns_404(app):
    client = signed_in(app)
    response = client.get("/kitaplar/999999/dolasim")

    assert response.status_code == 404
