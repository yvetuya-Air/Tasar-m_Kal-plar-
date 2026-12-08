# Kalıp Haritası — EBLG443

**Proje:** Kütüphane Yönetim Sistemi  
**Kapsam:** Factory Method, Adapter, Strategy, Observer  
**Durum:** Mevcut kaynak koduna dayalı tasarım açıklaması. Resmî iki kapsam/kural değişikliği duyurusu henüz paylaşılmadığı için değişikliklerin gerçekleştirildiği iddia edilmez.

Bu belge, `TASARIM_KALIPLARI.md` içindeki ayrıntılı incelemeyi tamamlayan kısa kalıp haritasıdır. Aşağıdaki UML ve kod referansları, kullanılan projede doğrulanmalıdır.

## Özet kalıp haritası

| GoF kalıbı ve grup | Gerçek tasarım problemi | Katılımcı roller → sınıflar / dosyalar | Alternatif tasarım | Seçilen çözümün bedeli | UML |
| --- | --- | --- | --- | --- | --- |
| **Factory Method** (Yaratımsal) | Fiziksel, e-kitap ve sesli kitapların farklı doğrulama kurallarını tek kitap ekleme sürecinden ayırma | Product → `Book`, ConcreteProduct → `PhysicalBook`, `EBook`, `AudioBook` (`models/book.py`); Creator → `BookCreator`, ConcreteCreator → `PhysicalBookCreator`, `EBookCreator`, `AudioBookCreator` (`patterns/factory_method.py`); Client → `services/book_service.py` | `book_type` değerine göre tek fonksiyonda `if/elif` ile nesne oluşturmak | Her yeni kitap türü için creator ve ürün sınıfı gerekir; ayrıca `CREATORS`, veritabanı kısıtları ve formlar güncellenir | [Sınıf UML](diagrams/factory_method.mmd) · [Sıralama UML](diagrams/factory_sequence.mmd) |
| **Adapter** (Yapısal) | Google Books ve Open Library API veri şemalarını ortak arama / içe aktarma biçimine dönüştürme | Target → `BookDataProvider`; Adapter → `GoogleBooksAdapter`, `OpenLibraryAdapter` (`patterns/adapter.py`, `patterns/open_library_adapter.py`); Adaptee → `GoogleBooksAPI`, `OpenLibraryAPI` (`services/`); Client → arama rotası; ortak DTO → `BookImportData` | Her rota içinde sağlayıcıya özgü JSON alanlarına erişmek | Ek sınıf ve veri dönüşüm katmanı; API şema değişimlerinde adaptör bakımı, ağ bağımlılığı | [Sınıf UML](diagrams/adapter.mmd) · [Sıralama UML](diagrams/adapter_sequence.mmd) |
| **Strategy** (Davranışsal) | Öğrenci / öğretmen / standart üye için gecikme cezasını değiştirilebilir hesaplama kurallarıyla uygulama | Strategy → `PenaltyStrategy`; ConcreteStrategy → `StudentPenalty`, `TeacherPenalty`, `StandardPenalty`; Context → `PenaltyCalculator` (`patterns/strategy.py`); Client → `services/loan_service.py` | Tek `calculate_penalty(member_type, days)` fonksiyonunda `if/elif` | Birden fazla küçük sınıf, `PENALTY_STRATEGIES` eşlemesinin ayrıca güncellenmesi; mevcut algoritmaların yalnız katsayı açısından farklılaşması | [Sınıf UML](diagrams/strategy.mmd) · [Sıralama UML](diagrams/strategy_sequence.mmd) |
| **Observer** (Davranışsal) | Kitap iadesinden sonra rezervasyon sahibi üyelere bildirim üretimini ödünç/iade akışından ayırma | Subject → `Subject`; ConcreteSubject → `BookAvailabilitySubject`; Observer → `Observer`; ConcreteObserver → `MemberObserver` (`patterns/observer.py`); bildirimi kalıcılaştıran hizmet → `services/notification_service.py` | İade hizmetinde doğrudan bildirim tablosuna yazmak veya üyelere tek tek mesaj göndermek | Senkron bildirim transaction süresini uzatır; gözlemci hatasında işlem geri alınır; gerçek asenkron mesaj kuyruğu yok | [Sınıf UML](diagrams/observer.mmd) · [Sıralama UML](diagrams/observer_sequence.mmd) |

## Alternatif değerlendirmesi ve gerekçesi

### Factory Method
Tek bir `if/elif` içinde ürün oluşturmak başlangıçta daha kısa olurdu; ancak yeni tür eklendiğinde merkezî fonksiyon büyürdü. `BookCreator.prepare_book()` ortak doğrulama akışını korurken `create_book()` alt sınıfta farklılaşır. **Bedel:** tür listesi, form ve SQLite kısıtları tamamen açık genişlemeye kapalı değildir.

### Adapter
Her dış API'nin JSON alanlarını doğrudan Flask rotalarında okumak daha az dosya gerektirirdi; ancak UI ve içe aktarma akışı sağlayıcılara bağımlı olurdu. `BookDataProvider` ortak sözleşmesi değişimi adaptörde sınırlar. **Bedel:** dönüşüm kodu, ek DTO'lar ve API yanıtına göre bakım gerekir.

### Strategy
Üye türü için `if/elif` kontrolü üç sabit fiyatla bugünkü sürümde daha kısa olabilir. Strategy, algoritmaların birbirinden bağımsız test edilmesini ve çalışma zamanında değiştirilmesini sağlar. **Bedel:** farklılık yalnız günlük katsayı ise sınıf sayısı faydaya göre yüksek kalır. Daha karmaşık tarife kuralı **resmî gereksinim olmadan** uydurulmaz.

### Observer
İade servisinden doğrudan bildirim yazmak ilk bakışta basittir, fakat ödünç mantığına kullanıcı aboneliği ve bildirim kurallarını taşır. Subject/Observer sözleşmesi bu sorumlulukları ayırır. **Bedel:** senkron yayın ve tek transaction bağlamı kullanılabilirlik açısından sınırlamadır; rollback veri tutarlılığı için bilinçli bir tercihtir.

## Kodda katılımcı rolü yorumları

Öğretim üyesi, her kalıp rolünün kodda kısa yorumla belirtilmesini istemektedir. Eklenen yorumlar kısa ve açıklayıcı olmalı, yalnızca sınıfların başında bulunmalıdır. `tools/eblg443_apply.py` mevcut dosyalara uygun yorumları eklemeyi destekler; kod davranışını değiştirmez.

## Kapsam/kural değişiklikleri — resmî kanıt bekleniyor

Aşağıdaki tablo, **teslim yapılmış gibi gösterilmemelidir**. Duyurular alındıktan sonra gerçek bilgilere göre doldurulacaktır.

| Değişiklik | Resmî duyuru ve tarih | Eklenen/değiştirilen sınıflar | Değişikliği kolaylaştıran GoF kalıbı | Gerçek commit ve Git etiketi | Test kanıtı |
| --- | --- | --- | --- | --- | --- |
| 1. kapsam/kural değişikliği | **Bekleniyor** | **Doğrulanmadı** | **Doğrulanmadı** | **Henüz etiket yok** | **Bekleniyor** |
| 2. kapsam/kural değişikliği | **Bekleniyor** | **Doğrulanmadı** | **Doğrulanmadı** | **Henüz etiket yok** | **Bekleniyor** |

## Son teslim kontrolü

- [ ] Duyurulardaki iki değişikliğin gerçek kapsamını öğren ve uygula
- [ ] Değişiklikleri gösteren iki gerçek Git commit ve Git etiketi oluştur
- [ ] Davranışsal kalıpların sıralama diyagramlarını kod akışına göre gözden geçir
- [ ] `pytest` sonucunu tarih ve komutla kaydet
- [ ] Her kalıp rolünün kod yorumunu kontrol et
- [ ] Kullanılan açık kaynak bağımlılıkları README'de belirt
- [ ] Yapay zekâ kod asistanı kullanımını final raporunda şeffaf biçimde açıkla
- [ ] Final raporda sınıf/dosya, UML, alternatif ve bedel alanlarını göster
