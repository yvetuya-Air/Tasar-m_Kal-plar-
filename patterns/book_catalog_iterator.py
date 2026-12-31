"""Kitap katalogu icin Iterator tasarim kalibi."""

from services import book_service


# GoF ConcreteIterator: Python Iterator protokolü (__iter__, __next__) ile sayfalı gezinme.
class BookCatalogIterator:
    """Sayfalanmis kitap katalogunda gezinmeyi saglar."""

    def __init__(self, query="", filters=None):
        self._query = query
        self._filters = dict(filters or {})
        self._next_page = 1
        self._buffer = iter(())
        self._finished = False

    def __iter__(self):
        return self

    def __next__(self):
        while True:
            try:
                return next(self._buffer)
            except StopIteration:
                pass

            if self._finished:
                raise StopIteration

            rows, count, page, pages = book_service.search_books(
                self._query,
                self._next_page,
                self._filters
            )

            if not rows or page != self._next_page:
                self._finished = True
                raise StopIteration

            self._buffer = iter(rows)
            self._finished = page >= pages
            self._next_page = page + 1


# GoF ConcreteAggregate: her dolaşım için bağımsız ConcreteIterator oluşturur.
class BookCatalog:
    """Bagimsiz iterator nesneleri olusturan koleksiyon."""

    def __init__(self, query="", filters=None):
        self._query = query
        self._filters = dict(filters or {})

    def __iter__(self):
        return BookCatalogIterator(
            self._query,
            self._filters
        )
