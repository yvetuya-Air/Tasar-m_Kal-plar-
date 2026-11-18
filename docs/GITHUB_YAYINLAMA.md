# GitHub Yayınlama ve Son Teslim Raporu

**Ders:** EBLG443 — Tasarım Kalıpları

**Proje:** Kütüphane Yönetim Sistemi

**Hedef depo:** `Kutuphane-Yonetim-Sistemi`

**Depo açıklaması:** EBLG443 Tasarım Kalıpları Dersi — Kütüphane Yönetim Sistemi

**Aşama:** 12 · 18 Kasım 2026

## 1. Yerel durum ve yayın sınırı

Başlangıçtaki Git deposunda commit veya uzak depo bulunmamaktadır. `main` dalı hazırlanmıştır; önceki tarihçe silinmemiştir. İlk commit için yazar adı ve e-posta yapılandırılmamıştır; bu bilgiler kullanıcıdan beklenmektedir. Yazar kimliği uydurulmaz. Dosyalar ve komutlar yerel yayına hazırlık içindir; GitHub deposu oluşturulmuş, push yapılmış veya GitHub Release yayımlanmış kabul edilmez.

Git'in sahiplik denetimi yükseltilmiş işlemde yerel kullanıcı/sandbox sahiplerinin farklı olduğunu göstermiştir. Yalnız bu çalışma klasörü için komut bazında `safe.directory` kullanılmış; bütün dizinleri güvenilir sayan küresel ayar yapılmamıştır. Başka bilgisayarda bu istisna normal kurulum şartı değildir.

## 2. İşlevsel kapsam ve dört kalıp

| Çalışan işlev | Gerçek uygulama |
| --- | --- |
| Kimlik doğrulama | Yönetici/Üye, Werkzeug hash, 30 dakikalık oturum, SQL oturum sürümü, CSRF ve sahiplik denetimi |
| Kitap yönetimi | Fiziksel/elektronik kitap CRUD, Türkçe arama, ISBN-10/13 tekrarı, stok/geçmiş koruması |
| Üye yönetimi | Oluşturma/düzenleme, isteğe bağlı bağlı Üye hesabı, aktiflik ve ödünç geçmişi |
| Ödünç/iade | Kullanılabilir adet, FIFO sıra, çift ödünç/iade engeli, transaction ve kesin ceza |
| Rezervasyon/bildirim | Uygun üyelerin kronolojik sırası, iptal, tekil özel mesaj ve okunmamış sayısı |
| Ön yüz | Gerçek SQLite paneli, altı aylık grafik, açık/koyu tema, mobil gezinme, hata/onay/boş durumlar |
| Eğitim | Gerçek sınıf kaynakları ve veri yazmayan dört kalıp gösterimi |

Factory Method: BookCreator alt sınıfları PhysicalBook/EBook üretir; prepare_book gerçek override metodunu çağırır. Adapter: GoogleBooksAdapter, BookDataProvider arayüzünü uygular ve GoogleBooksAPI'yi içerir. Strategy: PenaltyCalculator, 2/1/5 TL günlük tarifeleri set_strategy ile değiştirebilir. Observer: Subject/Observer sözleşmeleri, BookAvailabilitySubject ve MemberObserver üzerinden transaction içinde NotificationService'e bağlanır. Bunlar yalnız eğitim ekranındaki örneklerden ibaret değildir; ilgili gerçek kayıt/iade akışlarında kullanılır.

## 3. Gerçek doğrulama kanıtları

Bu aşamanın sonuçları ayrı dosyalarda korunur; 10. ve 11. aşamaların kanıtları yeni çalıştırma gibi gösterilmez.

**Gerçek son sonuç: 374 pytest vakası başarılı, 0 başarısız/hata/atlandı; terminal süresi 277,45 saniye. Yeni Chrome çalışmasında 100 doğrulama başarılı, JavaScript hata listesi boştur.** Testler bağımsız SQLite dosyalarıyla yürütülmüştür; mevcut ürün işlevlerinde değişiklik gerektiren yeni hata bulunmamıştır.

- [Tam pytest JUnit çıktısı](audit/pytest-stage12.xml).
- [Kaynak, gizlilik ve vaka bazlı teslim denetimi](audit/release-stage12.json).
- [Yeni Chromium çalışması ve gerçek ekran görüntüleri](screenshots/stage12/ui-test-result.json).
- [Temiz ortam ve bağımsız veritabanı kurulum denetimi](audit/setup-stage12.json).
- [Son Markdown bağlantı denetimi](audit/documentation-links-stage12.json).
- [Gerçek Google Books denemesi](audit/google-books-stage12.json).

`release-stage12.json` testlerin geçti/başarısız/hata/atlandı sayılarını ve süresini içerir. Tarayıcı betiği rol, form, tema, responsive, ödünç/rezervasyon/iade/bildirim ve XSS için 100 doğrulamayı yeniden yürütmüştür. Beklenen giriş 401 ve yetki 403 yanıtları açıkça kaydedilir; diğer JS/HTTP hataları gizlenmez.

Yeni `.test-tmp/release-install` ortamına requirements.txt başarıyla kurulmuş; pip check, init-db, seed-demo, demo-accounts, check-db, tekrar çalıştırma, yönetici girişi ve sekiz özel sayfa toplam 12 denetimde sınanmıştır. Bu deney aynı Windows makinesinde temiz kopyadadır; ikinci fiziksel bilgisayar veya Linux/macOS denemesi olarak sunulmaz. Kaynak bağımlılıkları proje klasörü dışındaki geliştirici verilerine ihtiyaç duymaz; kurulum veritabanını komutla yeniden oluşturur.

Ayrıca gerçek Git indeksinden `git write-tree` ve `git archive` ile çıkarılan, .env/instance/sanal ortam içermeyen kopyada aynı 12 hazırlık denetimi yeniden başarılıdır. Bu dışa aktarılmış kopya yeni yorumlayıcıyla **42 başlangıç/Factory/Strategy testini 0,72 saniyede** geçmiştir. [Dışa aktarım kanıtı](audit/export-stage12.json) ve [42 vakanın JUnit çıktısı](audit/pytest-export-stage12.xml). Bu alt küme tam 374'e eklenerek yeni toplam oluşturulmaz; son belge/kanıt metni eklemeleri uygulamanın işlevsel dosyalarını değiştirmez.

Yedi UML/ER/akış çizimi [bu aşamada da yeniden çizilmiştir](audit/diagrams-stage12.json). İlk indeks kontrolünde Markdown satır sonlarındaki boşluklar ve bir belge üretim betiğindeki sonda boşluk temizlenmiştir. JUnit temizleme yardımcısının Windows terminalinde Türkçe çıktı kodlama hatası UTF-8 ile düzeltilmiştir; test sonuçları etkilenmemiştir.

Yayımlanan JUnit dosyalarından yalnız makine adı metadata'sı çıkarılmıştır. Vaka adları, sonuçlar, süreler ve hata bilgileri değiştirilmemiştir; asıllar Git dışında `.test-tmp/junit-private-originals` altında korunur. Bu işlem başarısız test gizleme değildir.

## 4. Hariç tutulan dosyalar ve yapılandırma

[.gitignore](../.gitignore) sanal ortamları, node_modules, önbellekleri, .env ve .env türevlerini, instance dizinini, SQLite/DB dosyalarını, günlükleri ve özel anahtar dosyalarını dışlar. [.env.example](../.env.example) yalnız boş anahtar alanları ve yerel HTTP çerez tercihini içerir. [.gitattributes](../.gitattributes) metin satır sonlarını ve ikili ekran görüntülerini belirler.

Özel parola veya API anahtarı depoya eklenmez. Kaynakta/documentation'da yer alan DemoYonetici ve DemoUye parolaları açık yerel test verileridir. Demo üye adresleri example.invalid alanını kullanır. Gerçek üyelerin SQLite dosyaları ve yedekleri yayın adayında bulunmaz. `scripts/check_release.py` aday dosya adlarını, yerel gizli değer eşleşmelerini ve belirgin anahtar biçimlerini tarar; bu kapsamlı bir güvenlik sertifikası değildir.

Veritabanı kurulum komutları:

```powershell
.\.venv\Scripts\python.exe -m flask --app app:create_app init-db
# Yalnız boş yerel gösterim kurulumu:
.\.venv\Scripts\python.exe -m flask --app app:create_app seed-demo
.\.venv\Scripts\python.exe -m flask --app app:create_app demo-accounts
.\.venv\Scripts\python.exe -m flask --app app:create_app check-db
```

Bağımlılıklar [requirements.txt](../requirements.txt) içinde sürüm aralıklarıyla tanımlıdır. Yerel test araçları isteğe bağlıdır; Node/Playwright uygulamayı çalıştırmak için gerekmez. Bir lisans seçilmemiştir; kullanıcı adına lisans atanmamıştır.

## 5. İlk commit ve main dalı

PowerShell'de proje kökünde, gerçek yazar bilgilerinizi girin. E-posta olarak kendi GitHub noreply adresiniz kullanılabilir; bu belgede sahte kimlik yoktur.

```powershell
$authorName = Read-Host 'Commit yazar adı'
$authorEmail = Read-Host 'Commit e-posta adresi'
git config --local user.name $authorName
git config --local user.email $authorEmail
git branch -M main
git add .
git diff --cached --check
git diff --cached --stat
git status --short
git commit -m "EBLG443: Kütüphane Yönetim Sistemi ilk teslimi"
```

Commit öncesinde `.env`, gerçek SQLite dosyası, sanal ortam veya anahtar listede görünmemelidir. Depoda zaten commit varsa ilk commit yeniden yaratılmaz; mevcut tarihçe üzerinde normal ek commit kullanılır. Kimlik yerel depoya yazılır; küresel Git kimliği değiştirilmez.

## 6. GitHub uzak deposu ve gönderim komutları

GitHub'da hedef ad/açıklamayla boş depo oluşturun. Yerel README zaten bulunduğundan uzak depoyu ayrıca README ile başlatmayın. Kendi gerçek HTTPS veya SSH adresinizi kopyalayın:

```powershell
$repoUrl = Read-Host 'Kutuphane-Yonetim-Sistemi gerçek GitHub depo adresi'
git remote -v
# origin yoksa:
git remote add origin $repoUrl
git push -u origin main
```

Origin varsa adresi önce doğrulayın; bu komutu ikinci kez eklemeyin ve mevcut adresi otomatik ezmeyin. GitHub kimlik doğrulaması yerel Git/credential manager üzerinden yapılmalıdır; token'ı URL'ye veya belgeye yazmayın. Bu komutlar hazırlanmıştır; bu aşamada çalıştırılmış push olarak raporlanmaz.

## 7. v1.0.0 sürüm kararı

Kararlı `v1.0.0` etiketi **oluşturulmamıştır**. Otomatik yerel kontroller başarılı olsa da anahtarsız canlı Google Books isteği tekrar kota engeli almıştır. Fiziksel telefon, ekran okuyucu ve Firefox/Safari denemeleri yürütülmemiştir. Ayrıca ilk commit/uzak yayın henüz tamamlanmamıştır. Bütün teslim kriterlerinin sağlandığı iddia edilemez.

[v1.0.0 sürüm notu taslağı](RELEASE_v1.0.0.md) hazırdır. Canlı sağlayıcı erişimi doğrulanıp kalan kabul kapsamı tamamlandıktan ve commit oluşturulduktan sonra:

```powershell
git status --short
git tag -a v1.0.0 -m "Kütüphane Yönetim Sistemi v1.0.0"
git push origin v1.0.0
```

Bu komutları şimdi uygulanmış saymayın. Git etiketi oluşturmak GitHub Release sayfasını otomatik yayımlamaz; Release ayrıca oluşturulmalıdır. Önce var olan etiketler `git tag --list` ile denetlenir; aynı etiket zorla yeniden yazılmaz.

## 8. Belgeler ve kalan işler

[README](../README.md), [Kurulum](KURULUM.md), [Testler](TEST.md), [Kalıplar](TASARIM_KALIPLARI.md), [Mimari/ER](MIMARI.md), [Kullanım](KULLANIM_KILAVUZU.md), dört UML kaynağı, ER ve gerçek ekran görüntüleri mevcuttur. Önceki başarısız denetim kanıtları silinmemiştir.

Kalanlar: gerçek commit yazar bilgisi, kullanıcı hesabında uzak depo oluşturma/gönderim, canlı Google Books kotasının çözülmesi ve belirtilen manuel/platform kabul denemeleri. Yerel ders gösterimi kapsamındaki mevcut işlevler korunur; internete açık üretim sertifikasyonu iddia edilmez.
