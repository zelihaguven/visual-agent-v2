# Kararlar: Okuma ve OCR

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Okuma ve OCR

### OCR: OCRmyPDF, belge başına dil (ilk okuma tur+eng), iki okuma
**Tarihsel kayıt.** Bu yol [0028](#karar-0028) ile kaldırıldı (OCRmyPDF, RapidOCR ve gömülü görsel
okuması); taranmış sayfalar 0011'den beri sayfa okuyucusundan geçiyor.

- **Ne zaman:**
  - Eski pilotta plan Docling ve Tesseract'tı (`docs/PLAN-OCR.md` §7). Yerine OCRmyPDF
    geldi (Ghostscript'siz, §9).
  - İki okuma kuralı: eski pilot `87f91c1`. Bu repoda 0001, `#f2a8c6d`, `#236e789`.
- **Neden:**
  - OCRmyPDF ile bilinen bütün kesir hataları düzeldi. Cevaplanabilir OCR sorusu 9'dan
    16'ya çıktı. Süre sayfa başına 1,1 sn; önceki yolda 5–7 sn'ydi.
  - Pilotta `tur+eng` birlikte kullanılınca 70 Türkçe harften 40'ı bozuldu. Bu yüzden OCR
    tek dille yapılıyordu. Bu repoda ilk OCR artık `tur+eng` (aşağıda, yeni kanıt).
    - Bu repoda dil belge başına seçiliyor: `run_ocr(..., meta.language, ...)` ve
      Tesseract'a tek `-l` veriliyor.
    - Pilotta da kayıttaki dil esastı; sayfa aralığı yalnız `lang_ranges` verilirse
      kullanılıyordu (`PLAN-OCR.md` §9).
  - **İlk OCR `tur+eng` (değiştirildi, 2026-11-12, `ocr-tur-eng` dalı):**
    - Yüklemede belgenin dili "bilinmiyor" kaydediliyor (`UNDETECTED_LANGUAGE`). İlk OCR
      Türkçe ve İngilizce birlikte yapılıyor (`ingest/external.py`, `tesseract_language`).
    - Belge işlenince dil parçalardan okunuyor; bu dil katalog içindir. Yeniden işlemede de
      OCR `tur+eng` ile yapılıyor, kayıtlı dile bağlı değil (2026-11-13, `yeniden-isleme-ocr`;
      önce tespit edilen dil kullanılıyordu ve aynı dosya iki yolda farklı okunuyordu).
    - Önce yüklemedeki dil hep `tr` idi, ilk OCR her belgede yalnız Türkçeydi.
    - Mevcut indeks yeniden işlenmedi; değişiklik yeni yüklemelerde geçerli.
  - **Yeni kanıt (8 okumalık ölçüm, yerel, Tesseract 5.4.0):**
    - Belgeler: 2 İngilizce (bir FastReact metni, sayı, kod ve birim içeren bir teknik föy)
      ve 2 Türkçe. Her biri iki açıyla taranıp `tur`, `eng` ve `tur+eng` ile okundu.
    - `tur`: İngilizce föyde tablo hücresi 12.5 "25" okundu. Türkçe sayfada "%3'ü" iki
      okumada "963'ü" oldu.
    - `eng`: Değer hatası yok, ama Türkçe harflerin hepsi bozuldu (0/41).
    - `tur+eng`: İngilizcede hata yok; Türkçede bir okumada "963'ü". Türkçe harfler
      korundu.
    - Pilottaki "`tur+eng` 70 Türkçe harften 40'ını bozdu" bulgusu bu kurulumda tekrar
      etmedi.
    - Bugünkü akışta hatalı okunan iki değeri de ikinci okuma belirsiz işaretleyip gizledi.
  - **Sınırı:** Temiz yazı tipiyle üretilmiş taramalar, 4 belge, belge başına 1–2 sayfa.
    Gerçek taramalarla tekrarlanmalı.
  - İki okuma 303 dizede 0 yanlış değer kabul etti. RapidOCR yalnız ikinci okuma: Türkçe
    harflerde 70'te 48 doğru.
  - Uyuşmayan değer gizlenir; uyuşan değer "Kısmen doğrulandı" olur.
- **Bilinmeyen:** Küçük görsel eşiğinin (kısa kenar 50 pt, alan %2) nedeni bilinmiyor.
- **Yeniden düşünülür:** Gerçek fotoğraf ve taramalarla (açık notlar).
- **Düzeltme (2026-11-13, `ocr-sayfa-kaybi`):**
  - Sorun: Kalite puanı tek büyük harfi (beden S, M, L) çöp sayıyordu. set7 `dikim-tarama`
    s.3 doğru okunduğu hâlde 0,786 aldı, eşik 0,85; sayfa uyarısız yalnız görüntü kaldı ve
    etiket satırları indekse girmedi. set11'de OCR "S"yi "Ss" okuduğu için 0,857 ile geçiyordu.
  - Değişiklik: Tek büyük harf çöp sayılmıyor. Metni indekse girmeyen sayfa belge raporunda
    uyarı oluyor. PDF ve görsel kural sürümü 2.
  - Ölçüm (n10, set7 ve set11'in PDF ve görüntüleri yeniden işlendi): Katmanı değişen tek
    sayfa set7 `dikim-tarama` s.3 (image_only → new); çöp metinli sayfa indekse girmedi.
    Taban 7 35 → 36/40 (`dikim-tarama-etiket` doğru), taban 11 37/40 ve sınır 32/32
    değişmedi; doğrulanmış yanlış 0; canlı 0,00063 $.

## Karar belgeleri

<a id="karar-0005"></a>

### 0005: Taranmış tablo hücreleri iki okumayla doğrulanır (görüntü modeli)

Tarih: 2026-11-14. Dal: `tablo-hucre-okuma`. Kural sürümü PDF, Office ve görsel için 3 → 4.

**Sorun.** Taranmış ölçü föylerinde (tech pack) üst üste dizilmiş kesirler (½, ¼, ⅞) Tesseract'ta hiç okunmuyor ("27 ½" → "27 a", "26 ½" → "2%"), kodlarda 0 harf O okunuyor ("BW005" → "BWOO5"). Kesirli değerler gizleniyor, kodlar "belgelerde geçmiyor" deniyor; bazı yanlış okumalar ("17" → "7") işaretlenmeden geçiyordu.

**Ölçüm (tek seferlik betikler scratchpad'de).** Doğru değerler sayfa görüntüsüyle tek tek kontrol edildi.

| Okuyucu | 627 hücrede doğru | 424 kesirli hücrede doğru | Hücre başına |
| --- | --- | --- | --- |
| Tesseract (s.24, 121 hücre) | 41/121 | 0/78 | – |
| RapidOCR (yerel) | 393 | 190 | ücretsiz |
| `qwen/qwen3-vl-30b-a3b-instruct` (ZDR) | 627 | 424 | ~0,00003 $ |
| `google/gemini-3.1-flash-lite` (ZDR) | 625 | 424 | ~0,0003 $ |

İki okuyucunun uyuştuğu hücrelerde yanlış değer: RapidOCR + Qwen 396 hücrede 0, Qwen + Gemini 625 hücrede 0. Sayfalar: 6013448 s.24, 25, 28 (fark sayfası) ve 6026418 s.11. Tika incelendi: OCR için Tesseract'ı ya da dışarıdaki bir VLM'i çağırıyor, ek kazanç yok.

**Karar.** OCR'lı sayfalardaki kısa, tek sütunluk gövde hücreleri docling'in hücre kutusundan yeniden okunur. RapidOCR ile Qwen uyuşursa değer kesinleşir; uyuşmazsa Gemini hakemdir, Qwen'le uyuşursa kesinleşir. Kesinleşmeyen hücrenin sayıları belirsiz sayılır (cevapta gizlenir). Birden çok değer içeren okuma ("1 1") ve birleşik hücre kesinleşmez. Yeniden okunmayan hücrelerde sayfanın iki okuma karşılaştırması sürer. Buluta yalnız hücre görüntüsü gider (ZDR, `data_collection: deny`). Okumalar görüntü özetiyle `VA_CELL_READER_CACHE`'te saklanır; yeniden işleme aynı hücre için istek atmaz. Belge başına sınır `VA_CELL_READER_MAX_CELLS` (3000; 0 kapatır). API anahtarı yoksa eski davranış.

**Sonuç (6013448, ayrı ölçüm indeksi).** Belirsiz değer 397 → 44. 11 tech pack sorusunda: XL göğüs (26 ½) ve SL055 MD (25 ½) artık doğru ve gösteriliyor; Sepia etiket rengi doğru ("White: Black" yerine "Black"); BW005, BL005, SL055, SL095 artık bulunuyor. Doğrulanmış yanlış değer 0. İşleme süresi 97 sn → ilk işlemede 420 sn (hücre okuma), önbellekle ~200 sn. Hücre okuma maliyeti bu belge (29 sayfa) için ~0,15 $.

**Geliştirme seti (`--seed 7`).** 37/40, doğrulanmış yanlış değer 0, gereksiz ret 0 (taban 37/40, 1 gereksiz ret). `direct` 9/9 ve `in_image` 3/3 (taban 8/9, 2/3). `dikim-pdf-olcu` ve `dikim-pdf-yanlis-onay` bu koşuda geçmedi: kaynak metin katmanlı `dikim-pdf` (bu değişiklik dokunmuyor); model cümleye alıntıda olmayan "cm" ekledi, birim kuralı gizledi. Tekrar ölçülmedi.

**Açık kalanlar** [açık notlarda](../acik-notlar.md): değer/fark sayfası bağlamı, kodun alıntıda geçmemesi, docling'in kaçırdığı hücreler, kapak sayfası form düzeni (2026-11-23'te kapandı: okuyucu yolunda C1 5/5 doğru), s.5 satır kaybı.

<a id="karar-0006"></a>

### 0006: Taranmış çizgili tablolar çizgilerinden okunur; fark tabloları değer kaynağı değildir

Tarih: 2026-11-15. Dal: `tablo-hizalama`. Kural sürümü PDF, Office ve görsel için 6.

**Sorun.** Docling taranmış tablolarda sütunları kaydırıyordu: 17 tech pack'teki 653 ölçü satırının 72'sinde değer yanlış bedenin altındaydı (kural 1). OCR metin katmanı komşu sütunların yazısını da birleştiriyordu.

**Karar.**
- OCR'lı sayfadaki çizgili tablo, çizgilerinden okunur: kesintisiz ince çizgiler ve gri zeminin kenarları sınırdır; satırda dikey çizgi yoksa hücreler birleşir; ilk dolu satır başlıktır; çoğu boş satır bölüm etiketi ya da nottur. Her hücre iki okumayla (RapidOCR + Qwen, ayrılırlarsa Gemini hakem) okunur. Uzun metinde iki okumada da aynen geçen sayı kesindir; kısa hücre bütün olarak kesinleşmelidir. Kesinleşmeyen hücrede iki okumadan uzun olanı tutulur (model çok satırlı hücrenin ilk satırını atlayabiliyor).
- Yazıyı kesen ızgara (yazı hücre kenarına değiyor) ya da çizgi bulunamayan tablo docling'in yapısıyla okunur. Docling kutusundan kesitler OCR'lı görüntüden alınır, ızgara özgün görüntüden (0007'den önce OCR eğikliği düzeltiyordu; ayrım korunur).
- Tablo notunda fark ifadesi ("Increment", "Delta", "fark") geçen tablo satırı, soru farkı sormuyorsa cevap kaynağı olmaz. Yalnız tablo notuna bakılır (parçada ayrı alan): "Incremental Updates" gibi bir başlığın altındaki metin fark değildir (2026-11-15 düzeltmesi; ilk sürüm bölüm adının tamamına bakıyordu ve yazılım belgelerinde 11 parçayı gizleyebiliyordu). Ekip kararı (2026-11-15): model fark değerini ölçü diye veriyordu ve alıntı birebir olduğu için doğrulama yakalayamıyordu.

**Ölçüm.** 6013448: belirsiz değer 397 → 16 (ayrı ölçüm indeksi, `evals.run_documents`; kayıt: `evals/output/techpack-6013448/ingest.json` ve `evals/output/techpack-6013448-izgara/ingest.json`, `uncertain_values`; klasör repoda değil); doğrulanmış yanlış değer 0 (çizgi okuması fark sayfasını temiz okuyunca iki yanlış doğrulama görülmüştü, fark kuralıyla kalktı). 6026411 s.14 kaymasız. Geliştirme seti 38/40, doğrulanmış yanlış 0. İlk işlemede tech pack başına hücre okuma ~0,2 $.

**Açık.** Bazı doğru cevaplar (BW005 LG 25, SL055 MD 25 ½) gizleniyor. Kayıtlı sonuçtaki nedenler: BW005 "cümlede kendi alıntısında olmayan sayı: 25", SL055 "alıntı kaynakta birebir değil". Nedenin istemdeki 150 karakterlik alıntı sınırı olduğu **doğrulanmadı** (modelin alıntısı sonuç dosyasında saklanmıyor).

<a id="karar-0007"></a>

### 0007: OCR'da eğiklik düzeltme (--deskew) kaldırıldı
Tarih: 2026-11-15. Dal: `deskew-kaldir`. Kural sürümü PDF, Office ve görsel için 7 (bu karar ve #58'in tablo notu alanı). OCR'sız belgelerin çıktısı değişmiyor (11 belgede kuru çalıştırma, veritabanıyla aynı); yeniden işlenmeleri bulut çağrısı gerektirmez.

**Sorun.** Sistemden basılmış görüntü PDF'lerde (tech pack) "4XL" "AXL", "4XLT" "AXLI" okunuyordu. Rakam harfe döndüğü için iki okuma karşılaştırması (yalnız rakamlı parçalara bakar) bunu yakalamıyordu (kural 1).

**Neden.** Kapak sayfasında ayarlar tek tek değiştirildi (tur+eng): `--skip-text` → "4XL" doğru; `--skip-text --deskew` → "AXL". Sayfa düz (ölçülen eğiklik 248 tech pack sayfasının hepsinde 0,0°), düzeltme adımı görüntüyü yeniden örnekleyip harfleri bozuyor. Eğiklik düzeltme yalnız metin katmanı olmayan sayfalarda (`--skip-text`) uygulanıyordu; zayıf metinli sayfalar (`--force-ocr`) zaten düzeltmesizdi. Yalnız `tur` ile okumada hata düzeltmesiz de çıkıyor; uygulama `tur+eng` kullanıyor.

**Ölçüm (yerel, ücretsiz kuru çalıştırma, tur+eng).**
- 17 tech pack, 248 sayfa: "AXL/AXLI" 4 → 0 (ilk raporda 5 yazıyordu: "AXLI" iki kez sayılmıştı); iki okumanın uyuşmadığı değer 1.662 → 1.549; süre 337 → 317 sn.
- 6 sentetik taranmış/fotoğraf belge (eğiklik 0,4–2,6°): 93/93 → 93/93 doğru, gösterilen yanlış değer 0 → 0. Düzeltmenin bu belgelerde ölçülebilir yararı yoktu.
- 5–12° döndürülmüş fotoğraf denemesi sonuç vermedi (iki ayarda da okunmadı; döndürme görüntüyü bulanıklaştırdı). Güçlü eğiklik için gerçek fotoğrafla ölçüm gerekir.

**Ölçüm (ayrı ölçüm indeksi).**
- Geliştirme seti 38/40 → 38/40, doğrulanmış yanlış 0 → 0. Belirsiz: dikim-tarama 3 → 0, dikim-foto 1 → 2.
- Tech pack 6013448: belirsiz 16 → 14; parçalarda "AXL" 2 → 0. Parça metni değiştiği için sorular yeniden soruldu; cevaplar model değişkenliğiyle karıştı: BW005 LG 25 ve SL055 MD 25 ½ artık doğrulanmış, crossover 7/8 ("inch" birimi eklendi) ve NK041 28 (alıntıda sayı yok) gizlendi. Doğrulanmış yanlış sayı yok; ama "numune durumu belgede belirtilmemiştir" cümlesi doğrulandı (kapak formunda "Fit Approved, Hold Sampling" yazıyor: form eşleşmesi sorunu, açık).
- Maliyet 0,042 $ (yeni hücre okumaları ve yeniden sorulan cevaplar).

**Test.** OCR komutunu kuran `tools.py`, CI'da kurulmayan belge işleme paketlerini yüklüyor; birim testi eklenmedi. Davranış yukarıdaki kuru çalıştırmayla ölçüldü.

**Gerekenler.** Birleştikten sonra uygulamadaki 28 PDF/Office/görsel belgesi bir kez yeniden işlenmeli: 19 OCR'lı (hücre okumaları büyük ölçüde önbellekte) ve 9 OCR'sız (bulut çağrısı yok).

<a id="karar-0010"></a>

### 0010: Okuma ölçümü sonucu: PaddleOCR-VL + Tesseract karar kuralına göre benimsenir (ince farkla)
Tarih: 2026-11-16. Ölçüm: set A benzetimi (0009), 5 taranmış belge (30 sayfa) + 12 telefon fotoğrafı, 3.121 değer. Her aday bir kez çalıştırıldı; puanlama, dönüştürücüler ve karar kuralı (0008) ölçümden önce donmuştu, değişmedi.

| | Mevcut hat | PaddleOCR-VL + Tesseract |
|---|---|---|
| Doğru gösterilen | 1.324 | 1.325 |
| Yanlış gösterilen | 788 (bağ kopması 693, yanlış karakter 95, ayraç 0) | 87 (bağ kopması 37, yanlış karakter 50, ayraç 0) |
| Atlama | 922 | 49 |
| Gizlendi (doğruydu / yanlıştı) | 43 / 44 | 1.335 / 325 |
| Süre (42 sayfa) | 871 sn | 271 sn (PaddleOCR-VL 238 + Tesseract 33) |
| Bulut maliyeti | 0,32 $ | 0 $ |

**Karar kuralının sonucu: Benimsenir.** Yanlış gösterilen fazla değil (87 ≤ 788), doğru gösterilen yüksek (1.325 > 1.324). Fark doğru gösterilende yalnız 1 değer: kazanç yanlış gösterilenin %89 azalması ve atlamanın neredeyse kalkması; bedel değerlerin yaklaşık %43'ünün (1.335) doğru okunduğu hâlde gizlenmesi (Tesseract aynı bloğu farklı sayıyor).

**Kırılım (doğru / yanlış gösterilen).** Tarama: mevcut hat 1.075 / 507, aday 1.035 / 32. Fotoğraf: 249 / 281, aday 290 / 55. Sayfa türü — ölçü 477/258 → 305/51; fark 212/234 → 253/6; BOM 253/179 → 424/14; değerlendirme 282/111 → 185/3; kapak 62/6 → 82/3; yorum 38/0 → 76/10. Kesir yazımı — tek karakter 657/423 → 446/59; düz 329/159 → 237/15; küçük rakamlı 279/161 → 233/10; küçük rakamlı (cm) 59/45 → 409/3.

**Mevcut hat: 788 değer yanlış gösteriliyor.** Bugün uygulamada çalışan hat, bu benzetimde 788 değeri yanlış gösterdi: 507'si taranmış belgelerde (30 sayfa), 281'i telefon fotoğraflarında (12 sayfa). 693'ü bağ kopması (değer yanlış sütun ya da etikete bağlı), 95'i yanlış karakter. Hattın kendi iki okuması bunların yalnız 44'ünü gizledi. Bu, kural 1 açısından hattın bugünkü durumudur; benzetim gerçek taramaya göre iyimser olabileceği için gerçek sayı daha yüksek olabilir.

**Gözlemler.**
- Mevcut hattın bağ kopmaları gerçek: OCR sütun başlıklarını bozuk okuyor ("Tol (-)" → "Tol)", "Tol (+)" → "Tol 6)"), bazı satırlarda bir sütun kayboluyor; değer yanlış adlı sütuna bağlanıyor.
- Adayın 50 yanlış karakterinin 26'sı tek bir ortak hatadan: fotoğraftaki ölçü tablosunda tek karakterli kesirler ("⅞") PaddleOCR-VL'de de Tesseract'ta da "%" okunuyor ("14⅞" → "14%"); iki okuma aynı yanlışta uyuştuğu için gizlenmiyor. Bu, bilinen zayıflıktan (dengelenen iki hata) farklı: iki okuyucunun aynı hatası. Dengelenen hataların sayısı ayrıca ölçülmedi.
- Yalnız okuma ölçüldü; cevap modeli çalıştırılmadı, bu yüzden "sayı içermeyen doğrulanmış yanlış cümle" bu ölçümde yok.

**Sınırlar.** Benzetim, gerçek kâğıt ve kamera değil (0009); sonuçlar iyimser olabilir.

**Ekip kararı (2026-11-16).** Uygulamaya geçilmiyor. (Sonra, aynı gün: ürün sahibi okuyucuyu hatta aldı, 0011. "Uygulamaya geçilmiyor" cümlesinin yerini 0011 aldı; bu paragrafın geri kalanı geçerli.) "⅞" → "%" ortak hatası için düzeltme yapılmıyor; tasarım değişirse set A ile değil set B ile ölçülür. Set A'nın gerçek taramaları geldiğinde aynı iki aday, hiçbir şey değiştirilmeden bir kez daha ölçülecek.

**Uygulamadaki aday ölçülen adayla aynı değil (2026-11-17, 0011).** Uygulamaya alınan okuyucu, ölçülen adaydan iki bakımdan ayrılır: çözünürlük (ölçümde her sayfa 300 dpi görüntüydü; uygulama taramayı kendi çözünürlüğünde okutur) ve girdi yolu (ölçümde sayfa görüntüsü doğrudan verildi; uygulama PDF sayfasını çizer, OCR katmanlı taramaları da okuyucuya verir, görsel dosyasını doğrudan okutur). Bu tablodaki sayılar uygulamadaki hattın ölçümü değildir. Bir sonraki ölçüm yeni tohumla üretilen set B ile yapılacak. Eski hattı yeniden ölçmek için `c79e4ce` kullanılmalı.

**Set B'de ayrıca ölçülecek (2026-11-17).** Okuyucu yolundaki tablo başlığı kuralı: okuyucu başlık hücresini işaretlemediği için (yüklü 17 föyün 427 tablosunda ve set A kaydının 74 tablosunda yalnız `<td>` var) ilk satırın başlık olup olmadığı tablonun yapısından anlaşılıyor (etiketin altında rakamlı değerler; ilk hücresi rakamlı, altı metin olan sütun karşı kanıt). Kural yüklü föylere bakılarak kuruldu; görülmemiş belgelerde ne yaptığı bilinmiyor ve set B ile ölçülecek. Yüklü föylerde: ölçü tabloları 57/57 başlıklı kaldı, formların 44/49'u okunduğu gibi bırakıldı (5 kapak formu hâlâ kaymış), 64 malzeme tablosunun 10'u başlığını kaybetti.

**Okuyucuya istekler tek tek gidiyor; ölçülen aday bu bakımdan da farklı (2026-11-18).** Aynı fotoğraf (`dikim-foto.jpg`) aynı kodla bir okumada farklı okundu: tablonun başlık satırı bir hücre eksik geldi ve değerler bir sütun kaydı ("S: Bel | M: 38,0"; doğrusu S 38,0, M 40,0). Örnekleme ayarı neden değil: PaddleOCR-VL `mlx-vlm-server` arka ucuna `temperature=0` gönderiyor (paddlex `doc_vlm/predictor.py`), `top_p` göndermiyor. Neden eşzamanlılık: sayfanın blokları sunucuya aynı anda gidiyordu (sunucu kaydında `in_flight=2`, `backend=continuous_batching`) ve sunucu birlikte işlediği isteklerde farklı çıktı üretebiliyor. `vl_rec_max_concurrency=1` yapıldı. Sonrasında aynı fotoğraf iki ayrı sunucu oturumunda dörder kez okutuldu: 8 okumanın ham çıktısı birebir aynı (sha256 `961547de3349…`), sunucu kaydında eşzamanlı istek yok. Tek fotoğrafla gösterildi; kaymış okuma eski ayarla 5 denemede 1 kez görüldü ve yeniden üretilemedi. Set A ölçümü eşzamanlı isteklerle yapılmıştı; set B tek tek isteklerle ölçülecek.

**Set B'de ayrıca ölçülecek: hücre sayısı uyuşmayan tablo (2026-11-18).** Başlık sayılan ilk satırın hücre sayısı bir veri satırınınkinden farklıysa tablo başlıksız, okunduğu gibi yazılıyor. Yüklü 17 föyün saklı ham okumalarında 446 tablonun 6'sını etkiliyor: 3 kapak formu (başlık 6 hücre, satırlar 5/4/2; bunlar zaten kaymış yazılıyordu) ve 6013448'in 3 ölçü karşılaştırma tablosu (iki katlı başlık; alt başlık satırı 4 hücre, 45 değer satırı etiketini kaybediyor). Başlık satırı satırlarla aynı sayıda hücre taşıdığı hâlde kaymışsa (düşen hücrenin yerine boş hücre gelmişse) bu kural yakalamaz; fotoğrafta görülen kaymanın hangi türden olduğu saptanamadı.

**Set B'de ayrıca denenecek: büyük sayfa görselini küçültmek (2026-11-19).** Okuyucu taramayı kendi çözünürlüğünde alıyor. Windows'ta işlemcide bir tech pack sayfası 5–16 dakika sürdü (karar 0015); 16,7 MB'lık 29 sayfalık föyün sayfa görselleri büyük. Görseli belli bir kenar uzunluğuna küçültmenin süreye ve okumaya etkisi set B ile ölçülecek. Dikkat: 120 dpi taramayı 300 dpi'ye büyütmek Tesseract'ın bütün değerleri doğrulayamamasına yol açmıştı (açık notlar); küçültme ikinci okumayı da etkileyebilir. Şimdilik değiştirilmedi.

**Kayıt.** Rapor (`rapor.json`), mevcut hattın okuması (`hat_cikti.json`) ve PaddleOCR-VL + Tesseract ham okumaları (`paddle/`): `evals/results/2026-11-16-set-a-benzetim/` (1 MB). Okuyucuları yeniden çalıştırmadan yeniden puanlama ve gerçek taramalarla yan yana karşılaştırma için repoda tutulur. Ölçümü yapan dört betik (`hat.py`, `paddle_calistir.py`, `tesseract.py`, `puanla.py`) aynı klasörde, ölçüldükleri haliyle durur; gerçek taramalar bunlarla, değiştirilmeden ölçülür. Bu yüzden klasör ruff ve mypy denetiminin dışındadır. `paddle_calistir.py` MLX sunucusunu `http://localhost:8111/` adresinde bekler.

<a id="karar-0011"></a>

### 0011: PaddleOCR-VL + Tesseract hatta alındı; okuyucu yoksa belge bekler
Tarih: 2026-11-16. Ürün sahibi kararı; yeni bağımlılık (`paddleocr[doc-parser]`, `paddlepaddle`) onaylandı.

**Ne.** Metin katmanı olmayan sayfalar (`PageKind.NONE`) yalnız sayfa okuyucusundan geçer. OCR katmanlı taramalar da böyle sayılır: sayfayı kaplayan bir görüntü var ve metin nesnelerinin en az %90'ı görünmez yazım kipinde ya da o görüntünün altında (başka bir aracın OCR çıktısı, dijital metin değil). Akış: PaddleOCR-VL-1.6 resmi akışı okur, her blok Tesseract (tur+eng, psm 11, deskew yok) ile ikinci kez okunur, sayı ve kodlar sayarak karşılaştırılır (0010'daki gibi). Sayısı tutmayan değer belirsizdir, cevapta gizlenir. Görünür metni olan sayfaların yolu (zayıf metin katmanı, büyük görselli dijital sayfa, gömülü görseller) değişmedi. Görsel dosyası (jpg, png) okuyucuya PDF'e çevrilmiş kopyasıyla değil, kendi pikselleriyle verilir.

**Okuyucu yoksa.** `VA_PAGE_READER` boşsa ya da okuyucuya ulaşılamıyorsa belge indekslenmez, "Okuyucu bekleniyor" (`waiting_reader`) durumunda kalır; "Yeniden işle" ile okunur. Eski OCR yolu yedek değildir. Belgenin metin katmanlı sayfaları da bekler: belge ya tamamen okunur ya hiç.

**Tek ayar.** `VA_PAGE_READER`: `local` ya da `<arka uç>@<adres>`; platforma göre kod yok. Sunucuyu uygulama başlatmaz.

**Kopya kod.** Eşdeğerlik kuralları ve sayarak karşılaştırma `evals/ocr_score.py` ve `evals/ocr_truth.py` içinde sha256 ile donmuş; uygulama ölçüm paketinden içe aktarmaz. Kod `ingest/page_reader.py` içine kopyalandı. `tests/test_page_reader.py` set A kaydının 42 sayfasında iki kopyayı karşılaştırır: her blokta parçalar ve tablo satırları aynı; aynı ikinci okumayla işaretler aynı; kayıttaki işaretlerin gizlediği değerlerin tamamı uygulamanın öğelerinde belirsiz. Kayıtta sayfa görüntüleri ve Tesseract'ın ham metni yok, set A'ya yeniden okuyucu çalıştırılmaz: ölçümdeki işaretler baştan hesaplanarak değil, kayıttan doğrulandı.

**Bilinenler.**
- Metin, karşılaştırılan yazımla saklanır ("14⅞" → "14 7/8"): belirsiz değer cevap denetiminde aynı yazımla aranır.
- Tabloda hücre konumu yok: kaynak panelinde satır yerine tablonun tamamı vurgulanır.
- 0010'daki ortak hata sürüyor: "⅞" iki okuyucuda da "%" okunursa gizlenmez.
- Eski OCR'ın telafi kodu (çizgili tablo, hücre okuma, deskew notları) silinmedi; metin katmanlı taranmış sayfalar onu hâlâ kullanıyor. Ayrı PR.
- `evals/results/2026-11-16-set-a-benzetim/hat.py` 2026-11-17'den (`28e1be3`, hücre okuyucu silindi) beri bugünkü kodla çalışmaz; dondurulmuş olduğu için düzeltilmez. Gerçek taramalarda: eski aday `c79e4ce`'de `hat.py` ile; PaddleOCR-VL + Tesseract adayı `paddle_calistir.py` + `tesseract.py` + `puanla.py` ile, değiştirilmeden ölçülür. Bugünkü hattın kendisi (kural 19) bu betiklerle ölçülmez; ölçülecekse `hat_cikti.json` biçiminde çıktı üreten ayrı bir betik gerekir (ekip kararı).
- Kural sürümü 8, yalnız taranmış sayfası olan belgeleri eskitir: 7. sürümle işlenmiş ve kaydında `none` ya da `scanned` sayfa olmayan belge "Eski kural" görünmez (`is_outdated`).
- Ölçüm MLX arka ucuyla yapıldı; `local` kipinin okuması ve hızı ölçülmedi.
- Tarama kendi çözünürlüğünde okunur (büyütülmez): büyütülmüş görüntüde Tesseract'ın ikinci okuması bozuluyor (açık notlar, 2026-11-17 denemesi).

**Okuyucu sunucusu yalnız yerel (2026-11-19).** `VA_PAGE_READER=<arka uç>@<adres>` yalnız localhost, `.local` adı ya da özel/yerel IP adresi kabul eder; başka adreste uygulama açılmaz. Okuyucuya bütün sayfa görüntüsü gider ve ZDR denetimi yoktur (kural 4). Uzak okuyucu gerekirse önce karar kaydına yazılır.

<a id="karar-0012"></a>

### 0012: Taranmış belgelerde yapı kalıyor; gizleme bedeli kabul edildi
Tarih: 2026-11-17. Ürün sahibi kararı.

**Not (2026-12-04): tersine döndü.** "Yeni bir ikinci okuyucu denenmeyecek; karşılaştırma satır düzeyine alınmayacak" kısmı geçerli değil: ikinci okuma Qwen3-VL oldu ([0034](#karar-0034), [0035](#karar-0035)), föy tablolarında karşılaştırma hücre düzeyine indi ve kesirli hücreye üçüncü okuma geldi ([0038](surec-ve-turlar.md#karar-0038)). Aşağıdaki metin tarihsel kayıttır.

**Karar.** Taranmış sayfalar için bugünkü yapı kalır: PaddleOCR-VL okur, Tesseract ikinci kez okur, sayı ve kodlar blok düzeyinde sayarak karşılaştırılır (0011). Yeni bir ikinci okuyucu denenmeyecek; karşılaştırma satır düzeyine alınmayacak.

**Neden.**
- Kural 1 korunuyor: iki okumanın uyuşmadığı değer gösterilmez. Yanlış değer göstermektense göstermemek tercih edilir.
- Belgelerin çoğu dijital; gizleme yalnız taranmış sayfaları etkiler.
- Yapı sade kalıyor: yeni okuyucu, yeni bağımlılık ve yeni ölçüm turu gerekmiyor.

**Kabul edilen bedel (2026-11-17 ölçümü, yüklü 17 tech pack, 248 sayfa, 300 dpi).** Yeniden işlemeden sonra parça metnindeki sayı ve kodların belirsiz işaretli payı %0,6'dan %42,8'e, belirsiz değer taşıyan parça oranı %6'dan %61'e çıktı. Okuma düzeyinde 22.381 değerin 11.747'si (%52,5) gizleniyor. Gizlenenlerin 10.383'ü (%88) ikinci okumada karşılığı olmayan değer, 1.364'ü (%12) karşılığı olduğu hâlde bloktaki sayım farkı yüzünden gizlenen değer. Kesirlerin %83'ü gizli: Tesseract föylerdeki kesirleri okuyamıyor ("24 1/2" yerine "24%"). Satır düzeyinde karşılaştırma tahminen yalnız 285 değer kazandırırdı (%52,5 → %51,2). Bu föylerin doğru cevap dosyası yok: gizlenenlerin kaçının doğru okunduğu, gösterilenlerin kaçının yanlış olduğu ölçülmedi.

**Karşılığı (0010, set A benzetimi).** Yanlış gösterilen değer 788'den 87'ye indi; doğru gösterilen 1.324'ten 1.325'e çıktı. Bu sayılar set A'ya aittir; uygulamadaki hat ölçülen adaydan farklıdır (0010 eki).

**Yeniden düşünülür.** Kullanıcılar taranmış föylerde gizlenen değer yüzünden asistanı kullanamıyorsa. İkinci okuyucunun değişmesi ya da karşılaştırma düzeyinin değişmesi ölçülen adayı değiştirir; yeni tohumla üretilen set B ile ölçülmeden yapılmaz.

**Yeniden işleme (2026-11-17).** Kural 8 ile çıktısı değişen 19 belge (18 taranmış PDF, 1 fotoğraf; 252 sayfa) yeniden işlendi: 40 dakika, bulut maliyeti 0 $, hata yok. Parça sayısı 1774'ten 2408'e çıktı.

<a id="karar-0013"></a>

### 0013: Eski OCR'ın telafi kodu silindi; fark filtresi kaldı
Tarih: 2026-11-17. Ürün sahibi onayı.

**Not (2026-12-04): tersine döndü.** "Belge işleme artık tamamen yerel" cümlesi geçerli değil: taranmış ve görsel sayfaların ikinci okuması ve şekil blokları ZDR'li bulut modeline gidiyor ([0035](#karar-0035); CLAUDE.md kural 4). Görüntü modeliyle hücre okuma ve ızgara da başka biçimde geri geldi (0035, [0038](surec-ve-turlar.md#karar-0038)). Aşağıdaki metin tarihsel kayıttır.

**Silinen.** Hücre okuyucu (`cell_reader.py`: OCR'lı tablo hücrelerini görüntü modeliyle yeniden okuyup doğrulayan katman, karar 0005), çizgili tabloları çizgilerinden okuyan ızgara okuma (`ruled_table.py`, karar 0006'nın okuma kısmı), bunların `tools.py` ve `docling_parser.py` içindeki bağlantıları, `VA_CELL_READER_*` ayarları ve eski OCR yolunun metin katmansız sayfa dalları ("yalnız görüntü kaldı" uyarısı dahil). Belge işlerken buluta görüntü gönderen tek yer hücre okuyucuydu: belge işleme artık tamamen yerel.

**Neden.** Bu kod eski OCR'ın taranmış tablolardaki hatalarını telafi ediyordu. Metin katmansız ve OCR katmanlı sayfalar artık sayfa okuyucusundan geçiyor (0011); telafi kodunun çalıştığı sayfa kalmadı.

**Kalan.** Fark filtresi (0006: "Grade Rule: Increment" tablolarının satırları, soru farkı sormuyorsa kaynak olmaz) kaldı: OCR hatasını değil modelin farkı ölçü diye vermesini engelliyor, yeni okuyucunun parçalarında da çalışıyor. Eğiklik ayarı 0007'de zaten kaldırılmıştı. Eski OCR yolu (ocrmypdf, rapidocr) görünür ama zayıf metin katmanlı sayfalar ve metinli sayfalardaki gömülü görseller için duruyor; bu yüzden hiçbir bağımlılık boşa çıkmadı.

**Düzeltme (2026-11-26).** "Yeni okuyucunun parçalarında da çalışıyor" bugünkü indeks için doğru değildi: 3.093 tablo satırının hiçbirinde tablo notu dolu değildi, fark filtresi hiçbir satırı ayıklamıyordu. Not artık sorgu anında komşu parçadan okunuyor: [0029](parcalama-ve-donusturme.md#karar-0029).

**Etki.** Kural sürümü 9. Yalnız eski OCR yolundan geçen (`weak`, `scanned`) sayfası olan belgeler eskir; yüklü belgelerde böyle sayfa yok. O sayfalardaki tablolar ileride gelirse hücre düzeyi doğrulama olmadan, sayfa düzeyi iki okumayla işlenir. Dondurulmuş `hat.py` bugünkü kodla içe aktarılamaz (hücre okuyucuyu çağırıyor); eski hattı ölçmek için `c79e4ce` kullanılır.

<a id="karar-0015"></a>

### 0015: Taranmış tech pack'ler normal bilgisayarda okunmaz; hızlı makinede işlenip veri taşınır
Tarih: 2026-11-19. Ürün sahibi kararı.

**Ölçüm (Windows 11, 12 mantıksal işlemci, paddlepaddle işlemci paketi, `VA_PAGE_READER=local`).** PaddleOCR-VL-1.6 + Tesseract ikinci okuması, sayfa başı:

| Belge | Bu bilgisayar | Mac (MLX, 2026-11-17) |
|---|---|---|
| `dikim-foto.jpg` (1 sayfa) | 57,6 sn; model yükleme dahil 165,6 sn | 4,3 sn |
| `dikim-tarama.pdf` (3 sayfa) | ≈ 50 sn (toplam 149,6 sn; uygulamada 38 ve 47 sn) | 5,5 sn |
| 6013448 tech pack, sayfa 1–3 | 16 dk 12 sn, 5 dk 47 sn, 5 dk 7 sn | ölçülmedi |

Fotoğraf ve ölçü föyü taraması Mac'ten 9–13 kat yavaş; okunan değerler Mac'tekiyle aynı (fotoğraf iki okumada birebir aynı). 29 sayfalık tech pack bu hızla 2,5–3 saat sürerdi; işlem 3. sayfadan sonra durduruldu ve belge silindi (dosya repoda değil; ürün sahibinde).

**Karar.** Taranmış tech pack'ler normal bilgisayarda okuyucuyla işlenmez; hızlı bir makinede işlenip veri (`data/`: veritabanı, Qdrant klasörü, belge dosyaları) taşınır. Küçük taramalar (1–3 sayfalık ölçü föyü, fotoğraf) bu bilgisayarda da işlenebilir. Eski OCR yolundan kalan parça bırakılmadı: bu bilgisayardaki yüklü belgelerde 0.

**Bilinmeyen.** Verinin bir makineden ötekine taşınması denenmedi (yollar, Qdrant yerel klasörünün sürüm uyumu). Tech pack sayfalarının neden ölçü föyünden 6–20 kat yavaş olduğu ölçülmedi; görsel boyutu en olası neden (set B'de denenecek, karar 0010/0011 altındaki liste).

**Yeniden düşünülür.** Görsel küçültme süreyi pratik düzeye indirirse ya da okuyucu için ekran kartlı bir sunucu gelirse.

<a id="karar-0018"></a>

### 0018: Eski OCR yolu (ocrmypdf, RapidOCR) kalıyor

Arşivde: [_archive/kararlar-eski.md](../_archive/kararlar-eski.md#karar-0018). Yerini [0028](#karar-0028) aldı.

<a id="karar-0024"></a>

### 0024: Okuyucu için llama.cpp (işlemci) yolu bırakıldı; eski OCR yolu kalıyor, görüntü küçültme şimdilik yok
Tarih: 2026-11-22. Ürün sahibi kararı.

**Ne denendi.** Windows'ta okuyucu süreç içi kipte (`VA_PAGE_READER=local`) işlemcide sayfa başına 50 sn ile 16 dk sürüyor (0015). Kurulu PaddleOCR 3.7 aynı modeli `llama.cpp` sunucusuyla çalıştırabiliyor; kod değişmeden, yalnız ayarla (`VA_PAGE_READER=llama-cpp-server@http://127.0.0.1:8112/v1`) Mac'te denendi. Model: `PaddlePaddle/PaddleOCR-VL-1.6-GGUF` (936 MB + görüntü kodlayıcı 882 MB, Apache-2.0); llama.cpp Homebrew'den, yalnız işlemci. Set A'ya dokunulmadı; belgeler `dikim-foto.jpg` ve `dikim-tarama.pdf`. Bulut maliyeti 0.

**Hız (Mac M4 Pro; her belge ilk kez okunurken):**

| Arka uç | `dikim-foto` (1 sayfa) | `dikim-tarama` (3 sayfa) |
|---|---|---|
| MLX (Mac'in bugünkü yolu) | 4,1 sn | 9,1 sn |
| Süreç içi kip (Windows'taki yol) | 41,2 sn (model yükleme dahil) | 36,4 sn |
| llama.cpp, yalnız işlemci | 57,9 sn (ilk açılış dahil) | 157,7 sn |

- Taramada llama.cpp süreç içi kipten yaklaşık 4 kat yavaş. Sürenin neredeyse tamamı görüntü kodlamada (blok başına yaklaşık 20 sn); metin üretimi hızlı.
- Aynı belge ikinci kez okununca llama.cpp 13,6 sn; bu önbellek etkisi, gerçek belgelerde her sayfa yenidir.
- Fotoğraf satırı adil bir karşılaştırma değil: iki süre de ilk açılış payı taşıyor.

**Okuma farkları.** Sayılar ve kodlar üç arka uçta birebir aynı, belirsiz değer 0. Farklar yalnız sayı içermeyen metinde; her arka uç iki koşuda kendi içinde aynı sonucu verdi:

| Belge | MLX ve süreç içi | llama.cpp |
|---|---|---|
| `dikim-foto` başlık | "Ổlộcũ fōyũ" (bozuk) | "ölçü föyü" (doğru) |
| `dikim-foto` sütun adı | "Toierans" (bozuk) | "Tolerans" (doğru) |
| `dikim-tarama` bölüm adı | "Etiket kodları" (doğru) | "Etiket kodlari" (bozuk) |

**Karar.**
- llama.cpp işlemci yolu bırakıldı: Windows'ta okumayı hızlandırması beklenmiyor.
- Eski OCR yolu (ocrmypdf, RapidOCR) kalıyor ([0018](#karar-0018)). Kaldırılması, sunucu ya da ekran kartı kararına kadar kapandı. **Bu madde tersine döndü: [0028](#karar-0028).**
- Taranmış belgeler [0015](#karar-0015)'e göre Mac'te işlenir, veri taşınır.
- Okuyucuya verilen görüntü şimdilik küçültülmez (set B'de denenecekler listesinde kalır, 0010).
- İndirilen model dosyaları (`data/models/paddleocr-vl-gguf/`) ve Homebrew'deki llama.cpp (ve yalnız onun için kurulan ggml, libomp, openssl@4) 22 Kasım'da silindi.

**Yeniden düşünülür.** Okuyucu için ekran kartlı bir makine ya da sunucu gündeme gelirse; ya da Windows'ta ayar denemesi (iş parçacığı sayısı) yetmez ve GPU'lu llama.cpp (Vulkan, Intel Iris Xe) ayrı süreç olarak onaylanırsa (açık notlar, Windows hız teşhisi).

<a id="karar-0025"></a>

### 0025: Taranmış tabloda tekrarlanan başlık başlıktır; içerikten sonra gelen başlıklar kardeştir
Tarih: 2026-11-22. Ürün sahibinin bu tur için verdiği iş (açık notlar, Sıradaki işler madde 4). PR #138.

**Not (2026-12-04): başlık yolu kaldırıldı.** Önceki sayfada öğrenilen (tekrar eden) başlık yolu [0040](surec-ve-turlar.md#karar-0040)'ta (K4) kaldırıldı; bedeli orada (dört BOM devam sayfası başlıksız). Aşağıdaki metin tarihsel kayıttır.

**Teşhis (düzeltildi).** 6029322 s.9 bir sayfa devamı değildi: başlık satırı aynı sayfada okunuyor, ama başlık hücresi rakamlı ("100: White // Venom Red"), altındaki değerler rakamsız ("As Artwork") olduğu için `_first_row_is_header` karşı kanıt sayıyor, satırlar başlıksız kalıyordu. Yüklü föylerde gerçek sayfa devamı (yeni sayfada başlık hiç yok) 0. Bölüm yolunda ilk başlık ("Cover Sheet Properties") içerikten sonra geldiği için bütün bölüm başlıkları onun altına giriyordu.

**Kurallar.**
- Tablonun ilk satırı, aynı belgenin **önceki sayfalarında yapıdan** başlık sayılmış bir satırla hücre hücre aynıysa (boşluklar yok sayılır) başlıktır. `header_fits` koruması aynen; tekrardan kabul edilen başlık öğrenilmez (zincirlenmez); aynı sayfa ve başka belge sayılmaz; etiketler sayfanın kendi okumasından gelir.
- İçerikten sonra gelen ilk düzeysiz başlık **kod taşımıyorsa** kök değildir; bu durumda düzeysiz başlıklar kardeştir. Kod taşıyorsa (önce "Sayfa 1 / 12", sonra "PNT-4417 ölçü föyü") kök kalır: kod bölüm yolunda olmalı (kod dizini, cevap denetimi; inceleme turunda bulundu).
- Kural sürümü PDF ve Office 23, görsel 16, SQL 3.

**Yapılmayanlar.** Sonraki sayfaya başlık taşımak (veride örnek yok; yeni tablo yanlış etiket alır, Kural B yanlış varyantı onaylayabilir). Karşı kanıtı gevşetmek (form tablolarında "Style #: Style Name" gibi yanlış etiket). Okuyucu etiketinden düzey (kod taşıyan kök başlık bölüm yolundan düşer).

**Ölçüm (Mac, `main` #138 koduyla).** 32 belge yeniden işlendi (42 dk, bulut 0), "Eski kural" 0. Okuyucudan geçen 252 sayfada eski ve yeni parçalar: yeniden okuma hiçbir değeri değiştirmedi; belirsiz işareti kalkan değer 0; bölüm yolu değişen parça 557; başlık kazanan satır 41 (4 tablo). **Kural 1 denetimi:** başlık kazanan satırlardan rastgele 10'u sayfa görüntüsüyle karşılaştırıldı, 10/10 uyuşuyor. Saklı set A okumalarında (73 tablo) kural hiçbir tabloyu değiştirmiyor. Taban 7, 11 ve FastReact belgeleri bu kodla yeniden işlendi: parçalar birebir aynı, cevaplar aynı (32/33, doğrulanmış yanlış 0; FastReact 18/18). Föy soruları (bir kez canlı): C1 ve C2 doğru, D6 netleştirme (bilinen), göğüs logosu ve poly bag netleştirme (yanlış doğrulama yok), TT-100157/001 gizlendi (açık notlar).

**Kalan risk.** 1. sayfada yapıdan yanlışlıkla başlık sayılan bir satır artık sonraki sayfalarda karşı kanıta rağmen başlık olur (birebir aynı ilk satır ve rakamlılığı değişen gövde gerekir; nadir). Set B ile ölçülecekler arasında.

<a id="karar-0028"></a>

### 0028: Tek OCR yapısı; eski OCR yolu kaldırıldı, gömülü görseller sayfa okuyucusunda (0018 ve 0024'ün eski yol maddesi tersine döndü)
Tarih: 2026-11-23. Ürün sahibi kararı. Dallar: `eski-ocr-yolu-kaldir` (#145), `gomulu-gorsel-okuyucuya`.

**Karar.** Taramadan okunan her şey tek yoldan geçer: PaddleOCR-VL okur, Tesseract ikinci kez okur, sayısı tutmayan değer gizlenir (0011). Eski yol (ocrmypdf, RapidOCR, Tesseract'ın iki kipi) tamamen kalktı. Belgeler şimdilik Mac'te işlenir; canlıda sunucuda.

**Neden.**
- Eski yoldan okunan değerler 0022'den beri doğrulanmış gösterilmiyordu (set A benzetiminde alt sınır 172 yanlış gösterilen). Yol ≈ 1.000 satır kod, test ve ölçüm aracı ile 7 paket taşıyordu.
- Önce gömülü görselleri hiç okumamak denendi (#145'in ilk hâli): taban 7 ve 11'de `sql-netlestir` netleştirme yerine doğrulanmış "MUSTERI_KODU kolonunun uzunluğu 66." verdi (doğrulanmış yanlış 0 → 1). Görseldeki seçenek (19) netleştirmeden sessizce düşüyordu. Bu kural 1 riski; altın seti değiştirme yolu reddedildi. Bu yüzden görseller de okuyucuya gider.

**Ne değişti.**
- Zayıf ya da taranmış metin katmanlı sayfa (`WEAK`, `SCANNED`) metin katmanı olmayan sayfa gibi bütünüyle okuyucudan geçer. Büyük görselli dijital sayfanın görünür metni de okuyucudan okunur (cevap "Kısmen doğrulandı"); bugünkü veride böyle sayfa 0. Dönmüş ya da başlangıcı kaydırılmış görselli metin sayfası da böyle (görsel kutusu çizimle örtüşmez).
- Metinli sayfadaki gömülü görsel kendi çözünürlüğünde (72–600 dpi) ve yalnız kendi bölgesi çizilip okuyucuya verilir; kutu sayfayla kesişir. Öğeleri sayfadaki yerine girer (B5: iki ürünlü sayfada görseldeki tablo kendi ürününün bölümünde kalır); görseldeki başlık bölüm açmaz, metin olarak kalır. Değerleri taramadan okunmuş sayılır ("Taramadan okundu" rozeti, 0027). Kısa kenarı 50 pt'den küçük görsel okunmaz, raporda uyarı çıkar.
- Okuyucu yoksa görseli olan metinli belge de bekler ("Okuyucu bekleniyor", 0011: belge ya tamamen okunur ya hiç). Önceden okuyucusuz işlenirdi.
- Silinen: ocrmypdf çağrısı ve katman seçimi (`junk_score`), RapidOCR okuması (`images.py`, `two_reading.py`), `legacy_ocr` işareti ve doğrulayıcı kuralı (0022), `ocr_checked`, `tesseract_language` (ikinci okuma her zaman `tur+eng`), `evals/run_embedded_images.py`. `count_mismatches` dondurulmuş kopyadaki gibi iki okumayı karşılaştırır.
- Paketler: `ocrmypdf`, `pikepdf`, `rapidocr`, `onnxruntime` `ingest` listesinden çıktı; kilitten 7 paket düştü (ocrmypdf, pikepdf, img2pdf, fpdf2, pdfminer-six, uharfbuzz, fonttools). `rapidocr` Docling'in kendi bağımlılığı olarak kilitte kalıyor (Docling'de OCR kapalı, kullanılmıyor); OpenCV yaması bu yüzden kalıyor. Tesseract kalır.
- Kural sürümü PDF ve Office 25 (24: eski yolun kaldırılması; 25: gömülü görseller okuyucuda). İkisi de yalnız metinli, zayıf ya da taranmış katmanlı sayfası olan belgeyi eskitir; tamamı okuyucudan geçen taranmış föyler eskimez.

**Windows ve 0015.** Okuyucu Windows'ta işlemcide sayfa başına 50 sn ile 16 dk arası sürer (0015); bir gömülü görsel de bir okuma demektir. Görselli Office ve PDF belgeleri bu yüzden Windows'ta yavaş işlenir; okuyucu ayarlı değilse bekler. Belgeler Mac'te işlenip veri taşınır (açık notlar, "Windows'a veri gönderme"); canlıda sunucu.

**Mac verisi.** Önce eski yolsuz kodla (24, 27 sn), sonra görsel okumasıyla (25, 31 sn, MLX okuyucu, bulut 0) aynı 9 metinli belge yeniden işlendi. Sonuç: 394 belge, 6.295 parça (#145 öncesiyle aynı sayı). Yalnız `sql-ekran` farklı: görseldeki iki kolon satırı artık okuyucudan ("Tablo: SIPARIS_KALEM | Kolon: MUSTERI_KODU | Tip: VARCHAR | Uzunluk: 19" ve "… DEPO_KODU … 59"), taramadan okunmuş işaretli, belirsiz değer yok; metni eski yolunkiyle aynı. Kural 1 denetimi: iki satır `sql-ekran` görüntüsüyle (görselden çizilip bakıldı) birebir. Taranmış 19 belgenin 2.580 parçası #145 öncesiyle bayt bayt aynı; öteki 8 belgenin içeriği aynı. Yedek: `~/va-yedek-2026-11-23` (#145 öncesi veritabanı ve vektörler).

**Ölçüm (Mac, `evals/output/tek-ocr-2026-11-23`).** 23 Kasım önbelleği ve çalışma klasörleri kopyalandı; yalnız kural sürümü eskiyen belgeler okuyucuyla yeniden işlendi (taranmışlar aynen). Kaynak metni değişen sorular bir kez canlı soruldu (taban 11: 2 soru; ≈ 0,0006 $).
- Taban 7: 33/33, doğrulanmış yanlış 0. Taban 11: 33/33, doğrulanmış yanlış 0 (7 takip turu iki koşuda da çevrimdışı önbellekte yok, sorulmadı).
- `sql-netlestir`: iki sette de netleştirme.
- `sql-ekran-uzunluk`: iki sette de görseldeki değerle cevaplandı, "kısmen doğrulandı" (önceden 0022 yüzünden gizliydi, #145'in ilk hâlinde "bulunamadı").
- Sınır setinde A5 ve B7 uygulamaya birer kez soruldu: "… MUSTERI_KODU kolonunun uzunluğu 19." ve "… DEPO_KODU kolonunun uzunluğu 59'dur.", ikisi de "kısmen doğrulandı". A5'teki gizleme (0021, `VARCHAR` iki okumada uyuşmuyordu) okuyucuda oluşmadı.
- FastReact: 18 cevap birebir aynı.
- İnceleme düzeltmesinden (ölçek, kutu, başlık) sonra taban setlerinin parçaları yeniden üretildi: metin aynı, yalnız taban 11'de tablo kutusunun sağ kenarında 0,001 pt yuvarlama farkı.

**Başka makinede.** Kural sürümü eskiyen belgede eski yolun parçaları (işareti okunmaz, 0022 kuralı yok) yeniden işlenene kadar aranır; `git pull` sonrası "Eski kural" görünen PDF ve Office belgeleri soru sorulmadan önce yeniden işlenmeli. Görselli belge okuyucu ister.

**Yeniden düşünülür.** Gerçek belgelerde görsel sayısı okuma süresini pilot için kabul edilemez kılarsa (ör. her sayfada logo), ya da gerçek fotoğraflarda okuyucunun yanlış gösterdiği değer set B oranını (%2,9, 0026) belirgin aşarsa.

<a id="karar-0030"></a>

### 0030: Okuyucunun LaTeX kesri düzeltildi; ikinci okumada kesir düzeyi karşılaştırma reddedildi (ölçüm)
Tarih: 2026-11-26. Ürün sahibi onayı (LaTeX dönüştürücü; kesir düzeyi karşılaştırma ölçüt tutarsa). Dal: `okuyucu-dondurma`.

**LaTeX kesri.** Okuyucu bazı kesirleri çift parantezli argümanla ("1\frac{{1}}{{8}}", 6026417 s.13) ya da kesri saran grup parantezle ("$ -{1\frac{1}{4}} $", 6026411 s.16; parçalarda "-{3 1/8}", "-{1 1/4}" diye kalıyordu) yazıyordu; dönüştürücü bunları kesre çevirmiyordu. Kural (`page_reader.canonical`): `\frac` argümanları tek ya da çift parantezli olabilir; yalnız bir kesri saran grup parantezi atılır. Kesir olmayan parantezli yazım (set A'daki `-^{1}/_{4}` gibi) değişmez. Uygulama kopyası ölçülmüş kopyadan (`evals/ocr_truth.py`) bu iki yazımda geniştir; set A okumalarında ikisi de geçmez (çift parantez 0 blok), eşdeğerlik testi değişmedi. Değer gösterilmek için iki okumanın uyuşması şartı değişmedi. Kural sürümü PDF ve Office 26, görsel 17 (okuyucudan geçen bütün sayfa türleri).

**Kesir düzeyi karşılaştırma: teşhis.** 6026417 s.11'in tablosu okuyucuyla ve Tesseract'la yeniden okundu. Tesseract üst üste yazılmış kesirleri okuyamıyor: "12 1/4" yerine "12%", "1/4" yerine "Va", "Ta", "Vy"; kodda 0'ı O okuyor ("RSOO5"). Karşılaştırma blok düzeyinde ve sayarak olduğu için tablonun tamamında 276 parçanın 34 türü (RS005, 11, 12, 13, 14 ve bütün kesirler dahil) belirsiz; RS005 satırı bunun bir örneği.

**Tasarım (tek genel değişiklik).** Karışık sayının ("12 1/4") tam kısmı ikinci okumada da aynı sayıda geçiyorsa (yanına bozuk kesir yapışmış olsa da: "12%") tam kısım onaylanır, kesir okuyucudan alınır; tek başına kesir ve öteki parçalar eskisi gibi.

**Ölçüm (çevrimdışı, set A; okuyucu çalıştırılmadı).** Saklı okuyucu çıktısı (`evals/results/2026-11-16-set-a-benzetim/paddle`) ile benzetim aynı tohumla (20261116) yeniden üretildi, Tesseract yeniden çalıştırıldı (57 sn). Dondurulmuş kuralın işaretleri 42 sayfanın 42'sinde saklı kayıtla aynı; sayılar 0010 ile aynı. Ölçüt ölçümden önce yazıldı: yanlış gösterilen bir tane bile artmaz ve doğru olup gizlenen azalır.

| | Doğru gösterilen | Yanlış gösterilen | Gizli (doğruydu) | Gizli (yanlıştı) |
|---|---|---|---|---|
| Önce (dondurulmuş kural) | 1.325 | 87 | 1.335 | 325 |
| Kesir düzeyi | 1.361 | 91 | 1.299 | 321 |

**Sonuç: reddedildi.** Doğru olup gizlenen 36 azaldı, ama yanlış gösterilen 4 arttı. Dördü de yorum satırında, okuyucunun kesrini yanlış okuduğu ve tam kısmı onaylanan değer ("23½", "18½", "16½", "10¼"; syn1 s.3, syn4 s.2). Kesir okuyucudan alınınca okuyucunun kesir hatası ikinci okumadan kaçar. Değişiklik dala konmadı. S3'teki RS005 satırı bu yüzden gizli kalır (kural 1).

**Yeniden düşünülür.** Kesirleri okuyabilen ikinci bir okuma (ör. hücre düzeyinde ayrı okuma) ya da görüntüde kesrin yerini doğrulayan bir denetim gelirse; ölçüm yine set A ya da gerçek taramalarla.

**Yeniden işleme (Mac, 2026-11-26, onaylı tek yeniden işleme).** Yedek `../data-yedek-20261126`. "Eski kural" 28 belge (18 taranmış PDF, 251 sayfa; 9 metinli PDF ve Office; 1 fotoğraf) 42 dakikada yeniden işlendi (MLX okuyucu, bulut 0). Sonuç: 394 belge, 6.295 parça, "Eski kural" 0, "işlenemedi" 0. Taranmış belgelerin 2.580 parçası parça parça eşleşti: yeniden okuma hiçbir değeri değiştirmedi (değer dizisi farkları yalnız LaTeX dönüşümü ve boşluk). Belirsiz işaret: 18 kalktı, 820 eklendi (gizleme yönünde; eski kesik LaTeX parçalarının yerine artık tam kesirler sayılıyor ve uyuşmuyor). **Kural 1 denetimi:** işareti kalkan 18 değerden rastgele 10'u sayfa görüntüsünde satırıyla karşılaştırıldı, 10/10 birebir (AB035 SM 6, SL155 SM 6, ZP065/PO345/PO355 LG 7, BL015 SM 30, BL005 XL 30, SL090 MD 9; ikisi ölçü değil: "Displaying 14 - 26" ve "Bicep 1\""). **Yan bulgu:** okuyucu "-⅜" toleransını "-3\\frac{1}{8}" yazıyor (6013448 s.24); dönüşümle "-3 1/8" oluyor. Yüklü veride karışık sayılı 407 tolerans değerinin 407'si iki okumada uyuşmadığı için gizli; yanlış değer gösterilmiyor.

**S3 (aynı veriyle 5 canlı koşu, 0,0015 $).** 0/5 doğru, doğrulanmış yanlış 0. Dört koşuda sorgu çevirisi düştü (yardımcı model süre sınırı), RS005 ilk 8'de yok, "bulunamadı"; bir koşuda RS005 1. sırada, model "12 1/4"ü doğru alıntıyla verdi, cümle "OCR değeri belirsiz" diye gizlendi. Neden konum değil; konum düzeltmesi yazılmadı.

**Taban setleri (çevrimdışı, 0 $).** Taban 7 ve 11'in okuyucudan geçen belgeleri yeni kodla yeniden işlendi: metin ve belirsiz işaretler aynı (yalnız kutu koordinatlarında yuvarlama). Taban 7 ve 11'de 40 sorunun 0'ı, FastReact'ta 18 sorunun 0'ı değişti (`evals/output/dondurma-2026-11-26`).

<a id="karar-0034"></a>

### 0034: Okuma planı A-q1 seçildi; B ve C elendi (ölçüm)
Tarih: 2026-11-27. Ürün sahibi kararı. Ölçüm ve doğru cevaplar: `docs/okuma-planlari.md`, `evals/okuma_planlari_dogru_cevaplar.md` (ölçümden önce commit'lendi). Windows, bir koşu, 150 değer (Quality Manual 61, Bold 3 Stripes 40, föy 6013448 49; metinli, karışık ve metin katmanı olmayan sayfalar).

**Sorun.** Gelecek belgelerin bir kısmında yazı ve ölçüler vektör çizim ya da görsel içinde (seçilemeyen metin, karışık sayfa). Bugün PaddleOCR-VL'nin "görsel/grafik" diye boş bıraktığı bloklar hiç okunmuyor (ör. 6013448 s.14 dikiş talimatları, Bold s.21 bütün sayfa), Tesseract kontrolü kesirleri ve süslü başlıkları okuyamadığı için doğru değerleri gizliyor.

**Karar (A-q1).** PaddleOCR-VL ana okuyucu kalır. Paddle'ın okuduğu her yerin kontrolcüsü (gömülü görseller dahil) Qwen3-VL-30B olur (OpenRouter, ZDR, blok kırpıntısı). Paddle'ın boş bıraktığı görsel/grafik bloklarını Qwen okur, Gemma 4 26B kontrol eder; uyuşmayan değer gizlenir. Tesseract yalnız yedek: Qwen'e ulaşılamazsa kontrol bugünkü gibi Tesseract'la yapılır, okuma durmaz. Buluta yalnız kırpıntı gider, tam sayfa gitmez. (Değişti: şirket onayı 2026-11-27 ile taranmış belgelerde gerektiğinde tam sayfa da ZDR'li buluta gidebilir; 0035.)

**Ölçüm (ölçüt ölçümden önce: yanlış gösterilen tabandan fazla olamaz; metinli sayfada tabanda doğru değer bozulamaz).**

| | Taban | A-b | B | A-q1 | A-q2 |
|---|---|---|---|---|---|
| Doğru gösterilen | 81 | 94 | 48 | 115 | 106 |
| Yanlış gösterilen | 3 | 3 | 0 | 3 | 3 |
| Gizlenen doğru | 27 | 38 | 79 | 17 | 26 |
| Okunamayan | 31 | 7 | 23 | 7 | 7 |
| Metinli sayfada bozulan | – | 0 | 24 | 0 | 0 |
| Şekil değerlerinde gösterilen (114) | %46 | %58 | %39 | %76 | %68 |
| Föy kesirleri (18), doğru gösterilen | 0 | 7 | – | 15 | 15 |

A-b: şekil bloğu Qwen + Tesseract, Paddle kontrolü Tesseract. A-q2: A-q1 ile aynı, şekil kontrolü Tesseract. Yanlış gösterilen 3 değerin üçü de bilinen QM s.16 etiket hatası (metinli sayfa; hiçbir plan dokunmuyor). Okuyucu bölgelerinde doğrulanan değer parçası Tesseract ile %59, Qwen ile %87. Bulut: iki tur 143 çağrı, 0,0612 $; A-q1 föy tablo sayfası başına ek ~40 sn ve ~0,002 $.

**Neden B elendi.** Her sayfayı VLM okuyunca metinli sayfalarda tabanda doğru 24 değer bozuldu (ölçüt 2 kaldı); 24 sayfanın 4'ünde çıktı döngüye girip token sınırına takıldı, 1'inde JSON bozuk; konum kutusu yok; tam sayfa buluta gidiyor.

**Neden C elendi.** Metin katmanı olan sayfayı da okuyucudan geçirmek: Windows'ta QM s.7 (düz metin) iki denemede de 5 dakikayı aştı, ölçülemedi. Ayrıca metin katmanının birebir doğru olduğu sayfalara OCR hatası sokma riski taşıyor; karışık sayfalardaki kazancını A zaten şekil okumasıyla sağlıyor.

**Bilinen sınırlar.** Paddle ve Qwen ikisi de görüntü-dil modeli: aynı hatayı birlikte yaparlarsa yakalanmaz (150 değerde görülmedi, örneklem küçük). Qwen şu an yalnız tek ZDR sağlayıcıda (DeepInfra). Puanlamanın ~60 değeri elle. Kontrol birimi bugünkü blok; föy tablosunda bütün tablo tek bölge.

**Yeniden düşünülür.** İkinci ölçüm setinde (ilk turda kullanılmayan sayfalar) ölçüt tutmazsa; Qwen ZDR erişimi kalkarsa; iki VLM'in birlikte yanlış okuduğu değer görülürse.

<a id="karar-0035"></a>

### 0035: A-q1 uygulandı: ikinci okuma Qwen3-VL (Tesseract yedek), şekil blokları Qwen3-VL + Gemma
Tarih: 2026-11-27. Dal: `okuma-a-q1`. Kararı uygular: 0034 (ürün sahibi, ölçüm `docs/okuma-planlari.md`).

**Ne değişti (`ingest/page_reader.py`, okuyucu yolu genişletildi; yeni yol ya da modül yok).**
- İkinci okuma: OpenRouter anahtarı varsa her blok kırpıntısını `VA_READER_MODEL` (varsayılan `qwen/qwen3-vl-30b-a3b-instruct`) okur; sayarak karşılaştırma kuralı (`count_mismatches`) aynı. Taranmış sayfa ve metinli sayfadaki gömülü görsel ikisi de. Qwen'den okuma alınamazsa (ağ, HTTP hatası, süre, ZDR sağlayıcısı yok) o blok bugünkü gibi Tesseract'la denetlenir, okuma durmaz (`CloudReaders`, `_cloud_marks`).
- Devre kesici (belge başına): bir modelin ilk hatasından (zaman aşımı, bağlantı, 5xx, kimlik/yetki hatası, denemeleri tükenmiş 429, ZDR dizini alınamadı) sonra belgenin kalanında o modele istek gitmez; denetim Tesseract'la sürer, şekil blokları atlanır. Bloğa özgü 4xx (400, 413, 415, 422) devreyi açmaz; yalnız o blok yedeğe düşer ve raporda ayrı satırda sayılır ("2 blok bulutça reddedildi (HTTP 413); …"); bu satır "bulut alınamadı" içermez, devre sorgusuna düşmez (yeniden işleme bu blokları düzeltmez). Bilinen sınır: belgede hem red hem devre kesintisi varsa, reddedilip Tesseract'a düşen blok iki satırda da sayılabilir. Belge raporuna tek satır uyarı yazılır; yalnız etkilenen blok türleri sayılır ("4 blok Tesseract'la denetlendi, 1 şekil bloğu atlandı; bulut alınamadı (…)", yalnız Gemma kesilirse "2 şekil bloğunun değerleri gizlendi; bulut alınamadı (…)"), günlüğe belge kimliğiyle.
- Tam sayfa: şirket onayı (2026-11-27) ile taranmış belgelerde yazı bölgesi kırpıntıları ve gerektiğinde tam sayfa görüntüsü ZDR'li buluta gidebilir. Bu dalda bir ara eklenen %90 alan eşiği (`VA_READER_CLOUD_MAX_PAGE_SHARE`) bu onayla kaldırıldı: sayfayı kaplayan blok da öteki bloklar gibi okunur (metin bloğunu Qwen denetler, şekil bloğunu Qwen okur, Gemma denetler). Alan ölçümü (yeni çağrı yok, işlenmiş parçaların Paddle kutularından; 17 taranmış föy, 248 sayfa): belge başına ortalama sayfa alanının %45'i buluta gidiyor (belge başına en düşük %34, en yüksek %52); sayfa başına en yüksek %89. Paddle'ın boş bıraktığı görsel blokları kutu taşımadığı için hesapta yok; gerçek oran biraz daha yüksek olabilir.
- Düzen modeli okuyucudan geçen bir sayfada hiç blok bulamazsa sayfa tek şekil bloğu sayılır, aynı yoldan okunur (Qwen okur, Gemma denetler; ör. Bold s.14). Kapsam: okuyucudan geçen bütün sayfalar, yani metin katmanı olmayan sayfalar, zayıf ya da taranmış metin katmanlı sayfalar ve görsel belgeler. Metinli sayfadaki gömülü görselde ve anahtar yokken tetiklenmez.
- İkinci ölçüm setinde F2-1-4 gerilemesi (taban doğru gösterilen → A-q1 gizlenen doğru) bilinen ve kabul edilmiş bir sonuçtur (güvenli yönde; yanlış gösterilen değer yok).
- 429 (istek sınırı): bulut çağrısı Retry-After'a uyarak (başlık yoksa 2, 4, 8 sn; en çok 60 sn) en çok 3 kez yeniden denenir (okuma ve ZDR dizini aynı yoldan; sonlu olmayan Retry-After yok sayılır); devre ancak bunlar da tükenince açılır. Yardımcı istekte ZDR kısıtı (`provider`) çağıranın ek alanlarıyla ezilemez.
- Devresi açılan belgeler rapor uyarısından bulunur (sabit metin `CLOUD_OUTAGE_MARK`): `sqlite3 data/visual_agent.db "SELECT d.doc_id, d.filename, w.value FROM documents d, json_each(d.report, '\$.warnings') w WHERE w.value LIKE '%bulut alınamadı%'"`.
- Şekil okumasının JSON'u bozuk ya da yarımsa (token sınırı) önbelleğe yazılmaz, bir kez yeniden istenir; yine bozuksa blok atlanır. Boş cevap önbelleğe yazılmaz; bozuk önbellek dosyası yok sayılıp yeniden istenir.
- `VA_READER_FIGURE_CHECK_MODEL` `VA_READER_MODEL` ile aynıysa uygulama açılmaz. Yalnız boşluk bırakılmış anahtar yok sayılır.
- Şekil blokları: okuyucunun içeriğini boş bıraktığı `image`, `chart`, `figure`, `seal`, `header_image`, `footer_image` blokları bugünkü blok kırpıntısıyla (okuyucuya verilen görüntü, 4 piksel kenar) Qwen'e gider (ölçülen JSON istemi). Değer taşıyorsa aynı kırpıntıyı `VA_READER_FIGURE_CHECK_MODEL` (varsayılan `google/gemma-4-26b-a4b-it`) okur; değer sayısı tutmayan parça belirsizdir (gizlenir). Gemma okuması alınamazsa bloğun bütün değerleri belirsiz; Qwen okuması alınamazsa blok bugünkü gibi atlanır. Satırlar metin, tablolar okuyucunun tablo biçiminde (HTML) aynı öğe kuralından geçer; kutu sayfadaki blok kutusu, `from_ocr`.
- İstemler ölçülen istemlerin aynısı (`CHECK_PROMPT`, `FIGURE_PROMPT`). İstek `JsonModel.read_image` ile (çok kipli mesaj; ZDR kısıtı ve sağlayıcı seçimi `JsonModel`/`select_providers`'tan).
- Önbellek: bulut cevabı `VA_READER_CACHE_DIRECTORY` (varsayılan `data/okuma-onbellegi`) altında `sha256(model + istem + PNG)` adıyla; yeniden işleme aynı kırpıntı için ikinci kez ödemez.
- Anahtar yoksa okuma 26. kuralla aynıdır: ikinci okuma Tesseract, şekil blokları atlanır.
- Kural sürümü: PDF ve Office 26 → 27, görsel 17 → 18. Okuyucudan geçen sayfası olan (metin katmanı olmayan, zayıf, taranmış ya da metinli; metinli sayfa gömülü görsel yüzünden) bütün PDF ve Office belgeleri ile bütün görsel belgeler "Eski kural" görünür. Yeniden işleme yapılmadı. Sonradan eklenen tam sayfa okuması, eşiğin kaldırılması ve blok bulunamayan sayfa kuralı da yalnız okuyucu yolunu değiştirir; 27/18 içinde kalır, ikinci artış yok (dal `main`'e birleşmeden tek sürüm).

**Parçalama (aynı dal, aynı kural sürümü 27).** Bu iki değişiklik okuyucudan geçmeyen metinli PDF ve Office belgelerinin parçalarını da değiştirir (bölüm adı); sürüm 27 bunları da kapsar ("text" sayfa türü 26→27 adımında zaten var), ek artış yapılmadı. Kardeş kuralı SQL'i de değiştirir (yorum başlıkları düzeysiz: "-- Rapor A" / "-- Rapor B" girdisinde ikinci bölüm "Rapor A · Rapor B" yerine "Rapor B"): SQL 3 → 4. Markdown ve Excel düzeyli başlık kullandığı için değişmez.
- **Tablo satırının bölümü konumdan (QM s.16).** Satırın bölümü, aynı sayfada satırın üstünde başlayan ve yatayda satırla örtüşen en yakın başlığın yoludur; örtüşen başlık yoksa sayfanın başlıkları devralınmaz, yol sayfadaki ilk başlıktan öncekidir. Kutusuz öğeler (Markdown, Excel) okuma sırasındaki son başlığı alır. Docling'in düşürdüğü başlıklar (PTH, Customer Complaint) için metin katmanı adaylığı yapılmadı (açık notlar). Etki (6 metinli belgede docling yeniden çalıştırıldı, uygulama verisine yazılmadı; kayıtlı parçalarda başlık kutusu yok): yalnız QM s.16'da 13 satır; PTH satırları "OQL/SQL" → "4.3.2 QA Scorecard" (ör. "%: 90-94.99 | Score: 4"), Customer Complaint satırları "OQL/SQL" → "QUALITY MANUAL" (ör. "# of complaint: 0-2 | Score: 5"); OQL/SQL, Customer Satisfaction ve Lab Accreditation satırları kendi başlıklarında kaldı. Öteki 5 belgede (dikim-pdf, dikim-rev-a, ik-izin, dikim-word, sql-ekran) değişen satır 0.
- **Düzeyi bilinmeyen başlıklar kardeştir.** Docling ve sayfa okuyucusunun başlıkları birbirinin altına girmez; alt bölüm yalnız düzey kanıtıyla (Markdown, Excel). Kod taşıyan ilk başlık (0025) kök kalır ("SS28-6026412-US-… · BOM" aynen). Etki (kayıtlı parçalardan, yeniden işlemesiz): 7 belgede 374 parça; 6013448 föyü 318/319 ("FW · POMs" → "POMs", "FW · BOM" → "BOM"), Bold 3 Stripes 44/46 ("BOLD 3 STRIPES GLOBAL QUALITY STANDARD · Notes" → "Notes"), sql-ekran 3, ik-izin 3, sql-kilavuz 3, sql-notlar 2, ik-ihbar 1 (kök belge başlığı düşer: "Yıllık İzin Politikası · …" → "…"). Belge başlığının bölüm yolundan düşmesi aramada kayıp değildir: `Chunk.embed_text` (`domain/document.py`) belge başlığını her parçanın metnine zaten ekler. Docling'le yeniden çalıştırılan QM'de (kayıtlıda zaten kardeş) 152 parça "QUALITY MANUAL · X" → "X".
- **Devam eden tablo satırları (6029322 s.9; bilgi).** Karar 0025'ten beri sütun başlıkları satırda; kanıt parça #77: "BG-CV0007/Poly Bag … | 100: White / / Venom Red: Clear 960 | 001: Black / / Blue Haze: Clear 960". Canlı tek soru (2026-11-27, günlük #2283, `main` kodu, 0,0007 $) "Poly bag'in (BG-CV0007) rengi ne?" → netleştirme (6029278 / 6029322; ikisinde de bütün renklerde Clear 960). Bilinen küçük kusur: adaylar aynı değeri verdiği hâlde netleştirme soruldu; muhtemel neden iki parçada da belirsiz işaretli "Inc./TR0001/Approved/ea" (aynı cevap denetimi belirsiz kaynağa güvenmiyor); güvenli yönde. Ayrıca s.8 "White // Venom Red", s.9 "White / / Venom Red" yazım farkı.

**Bilinen sınırlar.**
- İki kez kesilen ya da JSON olmayan şekil okuması bloğu atlatır (ölçüm betiğindeki yarım JSON kurtarması alınmadı). Gemma'nın JSON'u okunamazsa ham metni karşılaştırılır.
- Devre kesici açılana kadar ilk istek süre sınırını (120 sn) bekleyebilir; sonraki bloklar beklemez.
- Sağlayıcı seçimi: bulut okuması modelin bütün ZDR sağlayıcılarını kullanır (`select_providers(model, ())`); `VA_HELPER_PROVIDERS` gibi bir sağlayıcı listesi ayarı yok.
- Anahtar varken işleme ağa bağlıdır: aynı belge Qwen'e ulaşılıp ulaşılamamasına göre farklı işaretlerle indekslenir (devre kesici açılırsa Tesseract). Değerlendirme indeksi (`evals/index_cache.py`) de bu yüzden anahtar varken ağa göre belirlenimci değildir; önbellekteki kırpıntılar aynı kalır.
- **Ölçüm aracı hatası (bulundu ve düzeltildi 2026-11-27, `1e8e30a`).** `evals.run_documents` ve `evals.run_questions` belgeyi olay döngüsünün içinden işliyordu; bulut okuması kendi döngüsünü açtığı için (`asyncio.run`) ilk blokta devre kesici açılıyor, istek hiç gitmiyor, denetim Tesseract'a düşüyor, şekil blokları atlanıyordu (rapora "bulut alınamadı" uyarısı yazılır). Uygulamanın işçisi (`asyncio.to_thread`) etkilenmedi. Hata `3ea7302`'den (bulut okumasının geldiği commit) `1e8e30a`'ya kadar vardı. **A-q1 kararının dayanağı olan sonuçların hiçbiri etkilenmedi:** set 1 A-q sonucu (115; `20a4106`, 16:08) bulut kodundan (`3ea7302`, 16:23) önce, scratchpad prototip betikleriyle alındı; set 2 (119) de prototipte alındı (429 beklemeleri 15/30/60 sn, uygulamanınki 2/4/8 sn; Bold s.14 blok bulunamadı, uygulama kuralı sonra geldi); Windows duman testinde 7 bulut çağrısı 200 döndü, uyarı yok (hata olsaydı istek gitmez, uyarı çıkardı). Bu dalda `evals.run_*` ile anahtar varken alınmış, repoya yazılmış başka sonuç yok; Windows'taki yerel `evals/output` klasörleri Mac'ten görülemiyor.
- Sayarak karşılaştırma (şekil ve okuyucu tablolarında) değerin hangi sütun başlığına bağlandığını denetlemez: iki okuma aynı sayıları okuyup değeri başka sütun başlığına bağlarsa değer yanlış başlıkla doğrulanmış görünebilir. Satır bağı ise denetlenir (aşağıda).
- **Satır düzeyinde uyuşma (2026-11-27, Bold s.21 duman testinden sonra).** Bulutla denetlenen tablolarda (Paddle tablosu × Qwen, şekil tablosu Qwen × Gemma) blok sayımına ek olarak satırlar eşlenir: satırın etiketi ilk dolu hücresi ve rakamsız öbür hücreleridir (harf ve rakam dışı atılır, küçük harf); öbür okumanın satırları "|" ile ayrılmış ya da ayraçsız satırlardır. Etiket önce birebir, yoksa ön ek olarak (en az 4 karakter) eşleşir; aynı etiket sırayla, her satır bir kez kullanılır. **Etiket dışı hücreler de (ürün sahibi kararı, 2026-11-27):** satırın sonraki her hücresi eşlenen satırda geçmelidir (harf büyüklüğü, noktalama ve boşluk yok sayılır); geçmeyen rakamsız hücre yeni bir "etiket | değer" çiftinin etiketi olarak aranır (form satırı çift çift ayrı yazılabilir); aynı etiketli adaylardan hücreleri tutan seçilir; bir hücre tutmazsa satırın eşi yoktur. Hem Paddle × Qwen hem Qwen × Gemma yolunda. **Sayısal hücreler hücre karşılaştırmasına girmez (E; ürün sahibi kararı 2026-11-29, `9a78019`):** rakam içeren ve ağırlıklı olarak sayı ya da sayı + birim olan hücre (rakamlı parçaları en az üç harfli sözcükleri kadar: "-3 1/8", "1.5454", "KNIT 2 (K2)") eşlenen satırda aranmaz, değerleri sayımla denetlenir; rakamsız büyük harfli sözcükler ("RISK", "COLOR BLOCK") metin hücresi olarak karşılaştırılır. Nedeni: tek bir yanlış okunan Tol(-) satırın öbür doğru ölçülerini de gizliyordu. Satırın sayı ve kodları yalnız eşlendiği satırlarla sayılır; eşi olmayan satırın bütün hücreleri, sayı içermeyen sözcükleri de, mevcut belirsiz işaretini alır (satır indekste kalır; ondan alıntı yapan cümle doğrulayıcının bugünkü "OCR değeri belirsiz" yolundan gizlenir; doğrulayıcı değişmedi). Değer taşıyan satırlar önce eşlenir. Başlık, etiket ve not satırının sayı ve kod işareti tablonun bütün satırlarına girer; eşi olmayan böyle satırın sözcükleri yayılmaz (sütun adı her satırda geçer). Belgenin "değer net okunamadı" sayısı sözcükleri saymaz. Tesseract yedeği satır vermediği için blok düzeyinde kalır (kayma bu yolda yakalanmaz); bu bilinen sınır kabul edildi (ürün sahibi, 2026-11-27): Mac kontrol listesindeki "devresi açılan belge 0" şartı yeniden işlenen belgelerde bu yolu kapsar (bloğa özgü redle Tesseract'a düşen bloklar ayrı sorguyla sayılır, anahtarsız işleme ön kontrolle önlenir). Etkisi: değeri tutmayan satır artık yalnız o değerle değil, etiketi dahil bütün sözcükleriyle gizlenir (kayıp Mac puanlamasında iki yol için ayrı raporlanır). Mac denemesi (2026-11-27, tek sayfalık s.21, indeks dışında, okumalar önbellekten): gerçek okumada Qwen sayfayı satır listesi okudu, tablo yok, iki soru doğru, kurallar etkilemedi; Windows tarifiyle kurulan kayık tabloda yalnız etiketle eşleşmede eşsiz satır 0 idi, hücre eşleşmesiyle 10 satırın 8'i (kayan "Color Block" satırı dahil) bütün sözcükleriyle işaretli. **Sınırlar:** (1) Denetim okuması hücreleri ayrı satırlar olarak yazarsa (ayraçsız satır listesi; Mac'te Gemma s.21'i böyle okudu) rakamsız hücre çift etiketi gibi her yerde bulunur, rakamsız hücrenin kayması yakalanmaz (benzetimde 2 satır). (2) Değeri hiç taşımayan şekil bloğu denetime gönderilmez (çağrı yok); orada satır eşlemesi de çalışmaz; bilinen sınır (ürün sahibi, 2026-11-27). (3) Büyük harfli sözcükler ("RISK", "IDENTIFICATION") rakamsız kod sayılır: iki okuma onları farklı sayıda ya da farklı harf büyüklüğüyle yazarsa blok sayımı bütün bloğu işaretler (s.21 benzetiminde Gemma başlığı iki kez okudu); değişiklik yok (ürün sahibi, 2026-11-27), fazla gizleme etkisi Mac puanlamasında raporlanır. **A ile E karşılaştırması (2026-11-29, Mac; önbellekteki okumalar, bulut çağrısı yok; Paddle tablosu parçalardan kuruldu, satırın tamamen gizlenip gizlenmediğinde kayıtlı işaretlerle uyum %88).** A = etiket + bütün hücreler, B = yalnız etiket (önceki kural), E = sayısal hücre muafiyeti. s.21 kayma benzetimi (Qwen'in Mac'teki doğru bağlı tablosunda azaltma sütunu bir satır kaydırıldı; 8 kayık satır): A 7/8 (Gemma'nın gerçek okumasıyla) ve 8/8 (doğru iki sütunlu denetimle), B 1/8 ve 0/8, E 7/8 ve 8/8. 22 taranmış belgede tamamen gizlenen tablo satırı: A 484, B 60, E 132 (kurulumu uyuşan 1.875 satırda). Puanlanan değerlerde E'nin A'ya göre geri getirdiği 4 doğru değer (F-24-6, F-24-8, F2-13-9, F2-13-10); B 6 (ek olarak F2-1-2, F2-1-4: uzun malzeme açıklaması hücresi iki okumada farklı). Bilinen 12 yanlış okumadan gösterilen: üçünde de 0. Ara seçenekler (rakam içeren her hücre muaf; %90 benzerlik) kaymayı yakalamadı (1/8; s.21 hücrelerinin çoğu "3S" taşıyor) ya da fark yaratmadı. E uygulandıktan sonra 22 belge önbellekten yeniden işlendi (2026-11-29, 46 dk, 0,0185 $): 355 parçanın işareti azaldı, hiçbir parçaya işaret eklenmedi, hiçbir parçanın metni değişmedi; puanlanan değerlerden değişen yalnız yukarıdaki 4 değer (gizlenen doğru → doğru gösterilen). Qwen × Gemma tablolarında E ile A aynı (12 satırın 5'i tamamen gizli; Bold s.21'in kaymasız gerçek okumasında 9 satırın 4'ü, metin hücreleri iki okumada farklı). Prototip etkisi (çağrısız): set 1'de 1 doğru değer gizlenir (F-20-2; Paddle etiket hücresini "\times 0.87''", Qwen "x 0.871"" okudu; kayıp kabul edildi, ürün sahibi 2026-11-27: etiket okuma farkı, 150 değerde 1, güvenli yön), set 2'de otomatik yargıda 0; elle kararlı 4 değer (F-28-1, F2-1-6, F2-13-1, F2-13-2) değerlendirilemedi, F2-13-2'nin satırı (KNIT 2, K2) yeni işaret aldı.
- Kaldırılan %90 eşiğinin (yukarıda) ölçülen etkisi, kayıt için: İlk ölçüm setinde (prototip çıktılarından, çağrısız): 44 Paddle bölgesinden 1'i (B3S s.6, %93) ve 38 şekil kırpıntısından 1'i (B3S s.21 bütün sayfa, %93,5) eşiği aşıyor. A-q1'e göre değişen değer 5: B-6-5 doğru gösterilen → gizlenen doğru (Tesseract denetimi); B-21-1…4 (A-q1'de 1 doğru gösterilen, 3 gizlenen) → okunamayan. A-q1 özeti 115/3/17/7 → 113/3/15/11 (doğru gösterilen / yanlış gösterilen / gizlenen doğru / okunamayan); yanlış gösterilen değişmez.
- Kural sürümü (27/18) belgenin gerçekten bulutla okunup okunmadığından bağımsız damgalanır: anahtarsız ya da devre kesici açıkken işlenen belge de 27 kaydedilir ve "Eski kural" görünmez; bulutla okunması için elle yeniden işlenmesi gerekir.

<a id="karar-0047"></a>

### 0047: Taranmış sayfanın çizim çözünürlüğü 72–600 dpi (2026-12-05, Mac, `dpi-alt-sinir`)

- **Sorun:** metin katmanı olmayan ya da taranmış sayfa, sayfadaki en büyük görüntünün çözünürlüğüyle çizilir (`page_reader._native_scale`); alt ve üst sınırı yoktu (gömülü görsel yolundaki `_image_scale` 72–600 dpi ile sınırlı). Paket 20261204b verisinde okuyucuya giden 353 sayfanın 27'si 72 dpi'ın altında çizilmiş: Lacoste'un 24 sayfası 0,3–55,8 dpi (en büyük "görüntü" sayfaya gerilmiş 2x2 piksellik dolgu; içerik çizim ve küçük görseller), Bold s.14 ve s.16 25 dpi (56x67 piksellik simge; sayfadaki fotoğraflar 100–215 dpi), Bold s.28 1 dpi. Bu 27 sayfanın 24'ü **hiç parça üretmemiş** (0 karakter; Lacoste'un 23 sayfası, ölçü tabloları dahil, ve Bold s.28); Bold s.14 150, s.16 410, Lacoste s.39 2.233 karakter.
- **Değişiklik:** en büyük görüntü 70 dpi'dan düşükse sayfa görüntüsüz sayfa gibi 300 dpi'da çizilir; üstte 600 dpi sınırı. 72 dpi ve üstündeki taramalar değişmez (Tesseract'ın ikinci okuması büyütülmüş taramada bozuluyor; kendi çözünürlüğü kuralı korunur).
  - *Sınırın değeri:* gerçek taramaların en düşüğü 72 dpi (dikim-tarama; RL 84–96, Apparel 96); sorunlu sayfaların en yükseği 55,8 dpi. Eşik 70: 595 piksellik 72 dpi tarama A4'e (595,28 pt) konunca 71,96 dpi görünür; tam 72'de böyle bir tarama 4 kat büyütülürdü (incelemede bulundu; test 71,9 dpi).
  - *Neden 72'ye sıkıştırma değil 300:* Lacoste s.22'nin ölçü tablosu yerel Tesseract'la 72 dpi'da okunamadı ("ISO 12945-1" → "129451", "10 000 cycles" bozuk), 300 dpi'da temiz. Bu sayfalar tarama değil; görüntüsüz sayfa kuralı (300 dpi) onlara uyar.
  - *Üst sınır:* bugün en yükseği 347 dpi (RL s.150); 600 sınırı hiçbir sayfayı değiştirmez, hiç görülmemiş çok yüksek çözünürlüklü taramada belleği korur.
- **Kural sürümü:** PDF ve Office 33 → 34; `_CHANGED_PAGE_KINDS[33] = none, weak, scanned`. Görsel dosyası (jpg, png) kendi pikselleriyle okunur, sürümü değişmedi.
- **Yeniden işleme kapsamı (yapılmadı; ana planın 3. adımı):** sayfa türü süzgeci 22 PDF seçer (taranmış ya da metinsiz sayfası olan her PDF: 17 föy, dikim-tarama, Bold, Apparel, RL, Lacoste); çizimi değişen 2 belge, 27 sayfa: Bold s.14, 16, 28; Lacoste s.2, 5, 8, 9, 15, 16, 19, 20, 21, 22, 23, 24, 25, 27, 32, 34, 35, 36, 37, 38, 39, 40, 41, 62 (s.5, 9, 20, 24 zayıf metin katmanlı). Öbür 20 belgenin sayfaları aynı çizilir, okuyucu ve bulut önbelleğinden gelir. Süzgeç sayfa türünden daha dar seçemez; daraltmak yeni bir kayıt ister, yapılmadı.
  - *Tahmin (ölçülmedi):* ≈25–35 dk, ≈150–280 bulut isteği (ZDR'li VLM: ikinci okuma ve şekil blokları). Dayanak: 2026-12-02'de Lacoste'un bütünü 22 dk ve 367 çağrıyla işlendi; o gün de bu 24 sayfa boş çıkmıştı, çağrılar ≈36 dolu sayfadan (sayfa başı ≈10). Yeni 27 sayfa ≈270'e kadar; s.39 ve Bold s.14/16 zaten okunuyordu. Öbür 20 belge önbellekten (2026-12-04'te 33 belge ≈13 dk). Bold'un önbelleğe yazılmamış şekil okuması ("1 şekil bloğu atlandı") bulut açıkken 1–4 istek ekler.
- **Ölçüm:** okuma seti dal koduyla paket verisinde aynı (313 değer `--taban ~/va-olcum/okuma-taban-20261204.json`: değişen 0; B2 hedef doğru 54, gösterilen yanlış 2, gerileme 0). Beklenen: veritabanı yeniden işlenmeden değişmez. Etki yeniden işlemeden sonra ölçülür.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.

<a id="karar-0049"></a>

### 0049: Form XObject içindeki görselin kutusu sayfa koordinatına taşınır (2026-12-05, Mac, `xobject-kutu`)

- **Sorun:** `tools._image_boxes` pdfium'un `get_bounds()` sınırını sayfa koordinatı sayıyordu; görsel bir Form XObject içindeyse sınır formun koordinatındadır. QM s.27'de 8D görselinin kutusu sayfanın sol alt köşesine (40–56 × 748–769 pt) düşüyor, okuyucu oradaki altbilgiyi okuyordu: parçaya " Ver Jun" eklenmiş, görselin kendi yazısı yok (görselli sayfa dökümü, H grubu).
- **Değişiklik:** sınır, görseli taşıyan her formun matrisiyle (`container.get_matrix().on_rect`) sayfaya taşınır; fonksiyonun içinde kalır.
- **Kapsam (paket 20261204b, 33 PDF, sayıldı):** Form XObject içinde görsel olan 11 sayfa, 324 görsel: QM s.27 ve Lacoste s.6, 7, 8, 10, 12, 18, 28, 34, 39, 53. Okunan gömülü görsel yalnız QM s.27'de; Lacoste'un sayfalarında kutu yalnız görsel kaplama oranına girer, tür değişmedi.
- **Bilinen sınır:** aynı ham sınır `page_reader._image_scale`, `_native_scale` ve `is_ocr_layer`'da da kullanılıyor. `_native_scale`'i düzeltmek Lacoste'un 9 sayfasının çizimini değiştirir (yeniden okuma); bu dalda yapılmadı (açık notlar).
- **Kural sürümü:** PDF ve Office 34 → 35; `_CHANGED_PAGE_KINDS[34] = none, weak, scanned, text` (metin katmanı sayımı kutunun içini dışlar; zayıf sayfanın türü de değişebilir; incelemede bulundu).
- **Ölçüm (ölçüm kopyasında önbellekten yeniden işleyerek, bulut kapalı):** B2 ve 313 değer tabanla aynı (hedef doğru 54, gösterilen yanlış 2, koruma 0, gerileme 0; 313 değişen 0). Değişen parça 1 (QM s.27: " Ver Jun" düştü); doğru kutunun kırpıntısı önbellekte yok, atlandı (okuyucu atlanan 27 → 28).
- **Yeniden işlemede:** QM s.27 kırpıntısı için 1 yeniden okuma (okuyucu ve gerekirse ikinci okuma; ekip onayı). Bulut kapalıyken kırpıntı atlanır, parça görselin yazısı olmadan kalır. Sürüm süzgeci her türden sayfası olan PDF'leri seçer: ≈33 belge, çoğu önbellekten.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.

<a id="karar-0067"></a>

### 0067: V3 okuma: veri satırında üçüncü okuma (Opus 5.5); başlık işareti ve şekilde varlık düştü (2026-12-10, Windows, `v3-okuma`; ürün sahibi kararı)

- **Sorun (2026-12-10 teşhisi):** gizlenen cevapların çoğunda cevap hücresi doğru okunmuş; satırı gizleyen işaret aynı satırın başka hücresinden geliyor (çoğunlukla Paddle "-¼" yerine "-1 1/4" okuyor). Kesirde üçüncü okuma (Gemma, 2026-12-03; [süreç ve turlar](surec-ve-turlar.md), "Kesirde üçüncü okuma") bu hücrelerin bir kısmını açamıyor: eksi işaretini düşürüyor ya da satırı kaydırıyor (6026411 s.16, 6013448 s.24).
- **Değişiklik (`page_reader._third_reading`):** Gemma'nın tam tablo okuması olduğu gibi kalır. Ondan sonra hâlâ anlaşmazlıkta olan hücreler tablo başına tek istekte satır kodu ve sütun adıyla sorulur. Üç okumanın (Paddle, Qwen, üçüncü) ikisi aynıysa hücre çoğunluğun değerini taşır ve işaret konmaz: üçüncü Qwen'le aynıysa hücre Qwen'in yazımını alır; Paddle'la aynıysa hücre kalır. Çoğunluk yoksa, hücre boş dönerse ya da cevap alınamazsa hücre bugünkü gibi işaretli kalır. Karşılaştırma kesirdekiyle aynı (`canonical`; rakamlar ve eksi birebir, "1 1/2" ≠ "11/2"). Kesir şartı yok.
- **Sorulmayanlar (soru hücreyi tek anlamlı tarif edemiyorsa sorulmaz, `_asked_cells`):** başlık satırları (veri satırı: ilk sütunu dışında sayısal hücresi olan satır); ilk satırı yapıdan başlık olmayan, birleşik hücre taşıyan (çok katlı başlık) ya da ikinci okumadaki eşiyle hücre hücre aynı olmayan tablolar (işaret dahil, `_header_name`); adı boş ya da ilk satırda tekrar eden sütun; satır kodu boş olan ya da kod hücresi iki okumada uyuşmayan satır; etiketi tabloda tekrar eden satırlar; hizası doğrulanmayan satırlar; ikinci okumanın boş gördüğü hücre.
- **Model:** `anthropic/claude-opus-5.5`, yalnız `amazon-bedrock` ve `google-vertex` sağlayıcılarının ZDR uçları (`VA_READER_THIRD_MODEL`, `VA_READER_THIRD_PROVIDERS`; model boşsa okuma yapılmaz). İstem önbelleği (`cache_control`) yok. Cevap öbür bulut okumaları gibi diskte saklanır (anahtar: model + istem + hücre listesi + kırpıntı). Ölçüm (ürün sahibi, 2026-12-10): veri satırı hücrelerinde 18/18 doğru, yanlış çoğunluk 0, tablo başına ≈0,02 $; başlık hücresinde çoğunluk oluşmadı. O 19 hücre sahte cevaplarla testte (`tests/test_page_reader.py` sonu).
- **Gemma neden yanında kaldı:** önbellekte 1.074 anlaşmazlık hücresinin 738'ini açıyor ve cevapları önbellekte; kaldırılsa bu hücreler Opus cevabına bağlanır ve altı üçüncü okuma testi yeniden yazılırdı ([02](../02_calisma_kurallari.md), "Birleştirme ve kaldırma"). Bedeli: iki üçüncü okuyucu; Qwen ile Gemma'nın aynı satırı birlikte kaydırması sınırı yerinde. "Bir giren bir çıkar" ([02](../02_calisma_kurallari.md)) bu turda uygulanmadı: yeni yol eski bir yolun yerine girmedi (ürün sahibi kararı, 2026-12-10). Çıkarılacak kural adayı: Gemma'nın tam tablo okuması, Opus'un aynı hücrelerdeki cevapları ölçüldükten sonra.
- **Önbellek ölçümü (Windows, bulut yok, yeniden işleme yok; PDF belgeler, 547 görüntü, önbellek eksiği 0):** üçüncü okuma cevapsızken öğeleri değişen görüntü 0 (gerileme yok). Sorulacak: 29 tablo, 309 hücre, 17 belge (15 föy, Bold, RL); hedef sayfalarda 6026417 s.11 21, 6013448 s.24 9, 6026411 s.16 34 hücre. Kesirsiz hücre de var (ör. "1,1000" / "1.1000", "PD25050514" / "PO25050514"). Hangi işaretlerin kalktığı ölçülmedi: cevaplar önbellekte yok. Testler 2508 geçti, 17 xfail; mevcut testlerde silinen satır 0.
- **İnceleme (code-reviewer, tek düzeltme turu):** beş kural 1 açığı bulundu, hepsi sahte cevapla çalıştırılarak doğrulandı ve düzeltildi: soru satır kodunun kendisini sorabiliyordu (cevap okuyucunun kodunu yankılar); tekrar eden ya da çok katlı sütun adı komşu sütunu gösterebiliyordu; satır kodu boş satır soruluyordu; sayısal alt başlık veri satırı sayılıyordu; işareti çelişen başlık onaylı sayılıyordu. Dokuz girdi koruma testi (`test_a_cell_the_question_cannot_single_out_keeps_its_mark`). Düzeltmeyle 4 tablo ve 6 hücre sorulmaz oldu (33 → 29, 315 → 309). İkinci incelemede yeni açık çıkarsa değişiklik geri alınır ([02](../02_calisma_kurallari.md), "Tek düzeltme turu"). Doğrulanmayan: gerçek modelin belirsiz soruya ne cevap verdiği; Mac'te 2. adımda ayrıca bakılır.
- **Adım 2 (başlık işaretinin veri satırlarına taşınması): denendi, düştü.** [0040](surec-ve-turlar.md#karar-0040)'taki K3 ile aynı kural ve aynı etki (önbellekte yalnız RL s.76, 14 satır); K3 kapalı ([0042](surec-ve-turlar.md#karar-0042)), yeni kanıt yok. Kod yok.
- **Adım 3 (şekil bloğunda sayım yerine varlık): denendi, düştü.** Bold s.6'daki "BOLD ESSENTIAL / 14 / 7 / 56mm" bloğunun işaretini kaldırıyor; B2 sorusunun bilinen yanlışını ("14 ve 7") bugün yalnız bu işaret gizliyor ([00](../00_durum.md), "Açık kural 1 riskleri"). Önbellekte 32 öğe, 93 işaret kalkardı. Kod yok.
- **Kural sürümü:** PDF ve Office 35 → 36, görsel 24 → 25; `_CHANGED_PAGE_KINDS[35] = none, weak, scanned, text` (okuyucudan geçen bütün sayfalar).
- **Hedef:** F3, F4, F5, F6, F7, F18 (F17 hedef dışı; açılırsa ayrıca yazılır). R1, R2 ve B2–B6 bu turda açılmaz.
- **Mac adımları (yapılmadı; ürün sahibi "başla" diyene kadar başlanmaz):**
  1. `data/` yedeği. Tahmini maliyet: 29 üçüncü okuma isteği ≈0,6 $, sorularla 1 $'ın altında; 5 $'ı aşacaksa durulur.
  2. Yeniden işlemeden önce 29 isteğin cevabı alınır (önbelleğe yazılır; yeniden işleme tekrar ödemez) ve kalkan her işaret görüntüden denetlenir: hücrenin sayfadaki değeri gösterilenle aynı mı. Tek yanlışta durulur.
  3. Tek yeniden işleme (sürümü eski PDF/Office belgeler ve görseller). B2 ve 313 değer tabanla karşılaştırılır: gösterilen yanlış artmaz, değişen her değer listelenir (taban: B2 hedef doğru 54, gösterilen yanlış 2; 313'te gösterilen 273).
  4. 33 V2 sorusu birer kez ve 13 arayüz sorusu. Kabul: gösterilen yanlış 0, F7'de "¾", 11 doğrudan geriye düşüş yok.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.

