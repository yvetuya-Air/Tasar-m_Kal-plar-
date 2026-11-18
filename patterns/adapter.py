"""Nesne adaptörü: Google Books, BookDataProvider sözleşmesine uyarlanır."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
import re
from urllib.parse import urlunsplit, parse_qsl, urlencode
from models.urls import http_url_parts
from models.isbn import normalize_isbn, valid_isbn
from services.google_books_api import GoogleBooksAPI, BookProviderError


@dataclass(frozen=True)
class BookImportData:
    source_id: str
    title: str
    author: str
    isbn: str
    thumbnail: str | None
    warnings: tuple[str, ...]

    def to_form(self):
        return {'title':self.title, 'author':self.author, 'isbn':self.isbn,
                'book_type':'physical','total_copies':1,'category_id':'',
                'shelf_location':'','file_url':''}


class BookDataProvider(ABC):
    @abstractmethod
    def search_books(self, *, title='', author='', isbn='') -> list[BookImportData]:
        """İç uygulama biçiminde arama sonuçları."""

    @abstractmethod
    def get_book(self, source_id) -> BookImportData:
        """Seçilen kaydın düzenlenebilir iç biçimi."""


def safe_thumbnail(value):
    parts=http_url_parts(value)
    if parts is None or parts.hostname not in ('books.google.com','books.googleusercontent.com') or parts.port is not None:
        return None
    query = urlencode([(k,v) for k,v in parse_qsl(parts.query) if k.lower() != 'key'])
    return urlunsplit(('https',parts.netloc,parts.path,query,''))


class GoogleBooksAdapter(BookDataProvider):
    def __init__(self, api: GoogleBooksAPI):
        self.api = api

    def search_books(self, *, title='', author='', isbn=''):
        values = [str(value).strip() for value in (title,author,isbn)]
        if not any(values) or any(len(value)>200 for value in values):
            raise ValueError('En az bir arama alanı doldurun; her alan en fazla 200 karakter olmalıdır.')
        title, author, isbn = values
        terms = []
        for prefix,value in (('intitle',title),('inauthor',author)):
            if value:
                # Kullanıcı girdisi ek Google sorgu işleçleri oluşturamaz.
                clean = value.replace('"',' ').replace(':',' ')
                terms.append(f'{prefix}:"{clean}"')
        if isbn:
            isbn = normalize_isbn(isbn)
            if not valid_isbn(isbn):
                raise ValueError('Arama için geçerli bir ISBN-10 veya ISBN-13 girin.')
            terms.append('isbn:'+isbn)
        payload = self.api.search_volumes(' '.join(terms))
        items = payload.get('items', [])
        if not isinstance(items,list):
            raise BookProviderError('Google Books sonuç listesi geçersiz.', 'invalid_response')
        if not items and payload.get('totalItems') != 0:
            raise BookProviderError('Google Books sonuç listesi eksik.', 'invalid_response')
        results = []
        seen = set()
        for item in items[:12]:
            if not isinstance(item,dict) or not isinstance(item.get('id'),str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',item['id']):
                continue
            if item['id'] not in seen:
                results.append(self.adapt(item))
                seen.add(item['id'])
        if items and not results:
            raise BookProviderError('Google Books kullanılabilir bir kitap kaydı döndürmedi.', 'invalid_response')
        return results

    def get_book(self, source_id):
        payload = self.api.get_volume(source_id)
        if payload.get('id') != source_id:
            raise BookProviderError('Google Books kayıt kimliği doğrulanamadı.', 'invalid_response')
        return self.adapt(payload)

    def adapt(self, item):
        info = item.get('volumeInfo')
        warnings = []
        if not isinstance(info,dict):
            info = {}
        title = info.get('title')
        title = title.strip() if isinstance(title,str) else ''
        authors = info.get('authors')
        author = ', '.join(name.strip() for name in authors if isinstance(name,str) and name.strip()) if isinstance(authors,list) else ''
        identifiers = info.get('industryIdentifiers')
        isbns = {}
        for identifier in identifiers if isinstance(identifiers,list) else []:
            if not isinstance(identifier,dict) or not isinstance(identifier.get('identifier'),str):
                continue
            value = normalize_isbn(identifier['identifier'])
            kind = identifier.get('type')
            if kind in ('ISBN_13','ISBN_10') and valid_isbn(value) and len(value)==(13 if kind=='ISBN_13' else 10):
                isbns[kind] = value
        isbn = isbns.get('ISBN_13',isbns.get('ISBN_10',''))
        for value,message in ((title,'Başlık eksik; kaydetmeden önce doldurun.'),(author,'Yazar eksik; kaydetmeden önce doldurun.'),(isbn,'Geçerli ISBN bulunamadı; isterseniz elle ekleyin.')):
            if not value:
                warnings.append(message)
        if len(title)>200 or len(author)>160:
            warnings.append('Başlık veya yazar alanı çok uzun; kaydetmeden önce kısaltın.')
        links = info.get('imageLinks')
        thumbnail = safe_thumbnail(links.get('thumbnail') or links.get('smallThumbnail')) if isinstance(links,dict) else None
        return BookImportData(item['id'],title,author,isbn,thumbnail,tuple(warnings))
