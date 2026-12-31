# EBLG443 — Proje Değişikliği 2 teslim kontrolü

Teslim dalı `proje-degisikligi-2`, önceki teslim etiketi `proje-2-final`. Etiket yerel düzeltmeleri içermez.

## Yerel doğrulama — 31 Aralık 2026

- Windows ortamında mevcut sanal ortamla `python -m pytest -q` çalıştırıldı. 449 test geçti (536,13 saniye).
- `pip check` bağımlılık sorunu bildirmedi. Geçici SQLite veritabanında Flask test istemcisiyle `init-db`, `seed-demo`, `demo-accounts` ve `check-db` başarılı oldu. `init-db` ve `check-db` ikinci kez çalıştırıldı. Giriş sayfası HTTP 200 döndürdü.
- Yeni bir ortama paket kurulumu, canlı dış kataloglar ve tarayıcı senaryoları bu kontrolde yeniden denenmedi.

## Kontrol adımları

1. [Kurulum kılavuzuna](KURULUM.md) göre ortamı hazırlayın. Mevcut veritabanını yedekleyin. `check-db` sonucunu inceleyin.
2. [Kalıp haritasındaki](KALIP_HARITASI.md) yedi rol eşlemesini sınıf diyagramlarıyla karşılaştırın.
3. Yönetici hesabıyla yerel CSV’den kitap alın. Adını değiştirip geri alma ve yineleme sonuçlarını karşılaştırın.
4. Dolaşım özetindeki stok ve aktif ödünç sayılarını kontrol edin. Kataloğu filtreleyip CSV satırlarını aynı filtreye uyan kayıtlarla karşılaştırın.
5. Proje kökünde `python -m pytest -q` komutunu sanal ortamda çalıştırın. Ardından `git diff --check` ile boşluk hatalarını denetleyin.

[PDF raporu](Proje_Degisikligi_2_Raporu.pdf) · [Test kayıtları](TEST.md) · [Yapay zekâ kullanım beyanı](../README.md#yapay-zekâ-kullanım-beyanı)

---

## Arşiv — Proje Gelişimi 1

**EBLG443 — Tasarım Kalıpları · Hedef teslim 23 Kasım 2026**

### Sürüm ve kapsam

Teslim, yerel develop dalındaki f81a939 temel alınarak 20 Kasım 2026 tarihinde hazırlandı. V2 geliştirme tabanında mevcut özellikler korundu. Değişiklikler Türkçe Tasarım Kalıpları ekranına, kaynakla eşlenen UML’ye ve akademik teslim belgelerine odaklandı. Çalışma öncesi main ve develop geçmişinin tam Git yedeği alınıp doğrulandı.

| Kontrol | Sonuç |
| --- | --- |
| Yönetici ve üye doğrulaması | Giriş, çıkış, rol izinleri ve kayıt sahipliği pytest ile doğrulandı. |
| Temel kütüphane işlemleri | Kitap ve üye yönetimi, ödünç, iade, rezervasyon ve uygulama içi bildirim çalıştırıldı. |
| Dört kalıp | Fabrika ürünü, dış veri uyarlaması, ceza stratejisi ve Observer iade bildirimi gerçek kodla doğrulandı. |
| SQLite | Yeni veritabanı kurulumu, tekrarlanabilir demo komutları, bütünlük, yabancı anahtarlar ve mevcut veri geçişi test edildi. |
| Otomatik testler | 410 geçti, 0 başarısız, 0 hata, 0 atlandı (172,51 saniye). |
| Chromium | 137 kontrol başarılı, beklenmeyen JavaScript hatası yok. Ayrı eğitim gösteriminde dört sonuç görüldü. |
| UML ve belgeler | Dört sınıf diyagramı ile üç mimari çizim Mermaid’de oluşturuldu. Kaynak eşleme kontrolü ve depo içi bağlantı kontrolü tamamlandı. |
| ZIP | Dosya bütünlüğü, zorunlu teslim içeriği, hassas dosya ve değer kontrolü, arşivden çıkartılan kaynakta demo kurulumu ve giriş doğrulandı. |
| GitHub | Yerel depo hazır. Uzak depo tanımlı değildi ve yayın doğrulanmadı. |

### Sınırlar

- Canlı Google Books ve Open Library aramasında bağlantı kurulamadı. Adapter dönüşümü ve kayıt akışı taklit cevaplarla sınandı.
- Temiz kaynak kopyası kurulu Python bağımlılıkları ile doğrulandı. Yeni sanal ortamda paket kaynağından Flask indirilemedi.
- Linux/macOS, fiziksel telefon ve uzak GitHub klonu denenmedi. Gösterim için Türkçe senaryo ve gerçek ekran görüntüleri hazırlandı.

[Kurulum](KURULUM.md) · [Test raporu](TEST.md) · [Tasarım kalıpları](TASARIM_KALIPLARI.md) · [Sunum senaryosu](DEMO.md) · [GitHub yayınlama](GITHUB_YAYINLAMA.md)
