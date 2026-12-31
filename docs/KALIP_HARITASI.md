# Kalıp Haritası — EBLG443

Kütüphane Yönetim Sistemi · Proje Değişikliği 2 · `proje-degisikligi-2`

[Akademik inceleme](TASARIM_KALIPLARI.md) · [Teslim kontrolü](TESLIM_KONTROL.md) · [Proje raporu](Proje_Degisikligi_2_Raporu.pdf)

## Factory Method (Yaratımsal)

**Sorun** — Fiziksel, e-kitap ve sesli kitapların farklı doğrulama kurallarını tek kitap ekleme sürecinden ayırma.

**GoF rolleri ve sınıflar**

- Product → `Book`, ConcreteProduct → `PhysicalBook`, `EBook`, `AudioBook` ([`models/book.py`](../models/book.py))
- Creator → `BookCreator`, ConcreteCreator → `PhysicalBookCreator`, `EBookCreator`, `AudioBookCreator` ([`patterns/factory_method.py`](../patterns/factory_method.py))
- Client → [`services/book_service.py`](../services/book_service.py)

**Seçim gerekçesi** — `BookCreator.prepare_book()` ortak doğrulama adımlarını yürütür. Alt sınıflar `create_book()` ile üretilecek kitap türünü belirler.

**Alternatif** — `book_type` değerine göre tek fonksiyonda `if/elif` ile nesne oluşturmak.

**Dezavantajlar** — Her yeni kitap türü için oluşturucu ve ürün sınıfı gerekir. Ayrıca `CREATORS`, veritabanı kısıtları ve formlar güncellenir.

**UML** — [Sınıf UML](diagrams/factory_method.mmd) · [Sıralama UML](diagrams/factory_sequence.mmd)

## Adapter (Yapısal)

**Sorun** — Google Books, Open Library ve yerel CSV veri şemalarını ortak arama / içe aktarma biçimine dönüştürme.

**GoF rolleri ve sınıflar**

- Target → `BookDataProvider`
- Adapter → `GoogleBooksAdapter`, `OpenLibraryAdapter`, `CsvCatalogAdapter` ([`patterns/adapter.py`](../patterns/adapter.py), [`patterns/open_library_adapter.py`](../patterns/open_library_adapter.py), [`patterns/csv_catalog_adapter.py`](../patterns/csv_catalog_adapter.py))
- Adaptee → [`GoogleBooksAPI`](../services/google_books_api.py), [`OpenLibraryAPI`](../services/open_library_api.py), yerel CSV / `csv.DictReader`
- Client → [`routes/google_books.py`](../routes/google_books.py)
- ortak DTO → `BookImportData`

**Seçim gerekçesi** — Her adaptör kendi kaynağındaki alanları `BookImportData` nesnesine dönüştürür. Böylece arama rotası aynı sözleşmeyle üç kaynağı kullanır.

**Alternatif** — JSON alanlarını ve CSV sütunlarını doğrudan arama rotasında okumak.

**Dezavantajlar** — API şeması değiştiğinde ilgili adaptör güncellenir. Çevrim içi aramalar ağa bağlıdır. Yerel aramalar CSV dosyasını tekrar tarayabilir.

**UML** — [Sınıf UML](diagrams/adapter.mmd) · [Sıralama UML](diagrams/adapter_sequence.mmd)

## Strategy (Davranışsal)

**Sorun** — Öğrenci / öğretmen / standart üye için gecikme cezasını değiştirilebilir hesaplama kurallarıyla uygulama.

**GoF rolleri ve sınıflar**

- Strategy → `PenaltyStrategy`
- ConcreteStrategy → `StudentPenalty`, `TeacherPenalty`, `StandardPenalty`
- Context → `PenaltyCalculator` ([`patterns/strategy.py`](../patterns/strategy.py))
- Client → [`services/loan_service.py`](../services/loan_service.py)

**Seçim gerekçesi** — `PenaltyCalculator`, seçilen stratejiye hesaplama işini devreder. Her tarife diğerlerinden bağımsız sınanabilir.

**Alternatif** — Tek `calculate_penalty(member_type, days)` fonksiyonunda `if/elif`.

**Dezavantajlar** — Yalnızca günlük ücret değişse bile ayrı sınıflar gerekir. Yeni üye türleri `PENALTY_STRATEGIES` eşlemesine eklenir.

**UML** — [Sınıf UML](diagrams/strategy.mmd) · [Sıralama UML](diagrams/strategy_sequence.mmd)

## Observer (Davranışsal)

**Sorun** — Kitap iadesinden sonra rezervasyon sahibi üyelere bildirim üretimini ödünç/iade akışından ayırma.

**GoF rolleri ve sınıflar**

- Subject → `Subject`
- ConcreteSubject → `BookAvailabilitySubject`
- Observer → `Observer`
- ConcreteObserver → `MemberObserver` ([`patterns/observer.py`](../patterns/observer.py))
- Bildirim kaydı → `NotificationService` [`services/notification_service.py`](../services/notification_service.py)

**Seçim gerekçesi** — İade sırasında yayıncı, abone olan gözlemcilerin `update()` metodunu çağırır. Bildirimin nasıl kaydedileceğini gözlemci ve bildirim hizmeti belirler.

**Alternatif** — İade hizmetinde doğrudan bildirim tablosuna yazmak veya üyelere tek tek mesaj göndermek.

**Dezavantajlar** — Senkron bildirim veritabanı işlemi süresini uzatır. Gözlemci hatasında işlem geri alınır. Gerçek asenkron mesaj kuyruğu yok.

**UML** — [Sınıf UML](diagrams/observer.mmd) · [Sıralama UML](diagrams/observer_sequence.mmd)

## Command (Davranışsal)

**Sorun** — Kitap bilgilerindeki değişiklikleri güvenli biçimde geri almak ve yinelemek.

**GoF rolleri ve sınıflar**

- Command → `Command`
- ConcreteCommand → `BookEditCommand`
- Invoker → `BookCommandManager`
- Receiver sözleşmesi → `MetadataReceiver` ([`patterns/command.py`](../patterns/command.py))
- somut Receiver → `BookEditService`, Client → `save_book` ([`services/book_service.py`](../services/book_service.py))

**Seçim gerekçesi** — `BookEditCommand` eski ve yeni değerleri birlikte saklar. Yönetici aynı işlemi geri alabilir ve yeniden uygulayabilir.

**Alternatif** — Doğrudan SQL güncellemesi veya yalnızca durum saklayan Memento.

**Dezavantajlar** — İki kalıcı LIFO yığını, çakışma kontrolü ve veritabanı işlemi maliyeti. Geri alma kapsamı üç alanla sınırlı.

**UML** — [Sınıf diyagramı](diagrams/command.mmd) · [Akış](diagrams/command_sequence.mmd)

## Facade (Yapısal)

**Sorun** — Ödünç ve kitap dolaşım işlemlerini üç hizmetin ayrıntılarından ayırmak.

**GoF rolleri ve sınıflar**

- Facade → `LibraryCirculationFacade` ([kaynak](../patterns/circulation_facade.py))
- Subsystems → `book_service`, `loan_service`, `reservation_service`
- Clients → [`routes/loans.py`](../routes/loans.py), [`routes/books.py`](../routes/books.py)

**Seçim gerekçesi** — `circulation_summary()` stok, aktif ödünç ve bekleyen uygun rezervasyon sayılarını birleştirir. Rota bu verilere tek çağrıyla erişir.

**Alternatif** — Rotalardan her alt sistemi doğrudan çağırmak.

**Dezavantajlar** — Ek koordinasyon katmanı. Aşırı büyürse sorumluluk birikmesi riski. Alt sistem hataları ele alınmalıdır.

**UML** — [Sınıf diyagramı](diagrams/facade.mmd)

## Iterator (Davranışsal)

**Sorun** — Filtrelenmiş katalogdaki tüm sonuçları tek seferde belleğe almadan CSV'ye aktarmak.

**GoF rolleri ve sınıflar**

- Aggregate / ConcreteAggregate → `BookCatalog`
- Iterator protokolü → `__iter__`, `__next__`
- ConcreteIterator → `BookCatalogIterator` ([kaynak](../patterns/book_catalog_iterator.py))
- Client → `export_catalog` ([`routes/books.py`](../routes/books.py))
- veri kaynağı → `book_service.search_books`

**Seçim gerekçesi** — `BookCatalog.__iter__()` her çağrıda bağımsız bir gezici oluşturur. `__next__()` geçerli sayfadaki kayıtlar tükendiğinde sonraki sayfayı ister.

**Alternatif** — Tüm sonuçları listeye yüklemek veya istemcide sayfalama döngüsü yazmak.

**Dezavantajlar** — Sayfa başına sorgu. Eşzamanlı katalog değişimlerinde anlık görüntü tutarlılığı garanti edilmez.

**UML** — [Sınıf diyagramı](diagrams/iterator.mmd)

## Uygulama sınırları

**Command** yalnızca kitap adı, yazar ve açıklama değişikliklerini geri alır. Her geçmiş yığınında en fazla 30 komut saklanır.

**Iterator** kayıtları sayfa sayfa getirir. [Dışa aktarma rotası](../routes/books.py) CSV çıktısını bellekte biriktirir ve 10.001. kayıtta HTTP 413 döndürür.
