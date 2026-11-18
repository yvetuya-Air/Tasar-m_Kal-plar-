"""Yalnızca açık komutla yüklenen, gerçek kullanıcı içermeyen gösterim verileri."""
from datetime import date, timedelta
import secrets
from werkzeug.security import generate_password_hash


def seed_demo(db):
    # Kısmi veya gerçek veriye gösterim kaydı karıştırılmaz.
    with db:
        db.execute('BEGIN IMMEDIATE')
        if db.execute("SELECT 1 FROM activity_logs WHERE action='demo_seed'").fetchone():
            return False
        tables = ('users','members','books','categories','loans','reservations','notifications','activity_logs')
        if any(db.execute(f'SELECT 1 FROM {table} LIMIT 1').fetchone() for table in tables):
            raise ValueError('Gösterim verileri yalnızca boş veritabanına yüklenebilir.')
        today = date.today()
        # Rastgele parola saklanmaz veya yayımlanmaz; giriş üçüncü aşamadadır.
        db.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',
                   ('demo_yonetici', generate_password_hash(secrets.token_urlsafe(32)), 'admin'))
        for name, email, kind in [('Demo Öğrenci','ogrenci@example.invalid','student'),
                                 ('Demo Öğretmen','ogretmen@example.invalid','teacher'),
                                 ('Demo Normal Üye','uye@example.invalid','standard')]:
            db.execute('INSERT INTO members(full_name,email,member_type) VALUES(?,?,?)', (name,email,kind))
        db.execute("INSERT INTO categories(name) VALUES('Gösterim Koleksiyonu')")
        db.execute("INSERT INTO books(title,author,category_id,book_type,total_copies,shelf_location) VALUES('Demo Fiziksel Kitap','Gösterim Yazarı',1,'physical',1,'A-01')")
        db.execute("INSERT INTO books(title,author,category_id,book_type,total_copies,file_url) VALUES('Demo E-Kitap','Gösterim Yazarı',1,'ebook',2,'https://example.invalid/demo.pdf')")
        db.execute('INSERT INTO loans(book_id,member_id,borrowed_on,due_on) VALUES(1,1,?,?)',
                   ((today-timedelta(days=20)).isoformat(),(today-timedelta(days=6)).isoformat()))
        db.execute('INSERT INTO loans(book_id,member_id,borrowed_on,due_on,returned_on) VALUES(2,3,?,?,?)',
                   ((today-timedelta(days=10)).isoformat(),(today+timedelta(days=4)).isoformat(),today.isoformat()))
        db.execute('INSERT INTO reservations(book_id,member_id) VALUES(1,2)')
        db.execute("INSERT INTO notifications(member_id,message) VALUES(2,'Gösterim bildirimi: Bu kayıt gerçek bir kullanılabilirlik olayı değildir.')")
        db.execute("INSERT INTO activity_logs(user_id,action,details) VALUES(1,'demo_seed','Gerçek işlem değildir: gösterim veri kümesi yüklendi.')")
    return True
