# Proje Değişikliği 1 — Doğrulama Rehberi

## Adapter
Yerel CSV kataloğu BookDataProvider arayüzüne uyarlanır.
Yönetici, Kitap Keşfet ekranından Yerel CSV kaynağını seçer.
Pusula kelimesi aranır ve bulunan kitap içe aktarılır.

## Command
Yönetici bir kitabın başlığını düzenleyip kaydeder.
Geri Al ile önceki başlığa dönülür.
Yinele ile yeni başlık tekrar uygulanır.

## Otomatik Test
python -m pytest -q tests/test_project_change.py -p no:cacheprovider

## Kalıpların Farkı
Adapter veri kaynaklarının arayüz uyumsuzluğunu çözer.
Factory Method nesne oluşturma işlemini düzenler.
Command işlemleri execute, undo ve redo ile yönetir.
Memento nesne durumunun saklanmasına odaklanır.
