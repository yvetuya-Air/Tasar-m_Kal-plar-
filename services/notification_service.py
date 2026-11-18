"""Observer abonelerini yükler; bildirim yazmalarında dış işlemi korur."""
from patterns.observer import BookAvailabilitySubject, MemberObserver
from database import get_db


class NotificationService:
    def __init__(self, db):
        self.db = db

    def _require_transaction(self):
        if not self.db.in_transaction:
            raise RuntimeError('Bildirim oluşturma açık SQLite işlemi gerektirir.')

    def publish_availability(self, book_id):
        self._require_transaction()
        book = self.db.execute('SELECT title,available_copies FROM book_inventory WHERE id=?',(book_id,)).fetchone()
        if book is None or book['available_copies'] <= 0:
            return 0
        subject = BookAvailabilitySubject(book_id,book['title'])
        rows = self.db.execute("SELECT r.id FROM reservations r JOIN members m ON m.id=r.member_id LEFT JOIN users u ON u.id=m.user_id WHERE r.book_id=? AND r.status IN ('active','notified') AND m.is_active=1 AND (u.id IS NULL OR u.is_active=1) ORDER BY r.created_at,r.id",(book_id,)).fetchall()
        for row in rows:
            subject.attach(MemberObserver(row['id'],self))
        return subject.notify()

    def notify_reserved_member(self, reservation_id, book_id, title):
        self._require_transaction()
        row = self.db.execute("SELECT r.member_id FROM reservations r JOIN members m ON m.id=r.member_id LEFT JOIN users u ON u.id=m.user_id JOIN book_inventory b ON b.id=r.book_id WHERE r.id=? AND r.book_id=? AND r.status IN ('active','notified') AND m.is_active=1 AND (u.id IS NULL OR u.is_active=1) AND b.available_copies>0",(reservation_id,book_id)).fetchone()
        if row is None:
            return False
        message = f'“{title}” kitabı için kullanılabilir adet oluştu. Bu bildirim kitabı sizin için ayırmaz; ödünç işlemi güncel stok ve kronolojik bekleme sırasına bağlıdır.'
        cursor = self.db.execute('INSERT INTO notifications(member_id,reservation_id,message) SELECT ?,?,? WHERE NOT EXISTS(SELECT 1 FROM notifications WHERE reservation_id=?)',
                                 (row['member_id'],reservation_id,message,reservation_id))
        self.db.execute("UPDATE reservations SET status='notified' WHERE id=? AND status='active'",(reservation_id,))
        return cursor.rowcount == 1


def member_for_user(user_id):
    row = get_db().execute('SELECT id FROM members WHERE user_id=?',(user_id,)).fetchone()
    return row['id'] if row else None


def unread_count(user_id):
    member_id = member_for_user(user_id)
    return get_db().execute('SELECT COUNT(*) FROM notifications WHERE member_id=? AND is_read=0',(member_id,)).fetchone()[0]


def list_notifications(user_id, page=1):
    db = get_db()
    member_id = member_for_user(user_id)
    count = db.execute('SELECT COUNT(*) FROM notifications WHERE member_id=?',(member_id,)).fetchone()[0]
    pages = max(1,(count+19)//20)
    page = min(max(1,page),pages)
    rows = db.execute('SELECT * FROM notifications WHERE member_id=? ORDER BY created_at DESC,id DESC LIMIT 20 OFFSET ?', (member_id,(page-1)*20)).fetchall()
    return rows,count,page,pages


def mark_read(notification_id, user_id):
    db = get_db()
    with db:
        db.execute('BEGIN IMMEDIATE')
        member_id = member_for_user(user_id)
        row = db.execute('SELECT id FROM notifications WHERE id=? AND member_id=?',(notification_id,member_id)).fetchone()
        if row is None:
            raise LookupError('Bildirim bulunamadı.')
        db.execute('UPDATE notifications SET is_read=1 WHERE id=? AND member_id=?',(notification_id,member_id))
