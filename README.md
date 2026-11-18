# Kütüphane Yönetim Sistemi

**Ders:** EBLG443 — Tasarım Kalıpları

**Belge sürümü:** V2.0 geliştirme · Aşama 23 · 18 Kasım 2026

**Hedef depo:** Kutuphane-Yonetim-Sistemi

**Açıklama:** EBLG443 Tasarım Kalıpları Dersi — Kütüphane Yönetim Sistemi

V1 yerel `main` dalında, V2 çalışmaları `develop` dalındadır. [V1 teslim raporu ve GitHub komutları](docs/GITHUB_YAYINLAMA.md) önceki doğrulamaları açıklar.

## Proje tanımı ve amacı

Kütüphane Yönetim Sistemi, kitap koleksiyonu ile üye, ödünç, iade ve rezervasyon işlemlerini tek bir web arayüzünde yöneten bir ders projesidir. Temel amaç, nesne yönelimli sorumluluk ayrımını ve dört tasarım kalıbını kalıcı veriye dayanan gerçek iş süreçlerinde uygulamaktır. Uygulama Python ve Flask ile geliştirilmiş, veriler SQLite üzerinde ilişkisel olarak saklanmıştır.

## Projenin kapsamı ve sistem özellikleri

- Yönetici ve Üye rolleri; parola özeti, süreli oturum, sunucu tarafı yetkilendirme ve CSRF koruması.
- Fiziksel, elektronik ve sesli kitaplar. Yetkili PDF/MP3/WAV yükleme, okuyucu, konum ve ayraçlar.
- Üye ve yönetici için **Kitap Keşfet** sayfası. Google Books ve Open Library ile sayfalı başlık, yazar ve ISBN araması, otomatik kaynak geçişi, ayrıntılı önizleme ve yöneticiye özel içe aktarma. [Harici katalog kılavuzu](docs/ADAPTER.md)
- Üye ekleme, düzenleme, pasifleştirme, etkinleştirme ve son 50 ödüncün geçmişi; isteğe bağlı bağlı Üye hesabı.
- Stok ve kronolojik rezervasyon sırası denetimli ödünç verme; atomik iade ve üyelik türüne göre ceza.
- Kişisel favoriler, okuma listesi, geçmiş, gelişmiş katalog filtreleri, profil ve QR kodlu üyelik kartı.
- Süreli rezervasyon, yenileme, ceza politikaları, üye bildirimleri ve zamanlanabilir görev.
- SQLite kaynaklı yönetici analitiği, sekiz rapor, PDF/Excel/CSV ve yazdırma.
- Türkçe, duyarlı arayüz; açık/koyu/sistem teması ve tarayıcıda saklanan yoğunluk tercihi.
- Dört kalıbın UML ve gerçek sınıflarla çalışan yalıtılmış eğitim gösterimleri.
- Giriş sınırlaması, tek kullanımlık sıfırlama, işlem günlüğü ve SQLite yedekleme/geri yükleme.

Parola sıfırlama kodunu kimlik doğrulaması sonrası işletici verir. Bildirimler uygulama içindedir. Gösterim kayıtları örnek olarak etiketlenir. [Kurulum](docs/KURULUM.md) · [Kullanım](docs/KULLANIM_KILAVUZU.md) · [Güvenlik ve yedekleme](docs/GUVENLIK.md) · [Değişiklikler](CHANGELOG.md)

## Kullanılan teknolojiler

| Katman | Teknoloji ve işlev |
| --- | --- |
| Çalışma ortamı | Python 3.11+; yerelde doğrulanan sürüm 3.13.2 |
| Web | Flask uygulama fabrikası, Blueprint modülleri ve Jinja2 |
| Veri | Python sqlite3, SQL kısıtları, görünüm ve tetikleyiciler; ORM yoktur |
| Güvenlik | Werkzeug parola özetleme, imzalı Flask çerezi, oturum sürümü, özel CSRF denetimi |
| Ön yüz | HTML5, CSS3, JavaScript, yerel SVG ikon/grafikler |
| Dış servis | requests üzerinden Google Books ve Open Library; python-dotenv ile ortam yapılandırması |
| Test | pytest; isteğe bağlı Node.js/Playwright ve yerel Chromium |
| Sürüm denetimi | Git; GitHub uyumlu Markdown ve Mermaid belgeleri |

[requirements.txt](requirements.txt) sürüm aralıklarını, [bağımlılık kaydı](docs/audit/dependencies-stage10.json) son test ortamının tam sürümlerini içerir. Bir bağımlılık kilit dosyası yoktur.

## Tasarım kalıpları

| Kalıp | Tür | Gerçek iş sorumluluğu |
| --- | --- | --- |
| Factory Method | Yaratımsal | BookCreator alt sınıflarının PhysicalBook, EBook ve AudioBook üretmesi |
| Adapter | Yapısal | Google Books ve Open Library verisini BookDataProvider üzerinden iç biçime uyarlama |
| Strategy | Davranışsal | Üye türüne göre başlangıç tarifeleri ve yönetici tarafından ayarlanabilen ceza politikası |
| Observer | Davranışsal | Süreli ayırma ve üye olayları için yinelenmeyen bildirim |

[Sınıflar, kaynak kod örnekleri, UML ve testler](docs/TASARIM_KALIPLARI.md).

## Proje klasör yapısı

```text
app.py                  create_app uygulama fabrikası
config.py               Ortam ve oturum yapılandırması
database.py / schema.sql Bağlantı, CLI ve bütünlük kuralları
security.py             CSRF, rol ve kayıt kimliği denetimleri
seed.py                 İşaretli gösterim verisi
models/                 Tipli nesneler, ISBN ve URL doğrulaması
patterns/               Dört tasarım kalıbı
routes/                 İşleve göre Blueprint modülleri
services/               İş kuralları, SQL ve dış HTTP istemcisi
templates/              Türkçe Jinja2 sayfaları
static/                 CSS, JavaScript, SVG UML ve ikonlar
tests/                  Yalıtılmış pytest testleri
scripts/                Arayüz, kalıcılık ve belge araçları
docs/                   Belgeler, test kanıtları, gerçek ekran görüntüleri
instance/               Yerel SQLite dosyası; Git dışında
.test-tmp/              Bağımsız test verileri; Git dışında
```

## Hızlı kurulum

Windows PowerShell üzerinde proje kökünde çalıştırın. Mevcut `.env` varsa kopyalama adımını atlayın.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Üretilen değeri yalnız yerel `.env` içindeki `SECRET_KEY` alanına yazın. Boş bir yerel gösterim veritabanı için:

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app init-db
.\.venv\Scripts\python.exe -m flask --app app:create_app seed-demo
.\.venv\Scripts\python.exe -m flask --app app:create_app demo-accounts
.\.venv\Scripts\python.exe -m flask --app app:create_app check-db
.\.venv\Scripts\python.exe -m flask --app app:create_app run --host 127.0.0.1 --port 5000
```

http://127.0.0.1:5000/giris adresini açın; `Ctrl+C` sunucuyu durdurur. Mevcut veritabanında sunucuyu durdurup yalnız `init-db` ve `check-db` çalıştırın; kayıtlar korunur. `seed-demo` gerçek veritabanına gösterim verisi karıştırmaz.

Yerel gösterim hesapları: Yönetici `demo_yonetici` / `DemoYonetici!2026`; Üye `demo_uye` / `DemoUye!2026`. Bunlar kaynakta tanımlı, yalnız ders gösterimine ait açık test bilgileridir; özel kullanıcı parolaları değildir. [Tam kurulum ve sorun giderme](docs/KURULUM.md).

## Testler ve gerçek sonuçlar

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

18 Kasım 2026 tarihli **12. aşama son tam çalıştırmasında 374 pytest vakası başarılıdır**; başarısız/hata/atlanan vaka yoktur, terminal süresi **277,45 saniyedir**. Yeni bağımsız SQLite üzerinde **100 Chromium doğrulaması** da yeniden başarılıdır. [Gerçek test raporu](docs/TEST.md), [son JUnit](docs/audit/pytest-stage12.xml) ve [teslim denetimi](docs/audit/release-stage12.json) kanıtları korur. Önceki aşama sonuçları tarihsel olarak ayrıca saklanır.

Canlı Open Library ISBN araması ve kitap ayrıntısı doğrulandı. Aşama 13 canlı Google Books denemesi kota yanıtı verdi. İç dönüşüm, otomatik kaynak geçişi ve kayıt akışı taklit dış yanıtlarla sınandı. [Test sonuçları](docs/TEST.md)

## Uygulama ekran görüntüleri

Görüntüler 18 Kasım 2026 yerel tarihindeki **12. aşama** gerçek otomatik tarayıcı çalışmasından alınmıştır. Ayrı gösterim veritabanı kullanılmıştır; kişisel kullanıcı verisi içermez. Sayılar çekim anına aittir.

![Açık temada yönetici paneli](docs/screenshots/stage23/dashboard-acik.png)

![Koyu temada yönetici paneli](docs/screenshots/stage23/dashboard-koyu.png)

| Giriş ekranı | Mobil panel |
| --- | --- |
| ![Giriş](docs/screenshots/stage23/giris.png) | ![390 piksel mobil görünüm](docs/screenshots/stage23/dashboard-mobil.png) |

[Koyu panel](docs/screenshots/stage23/dashboard-koyu.png) · [Mobil PDF okuyucu](docs/screenshots/stage23/pdf-okuyucu.png) · [Üye kartı](docs/screenshots/stage23/uye-karti.png) · [Aşama 23 tarayıcı kaydı](docs/screenshots/stage23/ui-test-result.json) · [V2 denetimi ve dosya listesi](docs/V2_DENETIM.md)

## Teknik belgeler ve yayın sınırı

- [Kurulum](docs/KURULUM.md)
- [Mimari ve ER diyagramı](docs/MIMARI.md)
- [Tasarım kalıpları](docs/TASARIM_KALIPLARI.md)
- [Kullanım kılavuzu](docs/KULLANIM_KILAVUZU.md)
- [Test raporu](docs/TEST.md) ve [düzeltmeler](docs/AUDIT_TEST.md)
- [Belgeleme yöntemi ve doğrulama](docs/DOKUMANTASYON.md)

Belgeler göreli bağlantılar ve Mermaid bloklarıyla GitHub için hazırlanmıştır. `.env`, gerçek veritabanı, yedekler ve yerel test ortamları [.gitignore](.gitignore) kapsamındadır. Lisans atanmamıştır. **12. aşamada yerel yayın hazırlığı yapılmıştır; GitHub yayını veya kararlı sürüm etiketi oluşturulduğu iddia edilmez.**
