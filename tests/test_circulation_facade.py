from test_loans import app
from patterns.circulation_facade import LibraryCirculationFacade


def test_facade_exposes_operations():
    facade = LibraryCirculationFacade()

    assert callable(facade.prepare_borrow)
    assert callable(facade.borrow)
    assert callable(facade.return_book)
    assert callable(facade.renew)
    assert callable(facade.get_loan)
    assert callable(facade.get_reservation_choices)

def test_circulation_summary_coordinates_subsystems(app):
    from database import get_db

    with app.app_context():
        db = get_db()

        book = db.execute(
            "SELECT id, title, total_copies "
            "FROM books ORDER BY id LIMIT 1"
        ).fetchone()

        assert book is not None

        facade = LibraryCirculationFacade()
        summary = facade.circulation_summary(book["id"])

        assert summary["book_id"] == book["id"]
        assert summary["title"] == book["title"]
        assert summary["total_copies"] == book["total_copies"]
        assert summary["available_copies"] >= 0
        assert summary["active_loans"] >= 0
        assert summary["waiting_reservations"] >= 0
