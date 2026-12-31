"""Kitap başına son düzenleyicinin kalıcı geri alma geçmişi."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
from typing import Protocol
from uuid import uuid4


# GoF Receiver sözleşmesi: komutun kullandığı üst veri güncelleme işlemi.
class MetadataReceiver(Protocol):
    def replace(self, expected: tuple, values: tuple) -> None: ...


# GoF Command: yürütme, geri alma ve yineleme için ortak sözleşme.
class Command(ABC):
    @abstractmethod
    def execute(self): ...

    @abstractmethod
    def undo(self): ...

    @abstractmethod
    def redo(self): ...


# GoF ConcreteCommand: alıcıyı ve önceki/sonraki değerleri saklar.
@dataclass(frozen=True)
class BookEditCommand(Command):
    receiver: MetadataReceiver
    before: tuple
    after: tuple

    def execute(self):
        self.receiver.replace(self.before, self.after)

    def undo(self):
        self.receiver.replace(self.after, self.before)

    def redo(self):
        self.execute()


class HistoryConflict(ValueError):
    pass


# GoF Invoker: komutları çalıştırır ve iki geçmiş yığınını yönetir.
class BookCommandManager:
    """Çağıran servis BEGIN IMMEDIATE ile okuma ve yazmayı birlikte kilitler."""

    def __init__(self, db, receiver, user_id):
        self.db = db
        self.receiver = receiver
        self.user_id = user_id
        self.undo_stack = []
        self.redo_stack = []
        row = db.execute('SELECT * FROM book_history WHERE book_id=?', (receiver.book_id,)).fetchone()
        self.version = row['version'] if row else '0'
        if row and row['user_id'] == user_id:
            for stack, key in ((self.undo_stack, 'undo_json'), (self.redo_stack, 'redo_json')):
                for before, after in json.loads(row[key]):
                    stack.append(BookEditCommand(receiver, tuple(before), tuple(after)))

    def check(self, version):
        if version != self.version:
            raise HistoryConflict('Kitap değişti. Sayfayı yenileyin.')

    def execute(self, before, after):
        command = BookEditCommand(self.receiver, before, after)
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()
        self._save()

    def undo(self):
        self._move(self.undo_stack, self.redo_stack, 'undo')

    def redo(self):
        self._move(self.redo_stack, self.undo_stack, 'redo')

    def _move(self, source, target, action):
        if not source:
            raise HistoryConflict('Bu işlem için geçmiş yok.')
        getattr(source[-1], action)()
        target.append(source.pop())
        self._save()

    def _save(self):
        def encode(stack):
            return json.dumps([(c.before, c.after) for c in stack[-30:]], ensure_ascii=False)

        self.version = uuid4().hex
        self.db.execute(
            'INSERT OR REPLACE INTO book_history(book_id,user_id,version,undo_json,redo_json) VALUES(?,?,?,?,?)',
            (self.receiver.book_id, self.user_id, self.version, encode(self.undo_stack), encode(self.redo_stack)),
        )
