# Kütüphane Yönetim Sistemi

**EBLG443 — Tasarım Kalıpları · Proje Değişikliği 1 · Adapter ve Command**

## Proje hakkında ve amacı

Kütüphane Yönetim Sistemi, kitap ve üye kayıtlarını, ödünç işlemlerini ve rezervasyonları tek bir arayüzden yönetir. Dersin amacı Factory Method, Adapter, Strategy, Observer ve Command kalıplarını çalışan iş akışlarında göstermektir.

- [Kurulum kılavuzu](docs/KURULUM.md)
- [Test raporu ve tekrar çalıştırma komutları](docs/TEST.md)
- [Tasarım kalıpları, UML ve kaynak kod](docs/TASARIM_KALIPLARI.md)
- [Sunum senaryosu](docs/DEMO.md)
- [Son kontrol raporu](docs/TESLIM_KONTROL.md)

## Teknolojiler ve temel özellikler

Python 3.11+, Flask, Jinja2, SQLite, HTML/CSS/JavaScript ve pytest kullanılır. Harici katalog istemcileri HTTP isteklerini requests ile gönderir.

- Yönetici ve üye girişi, çıkış ve rol bazlı erişim.
- Fiziksel, elektronik ve sesli kitap kaydı. Üye ekleme, güncelleme ve hesap etkinliği yönetimi.
- Ödünç verme, iade, rezervasyon, üye türüne göre gecikme cezası ve uygulama içi bildirim.
- Kitap Keşfet üzerinden Google Books veya Open Library araması ve yönetici tarafından içe aktarma.
- Yönetici için yerel CSV kataloğu ve kitap düzenleme geçmişi.

## Proje Değişikliği 1 uygulaması

Mevcut kurulumda sunucuyu başlatmadan önce `python -m flask --app app:create_app init-db` çalıştırın. Bu komut kayıtları koruyarak geçmiş tablosunu ve tetikleyiciyi ekler.

1. Yönetici olarak **Kitaplar → Kitap Keşfet → Yerel CSV** yolunu izleyin. “Pusula” arayın, ayrıntılardan içe aktarın, raf konumunu girip kaydedin.
2. Kitabı düzenleyin, adını değiştirip kaydedin ve düzenleme ekranını yeniden açın. **Geri al** ve **Yinele** düğmelerini deneyin. Yalnızca ad, yazar ve açıklama geri alınır.

[Örnek katalog](data/catalog.csv) UTF-8 veya BOM'lu UTF-8 ve virgül ayırıcı kullanır. Zorunlu sütunlar `title`, `author`, `isbn` alanlarıdır. İsteğe bağlı alanlar `description`, `publisher`, `publication_date`, `publication_year`, `language`, `thumbnail` veya `cover_url` olabilir. Sunucu yolu `CSV_CATALOG_PATH` ile belirlenir. [Seçim gerekçesi ve UML](docs/TASARIM_KALIPLARI.md).

## Proje Değişikliği 2 uygulaması

Bu geliştirme kapsamında Facade ve Iterator tasarım kalıpları sisteme entegre edilmiştir.

### Facade

LibraryCirculationFacade sınıfı, kitap, ödünç ve rezervasyon servislerine tek bir arayüz üzerinden erişim sağlar.

- Ödünç alma, iade ve süre uzatma işlemlerini koordine eder.
- Kitap dolaşım özetini oluşturur.
- Stok, aktif ödünç ve bekleyen uygun rezervasyon bilgilerini birleştirir.
- Alt sistemlerin karmaşıklığını istemciden gizler.

Facade, karmaşık alt sistemleri basitleştirir. Adapter ise uyumsuz arayüzleri birbirine uyarlar. Mediator, nesneler arasındaki iletişimi merkezileştirir.

Kaynak: [circulation_facade.py](patterns/circulation_facade.py)

UML: [Facade diyagramı](docs/diagrams/facade.mmd)

### Iterator

BookCatalog ve BookCatalogIterator sınıfları, kitap kataloğunun iç yapısını istemciye göstermeden kayıtlar üzerinde gezinilmesini sağlar.

- Katalog verilerini sayfa sayfa yükler.
- Bağımsız iterator nesneleri oluşturur.
- Arama ve filtreleme seçeneklerini korur.
- Yöneticiye filtrelenmiş CSV dışa aktarımı sağlar.

Iterator, koleksiyon üzerinde nasıl gezinileceğini belirler. Visitor ise koleksiyon elemanları üzerinde gerçekleştirilecek işlemleri ayırır.

Kaynak: [book_catalog_iterator.py](patterns/book_catalog_iterator.py)

UML: [Iterator diyagramı](docs/diagrams/iterator.mmd)

### Doğrulama

27.12.2026 tarihinde gerçekleştirilen test çalıştırmasında 449 test başarılı olmuş, başarısız test bulunmamıştır.

Ayrıntılar: [Test raporu](docs/TEST.md)

## Kullanılan tasarım kalıpları

| Kalıp | Uygulamadaki görevi | Kaynak |
| --- | --- | --- |
| Factory Method | Kitap türüne göre uygun ürün ve doğrulama akışını seçer. | [factory_method.py](patterns/factory_method.py) |
| Adapter | Dış katalog yanıtlarını BookImportData modeline dönüştürür. | [Google Books](patterns/adapter.py), [Open Library](patterns/open_library_adapter.py), [CSV](patterns/csv_catalog_adapter.py) |
| Command | Kitap düzenlemelerini geri alır ve yineler. | [Komutlar](patterns/command.py), [Alıcı](services/book_service.py) |
| Strategy | Gecikme cezasını üye türüne göre hesaplar. Başlangıç tarifeleri öğrenci 2, öğretmen 1 ve normal üye 5 TL/gündür. | [strategy.py](patterns/strategy.py) |
| Observer | Kitap uygun hâle geldiğinde rezervasyon sahibine bildirim kaydeder. | [observer.py](patterns/observer.py) |
| Facade | Kitap, ödünç ve rezervasyon servislerine tek bir arayüz üzerinden erişim sağlar. | [circulation_facade.py](patterns/circulation_facade.py) |
| Iterator | Kitap kataloğunda sayfa sayfa gezinmeyi ve filtrelenmiş CSV aktarımını sağlar. | [book_catalog_iterator.py](patterns/book_catalog_iterator.py) |

## Sistem mimarisi ve klasör yapısı

| Facade | Ödünç, iade, süre uzatma ve kitap dolaşım işlemlerine tek bir arayüz üzerinden erişim sağlar. | [circulation_facade.py](patterns/circulation_facade.py) |
| Iterator | Kitap kataloğunu sayfa sayfa dolaşır ve filtrelenmiş CSV dışa aktarımını destekler. | [book_catalog_iterator.py](patterns/book_catalog_iterator.py) |
Tarayıcıdan gelen isteği Flask Blueprint karşılar. İş kuralları hizmet katmanında yürütülür. Hizmetler kalıpları kullanır ve SQLite kayıtlarını günceller. Jinja2 sonucu Türkçe arayüze dönüştürür. [Mimari ve veri modeli](docs/MIMARI.md).

| Konum                            | Sorumluluk                                           |
| -------------------------------- | ---------------------------------------------------- |
| app.py, config.py                | Uygulama fabrikası ve ortam yapılandırması           |
| database.py, schema.sql, seed.py | SQLite şeması, CLI ve örnek veri                     |
| routes/, services/               | HTTP yönlendirmesi ve iş kuralları                   |
| models/, patterns/               | Veri nesneleri ve kalıp uygulamaları                 |
| templates/, static/              | Türkçe arayüz, stiller, JavaScript ve UML görselleri |
| tests/, scripts/, docs/          | Testler, doğrulama araçları ve teslim belgeleri      |

## Kurulum ve çalıştırma

ZIP’i açın veya yayınlanan GitHub deposunu klonlayın. Python sanal ortamını kurup ----------------------------------------------------------------------------------------------------------------------------- |
| Factory Method | Kitap türüne göre uygun ürün ve doğrulama akışını seçer. | [factory_method.py](patterns/factory_method.py) |
| Adapter | Dış katalog yanıtlarını BookImportData modeline bağımlılıkları yükleyin, .env.example dosyasını .env olarak kopyalayın ve yerel SECRET_KEY oluşturun. Komutlar ve örnek hesaplar [kurulum kılavuzunda](docs/KURULUM.md).

Windows PowerShell’de proje kökünde, hazırladığınız sanal ortamla çalıştırın.

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app init-db
.\.venv\Scripts\python.exe -m flask --app app:create_app seed-demo
.\.venv\Scripts\python.exe -m flask --app app:create_app demo-accounts
.\.venv\Scripts\python.exe -m flask --app app:create_app check-db
.\.venv\Scripts\python.exe -m flask --app app:create_app run --host 127.0.0.1 --port 5000
```

Tarayıcıda <http://127.0.0.1:5000/giris> adresini açın.

## Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Gerçek sonuçlar, tarayıcı kontrolleri ve harici katalog sınırları [test raporunda](docs/TEST.md) kayıtlıdır.

## Ekran görüntüleri

Görüntüler ayrı SQLite gösterim verisiyle çalışan uygulamadan alınmıştır.

![Yönetici genel bakış ekranı](docs/screenshots/proje-gelisimi-1/dashboard-acik.png)

[Giriş ekranı](docs/screenshots/proje-gelisimi-1/giris.png) · [Tasarım Kalıpları](docs/screenshots/proje-gelisimi-1/tasarim-kaliplari.png) · [Mobil panel](docs/screenshots/proje-gelisimi-1/dashboard-mobil.png) · [Tüm teslim görüntüleri](docs/screenshots/proje-gelisimi-1)

## Geliştirme durumu

Önceki Proje Gelişimi 1 teslimi, V2.0 geliştirme dalındaki f81a939 sürümüne dayanır. Var olan özellikler korunur. Teslim değişiklikleri kalıp sayfası, UML ve doğrulama belgelerine odaklanır. [GitHub yayınlama adımları](docs/GITHUB_YAYINLAMA.md).

## Proje Değişikliği 2 - Ekran Görüntüleri

### Facade - Kitap Dolaşım Özeti

Kitap stok bilgileri, aktif ödünç sayısı, bekleyen uygun rezervasyonlar ve kullanım oranı tek bir ekranda gösterilmektedir.

![Facade - Kitap Dolaşım Özeti](docs/screenshots/proje-degisikligi-2/facade-dolasim-ozeti.png)

### Iterator - Filtrelenmiş Kitap Kataloğu

Kitap kataloğu üzerinde arama yapılabilir ve filtrelenmiş sonuçlar CSV biçiminde dışa aktarılabilir.

![Iterator - Kitap Kataloğu](docs/screenshots/proje-degisikligi-2/iterator-kitap-katalogu.png)

Örnek çıktı: [Filtrelenmiş CSV dosyası](docs/screenshots/proje-degisikligi-2/iterator-filtrelenmis-katalog.csv)
