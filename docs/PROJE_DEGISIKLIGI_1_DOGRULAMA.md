# Proje Değişikliği 1 — Doğrulama Senaryoları

## Amaç
Bu belge, Adapter ve Command tasarım kalıplarının uygulamadaki
işlevlerini ve test adımlarını açıklar.

## 1. Adapter — Yerel CSV Kataloğu

Adapter kalıbı, CSV dosyasındaki kitap bilgilerini mevcut
BookDataProvider arayüzüne uygun hale getirir.

Test senaryosu:
1. Yönetici hesabıyla giriş yapın.
2. Kitaplar > Kitap Keşfet sayfasını açın.
3. Yerel CSV kaynağını seçin.
4. Pusula kelimesini arayın.
5. Kitabı içe aktarın ve kaydedin.
6. Kitabın kütüphane listesinde yer aldığını kontrol edin.

Adapter ve Factory Method farkı:
Adapter mevcut veriyi ortak bir arayüze dönüştürür.
Factory Method nesne oluşturma sürecini düzenler.

## 2. Command — Geri Al ve Yinele

Command kalıbı kitap düzenleme işlemlerini komut nesneleri
olarak temsil eder.

Test senaryosu:
1. Yönetici hesabıyla bir kitabı açın.
2. Kitabın başlığını değiştirip kaydedin.
3. Düzenleme sayfasını yeniden açın.
4. Geri Al düğmesini kullanın.
5. Eski başlığın geri geldiğini kontrol edin.
6. Yinele düğmesiyle yeni başlığı geri getirin.

Command ve Memento farkı:
Command işlemleri execute, undo ve redo davranışlarıyla yönetir.
Memento ise nesnenin durumunu saklamaya odaklanır.

## 3. Otomatik Testler

Komut:

python -m pytest -q tests/test_project_change.py -p no:cacheprovider

Testler CSV okuma, veri doğrulama, erişim izinleri,
geri alma, yineleme ve geçmiş çakışmalarını kapsar.

## 4. Teslim Kontrolü

- Adapter ve Command kaynak kodları GitHub üzerinde bulunmalıdır.
- Otomatik testler başarılı olmalıdır.
- En az iki farklı takvim gününde gerçek commit bulunmalıdır.
- Bir sayfalık açıklama PDF dosyası Sanal Kampüs'e yüklenmelidir.
