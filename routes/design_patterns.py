"""Gerçek sınıfları açıklayan, eğitim örnekleri açıkça etiketli kalıp sayfası."""
from datetime import timedelta
import inspect
from flask import Blueprint,render_template,request,abort
from security import login_required
from database import get_db
from models.book import Book
from services.loan_service import today
from patterns.factory_method import BookCreator,CREATORS
from patterns.adapter import GoogleBooksAdapter,GoogleBooksAPI
from patterns.strategy import PenaltyCalculator,StudentPenalty,TeacherPenalty,StandardPenalty
from patterns.observer import Observer,BookAvailabilitySubject

bp=Blueprint('design_patterns',__name__)

PATTERNS=[
    {'id':'factory','name':'Factory Method','category':'Yaratımsal','icon':'book',
     'definition':'Bir ürünün oluşturulmasını soyut bir metotla tanımlar; somut ürünü alt sınıflar seçer.',
     'problem':'Fiziksel kitap raf konumu, elektronik kitap dosya adresi ister. Rotaların her somut kurucuya bağlanması değişiklik maliyetini artırır.',
     'solution':'BookCreator.prepare_book(), alt sınıfın create_book() metodunu çağırır; dönen Book kendi türe özgü alanlarını doğrular.',
     'usage':'Kitap ekleme ve düzenlemede hizmet bir oluşturucu seçer; ürün doğrulanıp aynı işlemde SQLite’a yazılır.',
     'advantages':['Tür oluşturma mantığı HTTP ve SQL’den ayrılır.','Yeni oluşturucu ortak hazırlama akışını değiştirmez.'],
     'disadvantages':['İki tür için ek sınıflar gerekir.','Yeni türde SQL kısıtları ve arayüz seçenekleri de genişletilir.'],
     'classes':'Book · PhysicalBook · EBook · BookCreator · PhysicalBookCreator · EBookCreator',
     'file':'patterns/factory_method.py','source':BookCreator,'diagram':'uml-factory.svg'},
    {'id':'adapter','name':'Adapter','category':'Yapısal','icon':'loans',
     'definition':'Uyumsuz bir dış arayüzü, istemcinin beklediği ortak sözleşmeye dönüştürür.',
     'problem':'Google Books cilt verisi, Open Library eser ve baskı verisi döndürür. Uygulama ortak kitap alanlarını bekler.',
     'solution':'GoogleBooksAdapter ve OpenLibraryAdapter, BookDataProvider sözleşmesine uyar ve kendi HTTP istemcisinin verisini BookImportData biçimine dönüştürür.',
     'usage':'Gerçek Google araması ve seçilen kitap önizlemesi adaptörden geçer; düzeltilen form Factory Method ile kaydedilir.',
     'advantages':['Dış JSON biçimi uygulamaya yayılmaz.','Eksik alan ve güvenli kapak dönüşümü tek yerde yönetilir.'],
     'disadvantages':['Dış API şeması değişince adaptör güncellenir.','Google erişimi ve kota uygulamanın kontrolünde değildir.'],
     'classes':'BookDataProvider · GoogleBooksAPI · GoogleBooksAdapter · OpenLibraryAPI · OpenLibraryAdapter · BookImportData',
     'file':'patterns/adapter.py','source':GoogleBooksAdapter.adapt,'diagram':'uml-adapter.svg'},
    {'id':'strategy','name':'Strategy','category':'Davranışsal','icon':'chart',
     'definition':'Değiştirilebilir algoritmaları ortak arayüz arkasında toplar; bağlam çalışma sırasında strateji değiştirebilir.',
     'problem':'Üyelik türüne göre farklı gecikme ücretleri tek bir büyük koşul bloğuna dönüşebilir.',
     'solution':'PenaltyCalculator, ücrete PenaltyStrategy üzerinden erişir; StudentPenalty, TeacherPenalty ve StandardPenalty farklı algoritmaları uygular.',
     'usage':'İade anında üyelik türü SQLite’tan okunur. Kesin tutar hesaplanıp kuruş olarak iadeyle aynı işlemde kaydedilir.',
     'advantages':['Algoritma ve tarih hesabı ayrıdır.','Aynı hesaplayıcıda set_strategy() ile değişim yapılır.'],
     'disadvantages':['Yeni üyelik türünün strateji eşlemesi gerekir.','Tarife sürümleme ve tahsilat ayrı sorumluluklardır.'],
     'classes':'PenaltyStrategy · StudentPenalty · TeacherPenalty · StandardPenalty · PenaltyCalculator',
     'file':'patterns/strategy.py','source':PenaltyCalculator,'diagram':'uml-strategy.svg'},
    {'id':'observer','name':'Observer','category':'Davranışsal','icon':'bell',
     'definition':'Bir konudaki değişimi, abone olmuş gözlemcilere ortak bir güncelleme arayüzüyle bildirir.',
     'problem':'İade hizmetinin her rezervasyon sahibinin bildirim mantığını bilmesi sorumlulukları birbirine bağlar.',
     'solution':'BookAvailabilitySubject abone listesini yönetir; MemberObserver.update() NotificationService üzerinden mesaj kaydeder.',
     'usage':'İade veya stok artışında aboneler SQLite’tan kronolojik yüklenir. Bildirim ve iade aynı işlemde kesinleşir; rezervasyon başına tek mesaj vardır.',
     'advantages':['Konu ve gözlemciler gevşek bağlıdır.','Abonelikler veritabanından yeniden yüklenebilir.'],
     'disadvantages':['Senkron yayın işlem süresini uzatır.','Bir gözlemci hatası bütün işlemi geri alır.'],
     'classes':'Observer · Subject · BookAvailabilitySubject · MemberObserver · NotificationService',
     'file':'patterns/observer.py','source':BookAvailabilitySubject,'diagram':'uml-observer.svg'},
]


def page(result=None,error=None):
    patterns=[{**pattern,'code':inspect.getsource(pattern['source'])} for pattern in PATTERNS]
    return render_template('design_patterns.html',patterns=patterns,result=result,error=error)


@bp.get('/tasarim-kaliplari')
@login_required
def index():
    return page()


@bp.post('/tasarim-kaliplari/<pattern_id>/dene')
@login_required
def demo(pattern_id):
    result=None
    error=None
    try:
        if pattern_id=='factory':
            kind=request.form.get('book_type','physical')
            if kind not in CREATORS:
                raise ValueError('Geçerli kitap türü seçin.')
            row=get_db().execute('SELECT * FROM books WHERE book_type=? ORDER BY id LIMIT 1',(kind,)).fetchone()
            if row is None:
                raise ValueError('Bu tür için katalogda kitap yok. Önce Kitaplar bölümünden gerçek kayıt ekleyin.')
            source=Book.from_row(row)
            book=CREATORS[kind]().prepare_book(id=None,title=source.title,author=source.author,isbn=source.isbn,category_id=source.category_id,total_copies=source.total_copies,created_at='',
                                             shelf_location=source.shelf_location,file_url=source.file_url)
            result={'id':pattern_id,'lines':[f'Kaynak katalog kaydı: {source.title}',f'Oluşturucu: {CREATORS[kind].__name__}',f'Ürün: {type(book).__name__}',f'Tür: {book.type_label}','Ürüne özgü doğrulama başarılı; yeni kayıt oluşturulmadı.']}
        elif pattern_id=='adapter':
            row=get_db().execute('SELECT * FROM books ORDER BY id LIMIT 1').fetchone()
            if row is None:
                raise ValueError('Katalogda kitap yok; önce gerçek bir kayıt ekleyin.')
            identifiers=[{'type':'ISBN_13' if len(row['isbn'])==13 else 'ISBN_10','identifier':row['isbn']}] if row['isbn'] else []
            external={'id':str(row['id']),'volumeInfo':{'title':row['title'],'authors':[row['author']],'industryIdentifiers':identifiers}}
            draft=GoogleBooksAdapter(GoogleBooksAPI()).adapt(external)
            result={'id':pattern_id,'lines':[f'title → {draft.title}',f'authors → author: {draft.author}',f'industryIdentifiers → isbn: {draft.isbn or "Kayıtta ISBN yok"}','JSON mevcut katalog kaydından türetildi; canlı Google yanıtı değildir.']}
        elif pattern_id=='strategy':
            try:
                days=int(request.form.get('days','5'))
            except ValueError:
                raise ValueError('Geçerli gecikme günü girin.') from None
            if not 0<=days<=3650:
                raise ValueError('Gecikme günü 0–3650 aralığında olmalıdır.')
            calculator=PenaltyCalculator(StudentPenalty())
            lines=[]
            for strategy,label in [(StudentPenalty(),'Öğrenci'),(TeacherPenalty(),'Öğretmen'),(StandardPenalty(),'Normal Üye')]:
                calculator.set_strategy(strategy)
                lines.append(f'{label}: {calculator.calculate(today(),today()+timedelta(days=days)):.2f} TL'.replace('.',','))
            result={'id':pattern_id,'lines':lines+['Aynı PenaltyCalculator nesnesinde strateji değiştirildi.']}
        elif pattern_id=='observer':
            events=[]
            class DemoObserver(Observer):
                def __init__(self,label): self.label=label
                def update(self,book_id,title):
                    events.append(f'{self.label}: update({book_id}, {title}) çağrıldı.')
                    return True
            row=get_db().execute('SELECT id,title FROM books ORDER BY id LIMIT 1').fetchone()
            if row is None:
                raise ValueError('Katalogda kitap yok; önce gerçek bir kayıt ekleyin.')
            subject=BookAvailabilitySubject(row['id'],row['title'])
            first,second=DemoObserver('Gözlemci A'),DemoObserver('Gözlemci B')
            subject.attach(first)
            subject.attach(second)
            if request.form.get('detach')=='yes': subject.detach(second)
            count=subject.notify()
            result={'id':pattern_id,'lines':events+[f'{count} gözlemci güncellendi. Gerçek üye bildirimi oluşturulmadı.']}
        else:
            abort(404)
    except ValueError as problem:
        error=str(problem)
    return page(result,error),422 if error else 200
