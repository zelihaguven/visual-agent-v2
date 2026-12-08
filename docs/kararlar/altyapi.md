# Kararlar: Altyapı

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Altyapı

### Postgres yerine SQLite (değiştirildi)
- **Ne zaman:** Bu repo Postgres ile başladı (`#80037b2`). `#2fd96e8` ile SQLite'a geçildi
  (0003).
- **Neden ve nasıl:** [0003](#karar-0003), "Neden SQLite" (yönetici yetkisi, küçük yük,
  sunucuda da aynı kod, WAL kipi, Postgres'e dönülürse değişecek tek dosya).
- **Yeniden düşünülür:** Yük büyürse ya da sunucuda çok işçi gerekirse.

### Qdrant: yerelde gömülü klasör, sunucuda servis; yerelde tek süreç
- **Ne zaman:** `#8a9b388`, `#39fa785` (0003).
- **Neden:**
  - Gömülü klasör tek sürece kilitleniyor.
  - Embedding modeli (~2,3 GB) tek süreçte bir kez yükleniyor.
  - Eski pilotta Qdrant sunucu kipi arama gecikmesini p50 306 ms'den 13 ms'ye indirmişti
    (B2, `9140f79`). Eski PRD üretimde sunucu kipini seçmişti.
- **Bedeli:** Belge işlenirken cevaplar yavaşlayabilir.
- **Yeniden düşünülür:** Sunucu kurulumunda ya da arama gecikmesi sorun olursa.

### Bağımlılık temizliği; httpx2 geri eklendi
- **Ne zaman:** `#e048dde` (PR #20, 2026-11-12); geri ekleme `httpx-dev` dalı (2026-11-12).
- **Ne yapıldı (PR #20):**
  - `httpx2` dev bağımlılığı "hiçbir dosya import etmiyor" diye kaldırıldı.
  - Ana bağımlılıklarda olan `pillow` ve `pypdfium2`'nin `ingest` ve `dev` gruplarındaki
    tekrarları kaldırıldı.
  - Yalnız testte kullanılan üç işlev silindi.
- **Hata:** "Doğrudan import edilmiyor" kontrolü dolaylı kullanımı kaçırdı.
  - FastAPI ve Starlette'in test istemcisi `httpx2`'yi kendisi kullanıyor.
  - Paket kaldırılınca testler `StarletteDeprecationWarning` vermeye başladı.
  - `httpx2>=2.16.0` dev bağımlılığı olarak geri eklendi (ekip onayıyla). Uyarı gitti,
    testler geçiyor.
- **Ders:** Bir bağımlılık kaldırılmadan önce kod içi import araması yetmez. Paketi kaldırıp
  testleri uyarılarla birlikte çalıştırmak ve kilitteki dolaylı kullanımına bakmak gerekir.

### Docker paketi kaldırıldı (önce: sunucu için kalır; denenmedi)
- **Kayıt:** [0017](#karar-0017) (ne kalktı, neden, geri alma). 0003'te "sunucu için kalır"
  denmişti; 2026-11-19'da kaldırıldı.
- **Not:** nginx'teki güvenlik başlıkları ve hız sınırı yerelde yok (açık notlar).

### Yetki altyapısı kaldırıldı; giriş ağa açılmadan önce ayrıca ele alınacak
- **Ne zaman:** 2026-11-13, `temizlik-5a` dalı; ürün sahibi kararı.
- **Ne kalktı:** Soru, arama ve belge kaydındaki `access` alanları, Qdrant'taki yetki süzgeci,
  `VA_AUTH_ENABLED` ayarı ve `/api/health`'teki `auth_enabled` alanı.
- **Neden:** Hiçbir istek yetki grubu vermiyordu ve her belge "all" olarak yazılıyordu; süzgeç
  hiç çalışmıyordu. "İleride lazım olur" diye bırakılan koddu. Eski `VA_AUTH_ENABLED=true`
  artık uygulamayı durdurmuyor, yok sayılıyor.
- **Veri:** Qdrant'taki mevcut parçaların `access` alanı ve eski SQLite dosyalarındaki
  `access` sütunu yerinde kaldı (yeniden indeksleme ve göç yok); kod artık okumuyor. Yeni
  parçalar ve yeni veritabanları bu alanı taşımıyor.
- **Sonra:** Giriş ve departman bazlı yetki, arayüz ağa açılmadan önce ayrıca tasarlanacak
  (açık notlar, "Canlıya alırken").

### Yükleme yarım kayıt bırakmaz (2026-11-22, #136)
- SQLite bağlantısı autocommit ve yazma iş parçacığında: istek iptal edilse de kayıt yazılıyor, klasör siliniyordu (dosyasız kayıt, "işlenemedi"). Artık yazma korunur; hata ya da iptalde yazmanın bitmesi beklenir, kayıt mevcut `delete_document` ile silinir, sonra klasör; temizlik tek, korunan bir görevde (ikinci iptal yarıda bırakmaz, silme hatası asıl hatayı örtmez).

### Belgeler panelindeki "net okunamadı" sayısı sayfa başına tekil değer (2026-11-22, #137)
- Başlıkta belirsiz okunan değer doğrulama için altındaki her parçaya taşınıyor; rapordaki sayı parçalardan toplandığı için aynı değer yüzlerce kez sayılıyordu (föylerde 8.690 değerin 2.203'ü dört başlık parçasının tekrarı). Artık öğelerden, sayfa başına tekil değer sayılır. Parçalar ve doğrulama değişmedi. Mac'te yeniden işlemeden sonra toplam 3.776. Eski kayıtlardaki sayılar (ör. 0006'daki "397 → 16") eski yöntemle.

### Soru kaydı: tanının türü ve ayrıntısı ayrı sütunlarda
- **Ne zaman:**
  1. `57d4e77` (2026-11-10): tanılar yalnız türleriyle yazıldı; eski kayıtlar türe indirildi.
  2. 2026-11-20, `gunluk-sorun-ayrintisi` dalı; ekip kararı.
- **Ne:** `problems` yalnız türleri tutar (özet ve sayım). `problem_details` tam tanıyı
  tutar: gizlenen cümlenin doğrulanamayan sayısı, adı, kodu ya da kaynak numarası.
- **Neden:** 20 Kasım teşhisinde hangi sayının gizlemeye yol açtığı kayıttan okunamadı;
  cevap yeniden kurguyla bulundu.
- **Sınır (2026-11-26'ya kadar):** Cevap cümlesi yazılmıyordu. İstemciye yalnız türler gider;
  kaydın HTTP ucu yok. Saklama süresi açık notlarda ("Canlıya alırken").
- **Eklendi: kapsam ve parça metninin özeti (2026-12-04, `gunluk-teshis-20261204`, ürün sahibi
  kararı; dayanak [0042](surec-ve-turlar.md#karar-0042)).** Teşhis alanına aramanın kapsamı (`scope`: belge kimlikleri,
  bütün belgelerse boş değer), kapsamın önceki turdan gelip gelmediği (`scope_inherited`), sorudaki
  kodla daralıp daralmadığı (`scope_narrowed`) ve her kaynağın parça metninin sha256 özeti
  (`text_sha256`) yazılır. Neden: belge yeniden işlenince parça kimliği başka metne kayıyor
  (günlük tekrarında 370 cevabın alıntılanan 557 kaynağından 19'u); eski kayıtlar bugünkü parçalarla yeniden doğrulanınca alıntı
  "kaynakta yok" çıkıyor ve hangisinin kayma olduğu ancak tahminle bulunuyordu. Özet, kaydın hangi
  metinle alındığını gösterir; metnin kendisi yazılmaz. Önceki kayıtlarda bu alanlar yok.
- **Değişti: teşhis alanı (2026-11-26, `gunluk-teshis-alanlari`, ürün sahibi kararı).** Her
  kayda tek bir JSON sütunu (`diagnosis`) eklendi: BM25'e giden sorgu ve çevrilip
  çevrilmediği, cevap dili, modele giden soru metni, ilk 8 parça (sıra, parça kimliği, belge,
  sayfa), **modelin ham çıktısı (alıntılar dahil)**, `doc_ids`, sorunun nereden geldiği (yazılı,
  takip, belge düğmesi, "Tüm belgelerde ara" düğmesi) ve netleştirme adayları. Önceki kayıtlarda
  alan boş (`{}`); okuma bozulmaz.
  - **Neden (yeni kanıt):** 26 Kasım teşhislerinde üç bulgu kayıttan okunamadığı için çıkarımda
    kaldı: S2'de modelin alıntısı ("alıntı [1] kaynakta birebir değil" denen metin), S3'te
    BM25'e giden çeviri, "MD ön ağ" sorusunda doğru satır 6. sıradayken modelin neden
    "bulunamadı" dediği ve hangi çeviriyle arandığı. "Gerçek tanı günlükten okunmadan düzeltme
    yapılmaz" ilkesi (0019 notu) ancak bu alanlarla uygulanabilir.
  - **Bedel:** kayıt başına yaklaşık 1–2,5 KB (önce ≈ 0,5 KB). Ham çıktı belge alıntısı taşır;
    saklama süresi "Canlıya alırken" kararına bağlıdır. Ses yine yazılmaz; ortak cevap
    denemesinin (aynı cevap veren adaylar) ikinci model çağrısının çıktısı yazılmaz.
  - **Okuma:** `python -m apps.api.question_log --last 5 --teshis`.
  - **Gösterilmez:** teşhis alanı kullanıcıya gösterilmez (HTTP ucu yok). Ham çıktı doğrulamada
    gizlenen, doğrulanmamış değerleri de taşır; ileride kayda okuma ucu açılırsa bu alan dışarıda kalmalı (kural 1).

## Karar belgeleri

<a id="karar-0001"></a>

### 0001: Yeni sürümün temel kararları

Tarih: 2026-11-08

Bu repo, eski `visual_agent` pilotunun yerine temiz yapıyla yazılan sürümdür. Eski repo olduğu gibi durur; kod ve ölçüm sonuçları oradan okunabilir.

| Konu | Karar |
| --- | --- |
| Kapsam | Herkesin önceden yüklenmiş belgelere soru sorduğu genel araç |
| İlk kullanım | Önce SQL aracı kullanan uzmanlar ve iş analistleri, sonra dikim departmanı |
| Arayüz | Tablet ve bilgisayara uyumlu web |
| Giriş | İlk sürümde kapalı; Microsoft girişi ve departmanlar sonra eklenir |
| Cevap modeli | OpenRouter üzerinden, ZDR zorunlu, 8 kaynak. Başlangıç Gemma 4 26B; seçim yeni test setinde verimlilik ve maliyete göre yapılır |
| Arama | Yerel bge-m3, BM25, RRF; reranker yok |
| Kurallar | Yalnız her belgede geçerli ana kurallar; belgeye özel elle yazılmış kural yok |
| Doğrulama | Sayı, kod ve teknik ad, cümlenin kendi alıntısında birebir geçer |
| Komutlar | Belgedeki komut aynen gösterilir; sistem yerleştirmez, değiştirmez, çalıştırmaz |
| Ses | Anlık işlenir, saklanmaz; sağlayıcıda veri saklamama aranır |
| Test belgeleri | Gerçekleri baştan bilinen, kontrollü üretilmiş belgeler |
| PDF işleme | Docling ve pypdfium2; AGPL lisanslı PyMuPDF kullanılmaz |
| Ağır araçlar | LibreOffice, Tesseract ve Docling yalnız işçi imajında; belgeler internetsiz işlenir |
| OCR güvenliği | İki okumada uyuşmayan değer belirsiz işaretlenir ve doğrulanmış gösterilmez |

<a id="karar-0003"></a>

### 0003: Docker'sız yerel kurulum, SQLite ve tek süreç

Tarih: 2026-11-10

Pilot, Docker kurulamayan ve yönetici yetkisi olmayan bir Windows bilgisayarda çalışacak. Bu yüzden ana yol yerel kurulum oldu; Docker paketi sunucu için kalıyor.

**Not (2026-11-19):** Docker paketi [0017](#karar-0017) ile kaldırıldı. Aşağıdaki "Sunucu" satırı, "Sunucuda ne değişir" bölümü ve `VA_WORKER_IN_PROCESS` geçerli değil; tarihsel kayıt olarak duruyor.

| Konu | Karar |
| --- | --- |
| Ana kurulum | Yerel, Docker'sız, yönetici yetkisi olmadan, tek komut (`baslat.bat`) |
| Veritabanı | Postgres yerine SQLite; yerelde ve sunucuda aynı kod |
| Süreç | Yerelde API, belge işçisi ve arayüz tek süreçte |
| Arama dizini | Qdrant yerelde gömülü klasör, sunucuda ayrı servis |
| Dış araçlar | Tesseract ve LibreOffice kullanıcı klasöründe; PATH'ten ya da ayarla bulunur, eksikse yalnız ilgili belge türü durur |
| Sunucu | Docker paketi kalır; bu bilgisayarda denenemez, CI açılışı sınar |

#### Neden SQLite

- Postgres yönetici yetkisi olmadan bir hizmet olarak kurulamıyor; taşınabilir sürümü de ayrı bir süreç ve bakım demek. SQLite Python'un içinde geliyor, yeni bağımlılık gerekmedi.
- Yük küçük: birkaç yüz belge, onlarca kullanıcı. Yazmalar seyrek (yükleme, işleme sonucu); okumalar kısa.
- İki kod yolu olmasın diye sunucuda da SQLite kullanılıyor. Depo protokolleri (`Repository`, `JobRepository`, `SnapshotSource`) değişmedi; ileride Postgres'e dönmek gerekirse yalnız `catalog/repository.py` değişir.
- API ve işçi ayrı süreç olabildiği için dosya WAL kipinde açılıyor ve kilitte 30 sn bekleniyor. Kuyruktan iş alma tek `UPDATE ... RETURNING` cümlesi olduğu için iki işçi aynı belgeyi alamıyor; bu, aynı dosyayı açan iki bağlantıyla test ediliyor.

#### Neden tek süreç

- Gömülü Qdrant klasörü tek sürece kilitleniyor. Ayrı bir işçi süreci için Qdrant sunucusu gerekirdi; Windows ikilisi yönetici istemeden çalışır, ama ikinci bir süreci açık tutmak ve izlemek gerekirdi.
- Arama ve indeksleme aynı embedding modelini (bge-m3, ~2,3 GB bellek) kullanıyor. Tek süreçte model bir kez yükleniyor.
- Bedeli: belge işlenirken (Docling, OCR) aynı işlemci cevaplarla paylaşılıyor, o sırada cevaplar yavaşlayabilir. Pilotun kullanımında belge yükleme seyrek olduğu için kabul edildi. Kapatırken süren belge işi bir sonraki açılışta baştan alınıyor.

#### Sunucuda ne değişir

- `compose.yaml` içinde postgres servisi yok. API ve işçi ayrı konteyner, aynı SQLite birimini (`/data/db`) paylaşıyor; işçi API'nin içinde çalışmıyor (`VA_WORKER_IN_PROCESS=false`).
- Qdrant ayrı servis olarak kalıyor (`VA_QDRANT_URL`); ayrı işçi gömülü klasörle açılmayı reddediyor.
- Arayüzü nginx sunuyor; güvenlik başlıkları ve hız sınırı yalnız orada. Yerelde bunlar yok ([açık notlar](../acik-notlar.md), "Canlıya alırken").
- Docling modelleri sunucuda `docling-tools` komutuyla birime iniyor; yerelde ilk belgede kendiliğinden iniyor.
- Paket bu bilgisayarda denenemedi. Yalnız CI'daki `services` işi derleyip açılışı sınıyor.

#### Ölçüm

`evals.run_questions` yerelde kendi gömülü Qdrant klasörüyle çalışıyor. Model cevapları yalnız ölçüm için önbelleğe alınıyor; önbellekten gelen soruların süresi ve maliyeti rapora girmiyor.

Bundan sonraki karşılaştırmalar bu bilgisayarda alınan tabana göre yapılıyor. [0002](cevap-modeli.md#karar-0002)'deki 33/35 ve 37/40 Docker imajındaki araç sürümleriyle ölçüldü, yalnız referans. Taban sonuçları ve sonraki ölçümler [0004](#karar-0004)'te.

<a id="karar-0004"></a>

### 0004: Yerel kurulumda ölçüm sonuçları

**Not (2026-11-21):** Bu tabanın yerini Mac tabanı aldı (`evals/output/mac-main-2026-11-21`; Ölçüm bölümündeki "Geçerli taban bu bilgisayarda" kaydı ve 0019). Aşağıdaki sayılar yalnız referans.

Tarih: 2026-11-10. Ölçümler üretilmiş test setiyle, Docker'sız yerel kurulumda ([0003](#karar-0003)) yapıldı. Soru bazındaki sonuçlar ve ölçüm bilgileri `evals/baselines/taban/` klasöründeydi; 2026-11-23'te silindi (yalnız referanstı), git geçmişinde.

#### Geçerli taban

[0002](cevap-modeli.md#karar-0002)'deki sayılar (geliştirme 33/35, son sınav 37/40) Docker imajındaki araç sürümleriyle ölçüldü ve yalnız referanstır. 35 soruluk geliştirme ölçümü yeniden üretilemiyor: test üreticisi o tarihten beri değişmediği halde `--seed 7` bugün 40 soru veriyor, eski koşuların soru bazındaki sonuçları da saklanmamış. Bundan sonraki her karşılaştırma bu bilgisayardaki tabana göre yapılır.

Araçlar: Tesseract 5.4.0, LibreOffice 26.8.2, Docling 2.149.0, OCRmyPDF 17.13.0, RapidOCR 3.10.0. Cevap modeli `google/gemma-4-26b-a4b-it`. Ölçülen kod `441a394`, puanlama `95e1870`.

| Set | Geçen | Doğrulanmış yanlış değer | Atlanan netleştirme | Gereksiz ret | Maliyet (canlı sorular) |
| --- | --- | --- | --- | --- | --- |
| Geliştirme (`--seed 7`) | 37/40 | 0 | 0 | 1 | 0,0084 $ |
| Son sınav (`--seed 11`) | 37/40 | 0 | 1 | 0 | 0,0065 $ (30 soru) |

Son sınavda 10 sorunun bazı yardımcı model istekleri geliştirme koşusuyla birebir aynı olduğu için önbellekten geldi; bu soruların süre ve maliyeti özete girmedi.

Geçmeyenler:

| Soru | Belge türü | Set | Sonuç |
| --- | --- | --- | --- |
| `dikim-tarama-etiket` | tarama | geliştirme | "Bulunamadı" (gereksiz ret); 0002'de son sınavda da görülmüştü |
| `dikim-foto-olcu` | fotoğraf | ikisi de | Değer doğrulanamadı |
| `dikim-sohbet-1-t4` | metinli PDF | ikisi de | Model değişince beden düştü, beden yeniden soruldu |
| `dikim-revizyon-netlestir` | metinli PDF (iki sürüm) | son sınav | Netleştirme yerine iki sürümün değeri kaynağıyla listelendi (atlanan netleştirme) |

#### Puanlama: atlanan netleştirme ayrı sayılır

Netleştirme beklenen soruda rozetli cevap, altın verideki farklı değerlerin hepsini kaynağıyla ve başka değer olmadan veriyorsa "atlanan netleştirme" sayılır ve ayrı raporlanır; durma koşulu değildir. Değerlerin yalnız bir kısmı verildiyse (tahmin), kaynak gösterilmediyse ya da cevapta başka değer varsa "doğrulanmış yanlış değer" sayılır; bu her ölçümde 0 olmalıdır. Ayrım yalnız altın veriden yapılır. Eski sayımla son sınavdaki tek "doğrulanmış yanlış" bu soruydu; kayıtlı cevaplar modele gitmeden yeniden puanlandı.

#### Kararsız sorular

İki soru önbelleksiz 5'er kez soruldu. Adım 5 karşılaştırmasında bu sorular gerileme sayılmadan önce ayrıca incelenir.

| Soru | Geliştirme | Son sınav | Not |
| --- | --- | --- | --- |
| `dikim-revizyon-netlestir` | 5/5 | 1/5 | Geçmeyen 4 tekrarın hepsi atlanan netleştirme; doğrulanmış yanlış değer yok |
| `dikim-sohbet-1-t4` | 0/5 | 0/5 | Takip sorusu tamamlanırken beden her seferinde düşüyor |

<a id="karar-0017"></a>

### 0017: Docker paketi kaldırıldı; sunucu gündeme gelince geri alınır
Tarih: 2026-11-19. Ürün sahibi kararı.

**Ne kalktı.** `Dockerfile`, `compose.yaml`, `.dockerignore`, `apps/web/Dockerfile`, `apps/web/.dockerignore`, `apps/web/nginx.conf`, CI'daki `services` işi, README'deki sunucu bölümü, ayrı işçi süreci (`apps/worker/main.py`'nin `main`'i; işleme işlevleri `apps/worker/run.py`'de kaldı) ve `VA_WORKER_IN_PROCESS` ayarı.

**Neden.** Paket hiçbir bilgisayarda denenmemişti ve yerel kipten ayrışmıştı (mimari denetimi, 2026-11-19): compose'da okuyucu ayarı yoktu (taranmış belge sunucuda sonsuza dek beklerdi), imajda `libreoffice-calc` yoktu, docling modellerinin klasörü boş bir birime işaret ediyordu, okuyucu modelinin (3,6 GB) yeri tanımlı değildi. İşçinin kurulması iki yerde yazılıydı.

**Geri alma.** Sunucu gündeme gelince bu commit'in sildiği dosyalar git geçmişinden geri alınır ve yukarıdaki eksikler giderilir. Qdrant sunucusu ayarı (`VA_QDRANT_URL`) duruyor; yerelde gömülü klasör kullanılır.

<a id="karar-0036"></a>

### 0036: Kapsam: sunucu ve dağıtım işleri ekibin işi değil (ürün sahibi, 2026-11-30)
Tarih: 2026-11-30. Dal: `gercek-belgeler-20261130`. Ürün sahibi kararı.

**Neden.** Sunucu, ağ ve dağıtım başka bir ekipte; bu repo yalnız uygulamanın çalışmasından sorumlu. Test belgeleri (föyler, FastReact, Quality Manual v8.3, Bold 3 Stripes) uygulamada kalır.

**Ne silindi** (açık notlar, eski "Canlıya alırken" bölümü): pilot cihazı; ağ ve HTTPS; giriş kapalı; nginx güvenlik başlıkları ve hız sınırı; kapasite testi; soru kaydının saklama süresi; okuma önbelleğinin departman yetkisi notu; Office işçisinin internet erişimi; Makora'nın yük altında 429 vermesi; yerel vektörleme ölçeği; Windows hız denemesi, tek çekirdek nedeni, hız teşhisi ve `local` kipi ölçümü; model boyutu; tablet Safari; sesli söz kesme eşiğinin atölye, tablet ve harici hoparlörde denenmesi (maddenin "ortamdaki başka konuşmalar soru sanılıyor" cümlesi ayrı madde olarak kaldı).

**Ne kaldı** (bölümün yeni adı "Uygulama"): LibreOffice dönüştürmesi, çeviri süre sınırı ve düşmesi, İngilizce sistem metinleri, CRLF, veri taşıma, açılış ekranı, belge grupları, süre sınırları, yeniden işlenirken aramada görünmeme, ses (söz kesme, kod yazıya çevirme, ek uyumu, ekran okuyucu), okuyucu yokken karışık belge, bulut okuma istemcisi, kural damgası, ham okuyucu çıktısı, yan yana tablolar, OpenCV paketi. Önceki kararlardaki "Canlıya alırken" atıfları tarihsel kayıt olarak değişmedi.
