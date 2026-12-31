"""Kutuphane dolasim islemleri icin Facade tasarim kalibi."""

from services import book_service
from services import loan_service
from services import reservation_service
from services.validation import record_id


# GoF Facade: book_service, loan_service ve reservation_service alt sistemlerini koordine eder.
class LibraryCirculationFacade:
    """Kutuphane alt sistemlerine basit bir arayuz saglar."""

    def prepare_borrow(self):
        """Odunc alma seceneklerini getirir."""
        return loan_service.borrowing_choices()

    def borrow(self, book_id, member_id, due_on, user_id):
        """Kitap odunc alma islemini gerceklestirir."""
        return loan_service.borrow_book(
            book_id, member_id, due_on, user_id
        )

    def return_book(self, loan_id, user_id):
        """Kitap iade islemini gerceklestirir."""
        return loan_service.return_loan(loan_id, user_id)

    def renew(self, loan_id, user):
        """Odunc suresini uzatir."""
        return loan_service.renew_loan(loan_id, user)

    def get_loan(self, loan_id):
        """Odunc kaydinin detaylarini getirir."""
        return loan_service.loan_details(loan_id)

    def get_reservation_choices(self):
        """Rezervasyon seceneklerini getirir."""
        return reservation_service.choices()

    def circulation_summary(self, book_id):
        """Uc alt sistemin bilgilerini tek bir ozette birlestirir."""

        book_id = record_id(book_id, "Kitap")

        book = book_service.get_book_inventory(book_id)

        if book is None:
            raise LookupError("Kitap bulunamadi.")

        active_loans = loan_service.count_active_loans(book_id)

        waiting_reservations = (
            reservation_service.count_waiting_reservations(book_id)
        )

        return {
            "book_id": book["id"],
            "title": book["title"],
            "total_copies": book["total_copies"],
            "available_copies": book["available_copies"],
            "active_loans": active_loans,
            "waiting_reservations": waiting_reservations,
        }
