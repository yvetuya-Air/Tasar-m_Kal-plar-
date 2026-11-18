"""SQLite bağlantı yaşam döngüsü ve kurulum komutları."""
import sqlite3
import sys
from pathlib import Path
import click
from flask import current_app, g


def echo_tr(message):
    """Yönlendirilmiş Windows terminallerinde Türkçe UTF-8 çıktı."""
    stream = sys.stdout
    try:
        message.encode(stream.encoding or 'utf-8')
    except UnicodeEncodeError:
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    click.echo(message, file=stream)


def get_db():
    if 'db' not in g:
        path = Path(current_app.config['DATABASE'])
        path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path, timeout=10)
        g.db.row_factory = sqlite3.Row
        g.db.create_function('tr_fold', 1, turkish_fold, deterministic=True)
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


def turkish_fold(value):
    return (value or '').translate(str.maketrans({'I': 'ı', 'İ': 'i'})).casefold()


def close_db(error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db=get_db()
    db.executescript(Path(__file__).with_name('schema.sql').read_text(encoding='utf-8'))
    # Aşama 10: mevcut hesapları silmeden oturum iptal sürümünü ekle.
    with db:
        db.execute('BEGIN IMMEDIATE')
        columns={row['name'] for row in db.execute('PRAGMA table_info(users)')}
        if 'session_version' not in columns:
            db.execute("ALTER TABLE users ADD COLUMN session_version INTEGER NOT NULL DEFAULT 0 CHECK(typeof(session_version)='integer' AND session_version>=0)")
        book_columns = {row['name'] for row in db.execute('PRAGMA table_info(books)')}
        for name, sql_type in (('cover_url', 'TEXT'), ('description', 'TEXT'),
                               ('publisher', 'TEXT'), ('publication_year', 'INTEGER'),
                               ('language', 'TEXT')):
            if name not in book_columns:
                db.execute(f'ALTER TABLE books ADD COLUMN {name} {sql_type}')


def init_app(app):
    app.teardown_appcontext(close_db)

    @app.cli.command('demo-accounts')
    def demo_accounts_command():
        from services.demo_accounts import prepare_demo_accounts
        try:
            created = prepare_demo_accounts(get_db())
        except ValueError as error:
            raise click.ClickException(str(error)) from error
        echo_tr('Yerel gösterim hesapları hazırlandı.' if created else 'Gösterim hesapları zaten mevcut; parolalar değiştirilmedi.')

    @app.cli.command('init-db')
    def init_command():
        init_db()
        echo_tr('Veritabanı hazırlandı; mevcut kayıtlar korundu.')

    @app.cli.command('seed-demo')
    def seed_command():
        from seed import seed_demo
        init_db()
        try:
            created = seed_demo(get_db())
        except ValueError as error:
            raise click.ClickException(str(error)) from error
        echo_tr('Gösterim verileri eklendi.' if created else 'Gösterim verileri zaten mevcut.')

    @app.cli.command('check-db')
    def check_command():
        db = get_db()
        if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or db.execute('PRAGMA foreign_key_check').fetchall():
            raise click.ClickException('Bütünlük kontrolü başarısız.')
        echo_tr('Veritabanı bütünlüğü ve yabancı anahtarlar geçerli.')
