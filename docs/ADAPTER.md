# Adapter — Google Books entegrasyonu (Aşama 5)

## Amaç ve kapsam

Google Books araması dış kaynağın JSON biçimini kullanır. Uygulamamız ise `title`,
`author`, `isbn`, `book_type`, adet ve tür ayrıntılarıyla çalışır. Adapter bu sınırda
veriyi dönüştürür; mevcut `Book` sınıfı veya SQL şeması dış API biçimine uyarlanmaz.
Altıncı aşama Strategy uygulamasına başlanmamıştır.

## Kurulum

Yeni bağımlılık veya şema geçişi yoktur. Mevcut `requests` paketi kullanılır.
Gerekirse proje kökündeki `.env` dosyasına kendi anahtarınızı yazın:

```dotenv
GOOGLE_BOOKS_API_KEY=buraya_kendi_anahtarinizi_yazin
```

Anahtar yoksa parametre gönderilmez; bu, Google'ın anahtarsız isteği kabul edeceği
anlamına gelmez. Resmî belgeler uygulama kimliği için API anahtarı veya OAuth tanımlar.
Google Cloud projesinde Books API etkinleştirilmeli ve anahtarın izinleri/kotası
kontrol edilmelidir. Anahtar yalnızca sunucu yapılandırmasından okunur; HTML,
JavaScript, oturum çerezi veya hata yanıtına yazılmaz. `.env` Git dışında kalır.

Sunucu açıksa `Ctrl+C` ile durdurup yeniden başlatın:

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app run
```

## Kullanıcı akışı

1. Yönetici hesabıyla giriş yapın ve **Kitaplar** sayfasını açın.
2. **Google Books ile Kitap Ekle** düğmesine basın.
3. Başlık, yazar veya ISBN alanlarından en az birini doldurup arayın.
4. İlk 12 sonuçta kapak, başlık, yazar ve ISBN görünür. Kapak eksikse yer tutucu gösterilir.
5. **Seç ve düzenle** seçilen Google kayıt kimliğiyle ayrıntıyı yeniden getirir.
6. Mevcut kitap formu doldurulur; bu adım veritabanına yazmaz.
7. Bilgileri düzeltin. Fiziksel/elektronik türünü, raf veya dosya adresini ve
   adet/lisans sayısını belirleyin. Son kaydetme mevcut Factory Method yolunu kullanır.

Varsayılan tür fiziksel, adet 1, kategori boş gelir. Google bir kitap sattığı veya
e-kitap önizlemesi sunduğu için kütüphanenin o kitaba/lisansa sahip olduğu varsayılmaz.
Google bağlantısı otomatik olarak e-kitap dosyası sayılmaz.

Arama POST ve CSRF korumalıdır. Alanlar Google'a gönderilir; kapaklar tarayıcıdan
izin verilen Google alan adlarından yüklenir. Google'a kütüphane parolası, oturum
kimliği veya yerel üye bilgisi gönderilmez.

## Mimari ve gerçek Adapter

| Sınıf | Kalıptaki rol | Dosya |
| --- | --- | --- |
| BookDataProvider | Uygulamanın hedef arayüzü | patterns/adapter.py |
| GoogleBooksAPI | Uyumsuz dış hizmet istemcisi (Adaptee) | services/google_books_api.py |
| GoogleBooksAdapter | Hedef arayüzü uygulayan nesne adaptörü | patterns/adapter.py |
| BookImportData | Dönüştürülmüş geçici veri nesnesi | patterns/adapter.py |

`GoogleBooksAdapter`, `GoogleBooksAPI` nesnesini bileşim yoluyla içerir.
`search_books(title, author, isbn)` çağrısı `intitle`, `inauthor`, `isbn` sorgusuna
çevrilir ve `search_volumes` ile dış API'ye gönderilir. Birden fazla alan birlikte aranır.
`get_book(source_id)` seçilen kaydı getirip aynı dönüşümü uygular.
İstemciye dış `volumeInfo` sözlüğü yerine iç alanlar sunulur.

```python
provider: BookDataProvider = GoogleBooksAdapter(GoogleBooksAPI(api_key))
results = provider.search_books(title='Nutuk')
draft = provider.get_book(results[0].source_id)
form_data = draft.to_form()
# Kullanıcı formu düzelttikten sonra:
# book_service.save_book(form_data, user_id)
```

HTTP rotaları `routes/google_books.py` içindedir. Son kayıt `routes/books.py` ve
`services/book_service.py` üzerinden yapılır. Fabrika kitap ürününü oluşturur;
Adapter dış kaynağı dönüştürür. İki kalıbın sorumlulukları ayrıdır.

## Alan dönüşümü ve eksikler

| Google alanı | İç alan / davranış |
| --- | --- |
| id | source_id; yalnızca seçme/yeniden getirme için |
| volumeInfo.title | title; eksikse boş ve uyarı |
| volumeInfo.authors | author; geçerli metinler virgülle birleştirilir |
| industryIdentifiers | Geçerli ISBN-13 tercih edilir; yoksa ISBN-10 |
| imageLinks.thumbnail / smallThumbnail | Güvenli HTTPS kapak adresi |

Bozuk türler ve eksik alanlar uygulamayı çökertmez. Başlık/yazar eksikse kullanıcı
tamamlamadan kaydedemez. ISBN eksik veya bozuksa boş bırakılır ve uyarı gösterilir.
İçe aktarma formunda başlık/yazar sınırı aşılmışsa kullanıcı kısaltmalıdır; veri sessizce kesilmez.
Kimliği bozuk sonuçlar atlanır; tamamı kullanılamazsa Türkçe hata döner.

Kapak için yalnızca `books.google.com` ve `books.googleusercontent.com` kabul edilir.
HTTP HTTPS'e çevrilir, varsa `key` sorgu parametresi temizlenir. Diğer kaynaklar
gösterilmez. CSP bu iki alan adına izin verir; tarayıcı `no-referrer` kullanır.
Kapak ve Google kimliği bu aşamada SQLite'a eklenmez; yalnızca seçme arayüzü verisidir.

## Hatalar ve tutarlılık

- HTTP istemcisi bağlantı için 3, okuma için 8 saniye zaman aşımı kullanır.
- Ağ hatası, zaman aşımı, 401/403 erişim reddi, 404, 429/kota ve diğer başarısız
  durumlar `BookProviderError` ile Türkçe mesaja çevrilir.
- Kota için otomatik tekrar deneme yapılmaz; kullanıcıya daha sonra denemesi ve
  anahtar/kota kontrolü önerilir.
- JSON olmayan yanıtlar, hatalı sonuç listesi ve kimlik uyuşmazlığı reddedilir.
- API hatasının ham metni veya istek URL'si kullanıcıya gösterilmez; anahtar sızdırılmaz.
- Yeniden yönlendirmeler takip edilmez; kayıt kimliği sabit Google URL'sine eklenmeden doğrulanır.
- Arama/önizleme yazmaz. Son kayıtta başlık, yazar, ISBN, kategori ve stok doğrulamaları sürer.
- ISBN normalleştirilir; aynı ISBN-10/ISBN-13 karşılığı aynı baskı sayılarak reddedilir.
  Kontrol ve yazma `BEGIN IMMEDIATE` işlemi içinde yapılır; SQL UNIQUE koruması sürer.
- Üye veya oturumsuz kullanıcı Google arama/içe aktarma yoluna erişemez.

## UML

```mermaid
classDiagram
    class BookDataProvider {
        <<interface>>
        +search_books(title, author, isbn) BookImportData[]
        +get_book(source_id) BookImportData
    }
    class GoogleBooksAPI {
        +search_volumes(query) dict
        +get_volume(volume_id) dict
    }
    class GoogleBooksAdapter {
        -api GoogleBooksAPI
        +search_books(title, author, isbn) BookImportData[]
        +get_book(source_id) BookImportData
        +adapt(item) BookImportData
    }
    class BookImportData {
        +title
        +author
        +isbn
        +thumbnail
        +to_form() dict
    }
    BookDataProvider <|.. GoogleBooksAdapter
    GoogleBooksAdapter *-- GoogleBooksAPI : içerir
    GoogleBooksAdapter ..> BookImportData : dönüştürür
    GoogleBooksRoutes ..> BookDataProvider : kullanır
    BookImportData ..> BookService : düzenlenmiş form
    BookService ..> BookCreator : Factory Method
```

Bağımsız kaynak: [adapter.mmd](diagrams/adapter.mmd).

## Avantajlar ve dezavantajlar

Avantajlar: Google JSON alanları rotalara ve modellere yayılmaz; başka bir sağlayıcı
aynı arayüzü uygulayabilir; istemci bağımsız test edilir; eksik veri dönüşümü merkezileşir.
Gevşek bağlılık ve tek sorumluluk desteklenir.

Dezavantajlar: ek arayüz/dönüşüm katmanı gerekir; Google şeması değişirse adaptör
güncellenmelidir; başlık/ISBN doğruluğunu dış kaynak garantilemez. API kesintisi ve
kota uygulamanın kontrolünde değildir. Kapak görüntüleme internet erişimine bağlıdır.

## Test ve gerçek API durumu

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_adapter.py -q
.\.venv\Scripts\python.exe -m pytest -q
```

Otomatik testler gerçek Google'a bağlanmaz; dış HTTP yanıtları taklit edilir.
Veriler bağımsız geçici SQLite'a yazılır. Gerçek çalıştırma sonuçları [TEST.md](TEST.md) içindedir.

Bu aşamada mevcut yerel yapılandırmada API anahtarı yoktur. Gerçek `Nutuk` başlık
araması denendi ve Google kota/hız sınırı hatası döndürdü. Bu nedenle canlı kaynaktan
başarılı arama veya gerçek kitap aktarımı yapıldığı iddia edilmez. Yerel CRUD ve
taklit yanıtlarla uçtan uca aktarım çalışır; canlı arama için Google erişimi/kotası gerekir.

## Resmî kaynaklar

- [Google Books kullanım kılavuzu](https://developers.google.com/books/docs/v1/using)
- [Volumes.list başvuru belgesi](https://developers.google.com/books/docs/v1/reference/volumes/list)
