"""İşaretli gösterim veritabanı için iki yerel deneme hesabı."""
from werkzeug.security import generate_password_hash

DEMO_ADMIN_PASSWORD = 'DemoYonetici!2026'
DEMO_MEMBER_PASSWORD = 'DemoUye!2026'


def prepare_demo_accounts(db):
    with db:
        db.execute('BEGIN IMMEDIATE')
        if not db.execute("SELECT 1 FROM activity_logs WHERE action='demo_seed'").fetchone():
            raise ValueError('Önce boş veritabanında seed-demo komutunu çalıştırın.')
        if db.execute("SELECT 1 FROM activity_logs WHERE action='demo_auth_seed'").fetchone():
            return False
        admin = db.execute("SELECT * FROM users WHERE username='demo_yonetici'").fetchone()
        member = db.execute("SELECT * FROM members WHERE email='ogrenci@example.invalid'").fetchone()
        if not admin or admin['role'] != 'admin' or not member or member['user_id'] is not None or db.execute("SELECT 1 FROM users WHERE username='demo_uye'").fetchone():
            raise ValueError('Gösterim hesapları beklenen durumda değil; mevcut hesaplar değiştirilmedi.')
        db.execute('UPDATE users SET password_hash=? WHERE id=?',
                   (generate_password_hash(DEMO_ADMIN_PASSWORD), admin['id']))
        cursor = db.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',
                            ('demo_uye', generate_password_hash(DEMO_MEMBER_PASSWORD), 'member'))
        db.execute('UPDATE members SET user_id=? WHERE id=?', (cursor.lastrowid, member['id']))
        db.execute("INSERT INTO activity_logs(user_id,action,details) VALUES(?,'demo_auth_seed','Yerel gösterim hesapları hazırlandı; gerçek kullanım için değildir.')", (admin['id'],))
    return True
