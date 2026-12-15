import re
import sqlite3
import pytest
from test_books import app, admin, form, post, signed_in
from database import get_db
from patterns.adapter import PAGE_SIZE, BookProviderError
from patterns.csv_catalog_adapter import CsvCatalogAdapter
from patterns.command import BookEditCommand, HistoryConflict
from services import book_service as books


@pytest.mark.parametrize('encoding', ['utf-8', 'utf-8-sig'])
def test_csv(tmp_path, encoding):
    path = tmp_path / 'catalog.csv'
    header = 'title,author,isbn,description\n'
    rows = [f'İz {i},Ada,978-0-306-40615-7,"a,b"\n' for i in range(PAGE_SIZE + 1)]
    path.write_text(header + ''.join(rows) + rows[0], encoding=encoding)
    provider = CsvCatalogAdapter(path)
    page = provider.search_page(title='iz', isbn='0306406152')
    assert len(page.books) == PAGE_SIZE and page.has_next
    assert not provider.search_page(author='Ada', page=2).has_next
    book = page.books[0]
    assert book.isbn == '9780306406157' and book.description == 'a,b'
    path.write_text(header + ''.join(reversed(rows)), encoding=encoding)
    assert provider.get_book(book.source_id) == book
    with pytest.raises(ValueError):
        provider.search_page(title='iz', page=0)


@pytest.mark.parametrize('data', [None, b'title\n', b'\xff', b'title,author,isbn\n"oops'])
def test_invalid_csv(tmp_path, data):
    path = tmp_path / 'source'
    if data is not None:
        path.write_bytes(data)
    with pytest.raises(BookProviderError):
        CsvCatalogAdapter(path).search_books(title='a')


def test_csv_rows(tmp_path):
    path = tmp_path / 'source'
    path.write_bytes(b'title,author,isbn\nA,,123\nA,B\nA,B,C,D\n,B,C\n')
    book, = CsvCatalogAdapter(path).search_books(title='a')
    assert book.isbn == '' and len(book.warnings) == 2


def test_csv_routes(app, admin):
    data = dict(source='csv', title='Pusula', path='invalid')
    result = post(admin, '/kitaplar/google', data)
    source_id = re.search(rb'name="source_id" value="([a-f0-9]+)"', result.data)[1].decode()
    data.update(source_id=source_id)
    assert b'Pusula' in post(admin, '/kitaplar/google/aktar', data).data
    member = signed_in(app, 'member')
    for path in ['/kitap-kesfet', '/kitap-kesfet/ayrinti', '/kitaplar/google/aktar', '/kitaplar/1/gecmis/undo']:
        assert post(member, path, data).status_code == 403
    app.config['CSV_CATALOG_PATH'] = 'missing.csv'
    assert post(admin, '/kitaplar/google', data).status_code == 502


def test_command():
    calls = []

    class Receiver:
        def replace(self, old, new):
            calls.append((old, new))

    cmd = BookEditCommand(Receiver(), ('A',), ('B',))
    cmd.execute()
    cmd.undo()
    cmd.redo()
    assert calls == [(('A',), ('B',)), (('B',), ('A',)), (('A',), ('B',))]


def test_history_http(app, admin):
    assert post(admin, '/kitaplar/ekle', form()).status_code == 302
    with app.app_context():
        key = get_db().execute('SELECT max(id) FROM books').fetchone()[0]
    base = f'/kitaplar/{key}'

    def version():
        page = admin.get(base + '/duzenle')
        return re.search(rb'name="history_version" value="([^"]+)"', page.data)[1].decode()

    old = version()
    data = form(title='B', author='Ada', description='Yeni', total_copies='4', history_version=old)
    assert post(admin, base + '/duzenle', data).status_code == 302
    assert post(admin, base + '/duzenle', data).status_code == 409
    token = version()
    assert post(admin, base + '/gecmis/undo', dict(history_version=token)).status_code == 302
    assert post(admin, base + '/gecmis/undo', dict(history_version=token)).status_code == 409
    with app.app_context():
        book = books.get_book(key)
        assert books.metadata(book) == ('Yeni Kitap', form()['author'], None)
        assert book.total_copies == 4
    assert post(admin, base + '/gecmis/redo', dict(history_version=version())).status_code == 302
    with app.app_context():
        assert books.metadata(books.get_book(key)) == ('B', 'Ada', 'Yeni')


def test_stacks_and_isolation(app):
    with app.app_context():
        db = get_db()
        key = books.save_book(form(), 1).id

        def move(action, user=1):
            books.change_history(key, user, action, books.command_manager(key, user).version)
            return books.get_book(key).title

        for title in ('B', 'C'):
            books.save_book(form(title=title), 1, key)
        assert move('undo') == 'B'
        assert move('undo') == 'Yeni Kitap'
        assert move('redo') == 'B'
        books.save_book(form(title='D'), 1, key)
        with pytest.raises(HistoryConflict):
            move('redo')
        with db:
            other = db.execute("INSERT INTO users(username,password_hash,role) VALUES('other','x','admin')").lastrowid
        with pytest.raises(HistoryConflict):
            move('undo', other)
        books.save_book(form(title='E'), other, key)
        with pytest.raises(HistoryConflict):
            move('undo')
        assert move('undo', other) == 'D'
        with db:
            db.execute("UPDATE books SET title='External' WHERE id=?", (key,))
        with pytest.raises(HistoryConflict):
            move('redo', other)
        assert books.get_book(key).title == 'External'


def test_rollback(app):
    with app.app_context():
        db = get_db()
        key = books.save_book(form(), 1).id
        books.save_book(form(title='B'), 1, key)
        version = books.command_manager(key, 1).version
        db.execute("""CREATE TRIGGER fail_log BEFORE INSERT ON activity_logs
                      BEGIN SELECT RAISE(ABORT,'fail'); END""")
        with pytest.raises(sqlite3.IntegrityError):
            books.change_history(key, 1, 'undo', version)
        assert books.get_book(key).title == 'B'
        assert books.command_manager(key, 1).version == version
        assert not db.execute('PRAGMA foreign_key_check').fetchall()
