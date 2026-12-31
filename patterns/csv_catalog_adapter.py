"""Yerel CSV kataloğunu ortak kitap arayüzüne uyarlar."""
import csv
import hashlib
import json
import re
from pathlib import Path

from database import turkish_fold
from models.isbn import isbn_variants, normalize_isbn, valid_isbn
from patterns.adapter import (
    PAGE_SIZE, BookDataProvider, BookImportData, BookProviderError, BookSearchPage,
    import_warnings, publication_year, safe_thumbnail, search_fields,
)


# GoF Adapter: csv.DictReader (Adaptee) kayıtlarını BookDataProvider (Target) biçimine uyarlar.
class CsvCatalogAdapter(BookDataProvider):
    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)

    def _read_books(self):
        seen = set()
        try:
            with self.csv_path.open(encoding='utf-8-sig', newline='') as stream:
                reader = csv.DictReader(stream, strict=True)
                fields = reader.fieldnames or []
                if (not {'title', 'author', 'isbn'} <= set(fields)
                        or len(fields) != len(set(fields)) or '' in fields):
                    raise BookProviderError('CSV başlıklarını kontrol edin (title, author, isbn).', 'invalid_response')
                for row in reader:
                    if None in row or None in row.values() or any('\x00' in v for v in row.values()):
                        continue
                    row = {key: value.strip() for key, value in row.items()}
                    if not row['title']:
                        continue
                    # Satır sırası değişse bile aynı kayıt seçilir.
                    digest = hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()
                    if digest not in seen:
                        seen.add(digest)
                        yield self.adapt(digest, row)
        except (OSError, UnicodeError, csv.Error) as exc:
            raise BookProviderError('Yerel CSV kataloğu okunamadı.', 'invalid_response') from exc

    @staticmethod
    def adapt(source_id, row):
        isbn = normalize_isbn(row['isbn'])
        if not valid_isbn(isbn):
            isbn = ''
        date = row.get('publication_date', '')
        return BookImportData(
            source_id, row['title'], row['author'], isbn,
            safe_thumbnail(row.get('thumbnail') or row.get('cover_url', '')),
            import_warnings(row['title'], row['author'], isbn),
            description=row.get('description', ''), publisher=row.get('publisher', ''),
            publication_year=publication_year(row.get('publication_year') or date),
            language=row.get('language', ''), publication_date=date,
        )

    def search_page(self, *, title='', author='', isbn='', page=1):
        title, author, isbn = search_fields(title, author, isbn)
        if type(page) is not int or page < 1:
            raise ValueError('Sayfa numarası geçersiz.')
        start = (page - 1) * PAGE_SIZE
        matches = []
        for book in self._read_books():
            if (turkish_fold(title) in turkish_fold(book.title)
                    and turkish_fold(author) in turkish_fold(book.author)
                    and (not isbn or book.isbn in isbn_variants(isbn))):
                if start:
                    start -= 1
                elif len(matches) == PAGE_SIZE:
                    return BookSearchPage(tuple(matches), True)
                else:
                    matches.append(book)
        return BookSearchPage(tuple(matches))

    def search_books(self, *, title='', author='', isbn=''):
        return list(self.search_page(title=title, author=author, isbn=isbn).books)

    def get_book(self, source_id):
        if not isinstance(source_id, str) or not re.fullmatch('[0-9a-f]{64}', source_id):
            raise BookProviderError('Geçersiz CSV kayıt kimliği.', 'invalid_id')
        for book in self._read_books():
            if book.source_id == source_id:
                return book
        raise BookProviderError('CSV kaydı artık bulunamadı.', 'not_found')
