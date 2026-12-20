
"""Facade pour les opérations de circulation de la bibliothèque."""

from services import loan_service
from services import reservation_service


class LibraryCirculationFacade:
    """Interface simplifiée pour les opérations de circulation."""

    def prepare_borrow(self):
        """Récupère les livres et membres admissibles."""
        return loan_service.borrowing_choices()

    def borrow(self, book_id, member_id, due_on, user_id):
        """Enregistre un emprunt avec les validations existantes."""
        return loan_service.borrow_book(
            book_id, member_id, due_on, user_id
        )

    def return_book(self, loan_id, user_id):
        """Enregistre un retour et ses conséquences."""
        return loan_service.return_loan(loan_id, user_id)

    def renew(self, loan_id, user):
        """Renouvelle un emprunt."""
        return loan_service.renew_loan(loan_id, user)

    def get_loan(self, loan_id):
        """Consulte les détails d'un emprunt."""
        return loan_service.loan_details(loan_id)

    def get_reservation_choices(self):
        """Consulte les choix disponibles pour une réservation."""
        return reservation_service.choices()


    def circulation_summary(self, book_id):
        """Kitabın ödünç ve rezervasyon durumunu birleştirir."""
        from database import get_db
        from services.validation import record_id

        book_id = record_id(book_id, 'Kitap')
        db = get_db()

        book = db.execute(
            "SELECT id, title, total_copies, available_copies "
            "FROM book_inventory WHERE id=?",
            (book_id,)
        ).fetchone()

        if book is None:
            raise LookupError("Kitap bulunamadı.")

        active_loans = db.execute(
            "SELECT COUNT(*) FROM loans "
            "WHERE book_id=? AND returned_on IS NULL",
            (book_id,)
        ).fetchone()[0]

        reservations = reservation_service.eligible_queue(
            db, book_id
        )

        return {
            "book_id": book["id"],
            "title": book["title"],
            "total_copies": book["total_copies"],
            "available_copies": book["available_copies"],
            "active_loans": active_loans,
            "waiting_reservations": len(reservations),
        }
