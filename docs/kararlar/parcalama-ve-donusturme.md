# Kararlar: Parçalama ve dönüştürme

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Parçalama ve dönüştürme

### Parça en fazla 900 karakter; başlık sınırı, tablo satırı ayrı parça
- **Ne zaman:** Eski pilotta `d36b304`'ten beri hiç değişmedi. Bu repoda `#1475acb`
  (`ingest/chunking.py`).
- **Neden:**
  - Eski pilotta 1.500 karakterden uzun paragraflarda değer kayboluyordu. Bu yüzden
    paragraflar cümle sınırından bölünüyor (`PILOT-RAPORU` §6.2).
  - 900 değerinin kendisinin nedeni bilinmiyor; hiç ölçülmedi.
- **Yeniden düşünülür:** Gerçek belgelerde değer parçalar arasında bölünüyorsa.
- **Onay:** Ekip onayı ve yeniden indeksleme gerekir.

### Vektörlenen metin: "belge başlığı | bölüm" + parça metni
- **Ne zaman:** `#1475acb` (`Chunk.embed_text`).
- **Neden:**
  - Eski pilot öneke kayıttan marka ve ürün adını da koyuyordu. Bunun nedeni, reranker'ın
    ceket ve pantolon belgelerini ayıramamasıydı (`docs/SIMPLIFY.md` D19 ve H-R4: tek
    belge ailesine göre ayarlı).
  - Bu repoda yalnız başlık ve bölüm adı var. Değişikliğin ölçümü yok.

### Markdown başlıklarıyla okunur (değiştirildi: önce düz metindi)
- **Ne zaman:**
  - İlk hâl: `#1475acb`, `.md` düz metin olarak okunuyordu. Neden bilinmiyor.
  - Değişiklik: `#c44c599` (PR #16, 2026-11-12), `ingest/markdown.py`.
- **Ne değişti:**
  - CommonMark ve tablolarla okunuyor (markdown-it-py, zaten bağımlılıktı).
  - Başlıklar düzeyleriyle bölüm yolu oluyor ("Ayarlar · Genel · Hafta numaraları").
  - Vurgu, satır içi kod işareti ve kaçış ters bölüsü metinden çıkıyor. Bağlantının metinde
    yazmayan adresi parantez içinde kalıyor. HTML aynen kalıyor; yalnız `<br>` satır sonu
    oluyor.
  - Tablo satırları başlıklarıyla ayrı parça. Sıralı listede madde numarası kalıyor.
  - Sayfası ve sayfa adı olmayan parçanın konumu bölüm yolu (`SourceLocation.section`).
    Kaynak etiketi ve kaynak paneli bunu gösteriyor.
  - Kural biçim düzeyinde. Başlık düzeyi bildirmeyen biçimlerde (PDF) bölüm kuralı
    değişmedi. Excel'de her sayfa en üst düzey başlıktır ("Excel'de her sayfa kendi
    bölümüyle başlar").
- **Neden:**
  - Ürün hedefi "cevabın kaynak bölümü görünür" ve FastReact belgeleri markdown.
  - Önce başlıklar bölüm adı olmuyordu ve kaynak yalnız dosya adıyla görünüyordu.
  - Kaynak panelinde ham `**` ve `\*` işaretleri görünüyordu.
- **Onay:** Bölme mantığı değişikliği ve markdown belgelerinin bir kez yeniden işlenmesi
  ekip tarafından onaylandı (2026-11-12).
- **Ölçüm** (FastReact 18 soru, her soru bir kez):
  - Parça sayısı 1847'den 3648'e çıktı; 967'si tablo satırı.
  - Doğrulanmış cümle 30'da kaldı, gizlenen cümle 0'dan 2'ye çıktı. İkisi de modelin
    alıntı seçimi; kalıcı olup olmadığı bilinmiyor (açık notlar).
  - Beklenen dosya 1. sırada: 9/17'den 14/17'ye. Aynı belgenin bölümleri (`_partN`) tek
    belge sayılınca 11/17'den 14/17'ye. Beklenen dosyalar
    `ornek-belgeler/03_Test_Sorulari.md` tablosundan.
  - Seed 7 ve seed 11 soru bazında aynı: 37/40, doğrulanmış yanlış 0. Soruların 38 ve
    39'u önbellekten geldi, yani modele giden bağlam değişmedi. Bu sonuç modelin yeniden
    davranışını değil, örnek belgelerin parçalarının etkilenmediğini gösteriyor.
  - Vektörleme süresi: ölçüm indeksi 1655 sn'den 3468 sn'ye çıktı. Ama bu sırada uygulama
    da aynı anda vektörlüyordu; temiz süre ölçülmedi. Parça sayısı iki katına çıktığı için
    sürenin de yaklaşık iki katına çıkması bekleniyor (çıkarım, ölçüm değil).
- **Yeniden düşünülür:** Gerçek markdown belgelerinde parça sayısı ve süre kabul edilemez
  olursa, ya da gizlenen cümleler kalıcı çıkarsa.

### PyMuPDF kullanılmaz; Docling ve pypdfium2
- **Ne zaman:** 0001. Eski pilot PyMuPDF kullanıyordu.
- **Neden:**
  - PyMuPDF AGPL lisanslı (eski pilot `docs/arastirma/02-pdf-isleme.md`).
  - Eski pilotta PyMuPDF metin katmanı yedeği 143 sayfa kurtarmıştı. Docling bir belgenin
    sayfalarının %94'ünü görsel saymıştı.
  - Bu repoda aynı iş pypdfium2 ile yapılıyor: ayrıştırıcının metin katmanının yarısından
    azını yakaladığı sayfa yeniden okunur (`pages_missing_text`).
- **Yeniden düşünülür:** Lisans durumu değişirse.

### Office dosyaları LibreOffice ile PDF'e çevrilir; .xlsx doğrudan okunur
- **Ne zaman:** `#1475acb`. Eski pilot yalnız PDF okuyordu.
- **Neden:** Gerçek belgeler karışık türde geliyor (CLAUDE.md kural 3).
- **Not:** Ağır araçlar yalnız işçide çalışır; belgeler internetsiz işlenir (0001).

### Excel sayıları gösterildiği biçimde yazılır; Türkçe bölge ayarı varsayılır
- **Ne zaman:** `#c44c599` (PR #16, 2026-11-12), `ingest/spreadsheet.py`. Önce kayıtlı ham
  değer yazılıyordu: yüzde biçimli hücre `0.12`, tutar `1234.5`.
- **Ne yapılıyor:**
  - Biçim kodunun ilk bölümü uygulanıyor: yüzde, binlik ayraç, ondalık hane, tırnaklı sabit
    metin, sıfır doldurma.
  - Tarih, kesir ve bilimsel gösterim desteklenmiyor. Tarih ISO biçiminde, diğerleri genel
    biçimde yazılıyor.
  - **Bilinen sınır, para birimi simgesi:** Excel'in kendi para birimi biçimindeki köşeli
    parantezli simge (`[$₺-41F]`, `[$TL-41F]`) yazıdan düşüyor: `1.234,50`. Tırnaksız `TL`
    içeren biçim genel biçime düşüyor: `1234,5`. Yalnız tırnaklı `"TL"` korunuyor:
    `1.234,50 TL`. Önceki hâlde de simge yoktu, gerileme değil. Ama içerik kaybı (kural 3);
    açık notlarda.
  - Eksi değer her zaman eksi işaretiyle yazılıyor. Biçimin eksi bölümü (parantez, yalnız
    renk) kullanılmıyor; işaret kaybolup değer değişmesin diye.
  - Kayıtlı değeri olmayan formül hücresi okunamıyor. Belge raporunda hücresiyle birlikte
    uyarı olarak çıkıyor; önceden sessizce kayboluyordu.
- **Bölge ayarı kararı:** Excel sayıyı açan bilgisayarın bölge ayarıyla gösterir ve dosyada
  bölge yazmaz. Türkçe bölge ayarı (ondalık virgül, binlik nokta) varsayıldı; ekip onayladı
  (2026-11-12).
- **Yüzde işaretinin yeri:** Biçim kodundaki gibi kalıyor (`12%`). Türkçe Excel'in `%12`
  gösterip göstermediği denenmedi; ekip kararıyla dokunulmadı.
- **Neden:** Kaynaktaki yazılışla eşleşme bozuluyordu ve değer sessizce eksilebiliyordu
  (kural 3: içerik kaybı olmamalı).
- **Ölçüm:** Örnek Excel dosyalarında bütün hücreler metindi; taban sonuçları değişmedi.
  Biçimli sayı içeren gerçek dosyayla ölçülmedi.
- **Yeniden düşünülür:** Belgeler başka bölge ayarlı bilgisayarlardan gelirse, ya da gerçek
  dosyalarda yüzde ve tarih yazılışı kaynakla eşleşmezse.

### Parçalama kuralının sürümü belgeye kaydedilir
- **Ne zaman:** `#c44c599` (PR #16, 2026-11-12), `ingest/formats.py` (`RULES_VERSIONS`).
- **Ne yapılıyor:**
  - Her biçimin kural sürümü belge raporuna yazılıyor.
  - Eski sürümle işlenmiş belge listede "eski okuma kuralıyla işlendi" diye görünüyor.
  - Bir biçimin parçalarını ya da konumlarını değiştiren her değişiklikte o biçimin sürümü
    artırılıyor. Bu kayıt yazıldığında Excel (xlsx, xls), PDF, görsel ve Office 3'te; Markdown,
    metin ve SQL 2'deydi. 22 Kasım'da PDF ve Office 20, görsel 15, Excel 4, Markdown 3, metin ve
    SQL 2. Güncel sürümler ve her artışın gerekçesi `formats.py`'de (`RULES_VERSIONS` ve
    yorumları); bu kayıttaki sayılar güncellenmez.
    PDF, görsel ve Office 2: OCR kalite puanında tek büyük harf çöp sayılmaz. Office da
    2'ye çıkarıldı (ürün sahibi kararı), çünkü PDF'e çevrilip aynı OCR kararından geçiyor.
    PDF, görsel ve Office 3 (2026-11-13): yeniden işleme belgenin kayıtlı dilini ("tr") OCR'a
    veriyordu, OCR yalnız `tur` ile okunuyordu; ilk yükleme ise `tur+eng`. Aynı dosya iki yolda
    farklı okunuyordu (`dikim-foto`'da tolerans `1,0` yerine `10`). Artık OCR her işlemede
    `tur+eng`; katalog dili yine parçalardan belirlenir. Sürüm yalnız sayıya baktığı için
    sürüm 2'deki bütün PDF, görsel ve Office belgeleri (ilk yüklemede zaten tur+eng ile
    okunanlar dahil) "eski kural" görünür. Office de aynı yoldan etkilendiği için (taranmış
    sayfa ve gömülü görsel OCR'ı) ürün sahibinin kararıyla 3'e çıkarıldı.
  - Sonra (sürüm 7'den beri): `is_outdated` yalnız sayıya bakmaz. Bir geçiş yalnız belli sayfa
    türlerinin çıktısını değiştirdiyse yalnız o türden sayfası olan belge eskir
    (`_CHANGED_PAGE_KINDS`).
- **Neden:** Parçalama kuralı değişince eski belgeler sessizce eski parçalarıyla kalıyordu.
  Hangi belgelerin yeniden işlenmesi gerektiği bilinmiyordu.
- **Neden kodla engellenmedi:**
  - Uygulama hiçbir zaman toplu yeniden indeksleme yapmıyor.
  - Ölçümde indeks zaten parmak iziyle korunuyor.
  - Yeniden işleme elle (ekip kararıyla) yapılıyor.
- **İlk kullanım:** 366 belge (362 md, 3 xlsx, 1 sql) tek seferde yeniden işlendi. Sonuç:
  377/377 hazır, eski kuralla kalan 0.
- **Onay:** Bu yeniden işleme ekip tarafından bir kez onaylandı (2026-11-12). Sonraki
  sürüm artışları yeniden onay ister.
- **Sürüm geçmişi** (2026-12-04'te `ingest/formats.py`'deki yorumdan taşındı; sürüm sayıları ve `_CHANGED_PAGE_KINDS` kodda, değişmedi). Numara PDF ve Office sürümüdür; öbür biçimin sürümü parantezde ya da satır başında yazılı:
  - 2: tek büyük harf OCR çöpü sayılmaz, düşen sayfa için uyarı (Office dahil).
  - 3 (PDF, görsel, Office): yeniden işlemede de OCR tur+eng (kayıtlı dile bağlı değil).
  - 4 (PDF, görsel, Office): OCR'lı tablo hücreleri iki okumayla doğrulanır (kesirler okunur).
  - 5 (PDF, görsel, Office): tabloyu kaplayan etiket ve not satırları satırların bölümüne girer.
  - 6 (PDF, görsel, Office): taranmış çizgili tablolar çizgilerinden, hücre hücre okunur.
  - 7 (PDF, görsel, Office): OCR'da eğiklik düzeltme yok; fark filtresi tablo notuna bakar.
  - 8 (PDF, görsel, Office): metin katmanı olmayan sayfalar sayfa okuyucusuyla okunur (0010).
  - 9 (PDF, görsel, Office): OCR'lı sayfalardaki tablolar hücre hücre yeniden okunmaz.
  - 10 (PDF, görsel, Office): sayfa okuyucusunda form gibi tablolar başlıksız, okunduğu gibi.
  - 11 (PDF, görsel, Office): okunduğu gibi yazılan satırda boş hücre yerini korur.
  - 12 (PDF, görsel, Office): boş hücre işareti "(boş)".
  - 13 (PDF, görsel, Office): başlığı ile satırları aynı sayıda hücre taşımayan tablo başlıksız.
  - 14 (PDF, Office): docling tablosunda da aynı iki koruma (ortak yardımcı): tahmin edilen başlık her veri satırıyla aynı sayıda dolu hücre taşımalı; başlıksız satırda boş sütun "(boş)". Excel 4, Markdown 3: hiç başlığı olmayan satırda boş hücre "(boş)".
  - 15 (PDF, Office): eski OCR yolu ve gömülü görsellerin ikinci okuması okuyucu kuralıyla (sayım; harf-rakam eşdeğerliği yok, rakamsız kod denetlenir, virgül ≠ nokta).
  - 16 (PDF, Office; görsel 14): başlıkta ve satır bağlamında belirsiz okunan değer parçanın belirsiz listesine girer (yalnız OCR'lı sayfalar).
  - 17 (PDF, Office): gömülü görselin öğeleri sayfadaki yerine girer (sona değil).
  - 18 (PDF, Office): docling'in sayfa üst bilgisi de gezilir; kod taşıyan üst bilgi bölüm olur.
  - 19 (PDF, Office; görsel 15): okuyucu yolunda değer taşıyan başlık metin olarak da kalır.
  - 20 (PDF, Office): eski OCR yolundan (gömülü görsel, ocrmypdf) gelen parçalar işaretlenir; değerleri doğrulanmış gösterilmez (karar 0022). Okuyucu yolunun parçaları değişmedi.
  - 21 (PDF, Office): gömülü görselin iki Tesseract kipi art arda eklenmez; her parça kiplerin en çok okuduğu sayıyla karşılaştırılır (iki kipin okuduğu değer çift sayılıyordu).
  - 22 (PDF, Office): U+2010/U+2011 tireli kod taşıyan sayfa üst bilgisi de bölüm olur (karşılaştırma bu tireleri kısa tire okur; tools.page_header_identifies).
  - 23 (PDF, Office; görsel 16): okuyucu yolunda önceki sayfada yapıdan kabul edilen başlık satırının aynısı başlıktır; içerikten sonra gelen kodsuz ilk başlık kök değildir, düzeyi bilinmeyen başlıklar kardeştir (bütün yollar; SQL 3, Markdown ve Excel düzeyli).
  - 24 (PDF, Office): eski OCR yolu kaldırıldı (karar 0028). Zayıf ya da taranmış metin katmanlı sayfa okuyucuya gider; metinli sayfadaki gömülü görsel okunmaz, uyarı çıkar.
  - 25 (PDF, Office): metinli sayfadaki gömülü görseller sayfa okuyucusuyla okunur (0028).
  - 26 (PDF, Office; görsel 17): okuyucunun LaTeX kesri çift parantezli argümanla ve kesri saran grup parantezle de kesre çevrilir ("1\\frac{{1}}{{8}}", "-{1\\frac{1}{4}}").
  - 27 (PDF, Office; görsel 18): okuyucu yolunun ikinci okuması Qwen3-VL (alınamazsa Tesseract); okuyucunun boş bıraktığı şekil blokları Qwen3-VL ile okunur, Gemma denetler (karar 0035). Aynı sürüm parçalamayı da kapsar (bulut anahtarı olmasa da): tablo satırının bölümü üstündeki ve yatayda örtüşen başlıktan; düzeyi bilinmeyen başlıklar kardeştir.
  - 28 (PDF, Office; görsel 19): okuyucunun sıra eki ve yıldız üst simgesi düz yazı ("9^{th}" "9th"); görünen yazısının çoğu metin katmanında olmayan metinli sayfa okuyucuya gider (B1, Tesseract sayımı). Okuyucu ham çıktısının önbelleği ve bulut istek aralığı çıktıyı değiştirmez (2026-12-01).
  - 29 (PDF, Office; görsel 20): B2 turu (2026-12-02). Okuyucu tablosunda rowspan yer tutar, başlık ilk üç satırda ve birden çok satırda aranır (rakamlı başlık ikinci okumayla onaylı), sayı dizisi başlığı, grup ara satırı bağlam olur, şekil satırları tek öğe, seyrek sayfa tam sayfa şekil olarak da okunur; parçalamada belirsiz işaret komşu öğeye ve başlıktan parçaya taşmaz, sayfa başındaki başlıksız satır önceki sayfanın bölümünü devralmaz, numaralı başlıklar düzey verir ("4.3" > "4.3.2").
  - 30 (PDF, Office; görsel 21): tablo ve okuma düzeltmeleri (2026-12-03, önbellekten ölçüldü). Çok katlı başlık ızgarayla, yan yana tablolar ayrı; tekrar eden genel alt başlık önceki ayırt edici başlığın altına; LaTeX işaretleri düz yazı; karşılaştırmada harf-virgül-rakam bölünür, rakamlı parçada harf büyüklüğü eşit; belirsiz işaret hücre düzeyinde, satırları denetlenen tabloda blok sayımı satırlara taşınmaz.
  - 31 (PDF, Office; görsel 22): ızgara başlığının katları ikinci okumayla sütun hizasından eşlenir (satır sırası önemsiz; RL s.76, 2026-12-03).
  - 32 (PDF, Office; görsel 23): işareti iki okumada çelişen başlık onaylanmaz; kesirli hücrede okuyucu ile Qwen3-VL uyuşmazsa Gemma üçüncü kez okur, Gemma Qwen'le aynıysa değer Qwen'in yazımıyla gösterilir (ürün sahibi kararı, 2026-12-03).
  - 33 (PDF, Office; görsel 24): tablo başlığında önceki sayfada öğrenilen başlık ve ilk satırdaki sayı dizisi başlığı yolları kalktı (K4; 2026-12-04).
  - 36 (PDF, Office; görsel 25): Mac paketi (2026-12-12). Tablo dışındaki blokta okuyucu ile Qwen3-VL uyuşmazsa Gemma üçüncü kez okur; Gemma'nın sözcükleri Qwen'inkilerle birebir aynıysa ve okuyucunun uyuşmayan değerleri dışındaki her sözcüğü Qwen'de de geçiyorsa blok Qwen'in metniyle yazılır (Bold s.15 "Above 35" → "3S"; föy sayfa üstü "SS²⁶"). Tek karşı kanıtlı sütun (rakamlı sütun adı), kanıtlı en az iki sütunu olan tablonun başlığını düşürmez (föy malzeme tablosu, "001: Black // White"). Okuması JSON gelmeyen şekil bloğu rapora uyarı yazar (B28).
  - Excel 5: altında satır olmayan başlık satırı başlık sayılmaz; satırları etiketsiz yazılır.
  - Excel 6: tek sütunlu sayfa başlıksızdır; her hücre ayrı, etiketsiz satır (ürün sahibi kararı).
  - Excel 7: para birimi simgesi ("[$₺-41F]", tırnaksız "TL") gösterilen yazıda kalır (B2 l).
  - SQL 3: içerikten sonra gelen kodsuz ilk başlık kök değildir (bölüm yolu ortak kodda).
  - SQL 4: yorum başlıkları düzeysizdir, kardeştir; kod taşımayan ilk başlık kök değildir ("-- Rapor A" / "-- Rapor B": ikinci bölüm "Rapor B"; karar 0035).
  - SQL 5: tekrar eden genel yorum başlığı önceki ayırt edici başlığın altına girer.
- **Koddan taşınan ölçüm notları (2026-12-04; yorumlar kısaltıldı):**
  - **Görünen yazısı metin katmanında olmayan sayfa** (`ingest/tools.py`, `MISSING_WORDS` = 10, `MISSING_SHARE` = 0,5): 2026-12-01 ölçümü, 277 metinli sayfa. Bold s.2, 11, 12'de katmanda olmayan sözcük oranı ≥ 0,85; öbür belgelerde en çok 0,19 (her sayfadaki altbilgi damgası); logolu kapak 6 sözcükte kalır. Sayım 150 dpi'da yapılır (B1 ölçümü, 2026-12-01).
  - **Çeviri beklenmeden başlar** (`ask/steps.py`, `start_translation`): niyet sınıflandırıcısı ve çeviri art arda beklenince cevap yaklaşık 0,8 sn gecikiyordu (soru günlüğü, 2026-11-22).
  - **Okuyucu modelinde 6 deneme** (`page_reader.py`, `_PACED_RETRIES`): 2026-12-01'de Lacoste işlenirken 429'lar saatte 3, 9, 15 geldi; 3 deneme (14 sn) tükendi, devre 13:41'de açıldı.
  - **Arayüz testi 2026-12-03'ün okuma kuralları** (`page_reader.py`): 8. soru, cevapta "\rightarrow" göründü (LaTeX işaretleri düz yazı); 11. soru, "9th,2025" / "9th, 2025" (harften sonra virgül iki sözcük); 1. soru, "KNT-226131/LIVe" / "…/LIVE" (rakamlı parçada harf büyüklüğü); 3. soru, "13 3/4" / "14 3/4" (hücre düzeyinde işaret). Türkçe "on" sayı sözcüğünün ardından rakam gelirse sayı değildir ("blocking on 3 stripes", günlük 2627; `verification/text.py`).

### SQL komutları kod bloğu olur; komut aynen gösterilir
- **Ne zaman:** 0001, `#1475acb`, `#cae391f`.
- **Neden:** Kural "sistem komutu yerleştirmez, değiştirmez, çalıştırmaz" (0001). Model
  komutu yazmaz, yalnız kaynak numarasını verir (`kod_kaynak_no`). Ölçüm yok.

### Excel: altında satır olmayan başlık başlık değildir (2026-11-22, #136)
- **Sorun:** Tek dolu satırı olan sayfa (ör. yalnız A1'de "Not: tork 12 Nm") başlık satırı sanılıyor, hücre metni hiçbir parçaya girmiyordu (kural 3).
- **Kural:** Altında dolu satır olmayan başlık satırı başlık sayılmaz; hücreleri etiketsiz satır olarak yazılır ("Kod | (boş) | Tork"). Excel kural sürümü 5. Yüklü 3 Excel'in çıktısı değişmedi.
- **Tek sütunlu sayfa (2026-11-23, #140, ürün sahibi kararı):** hiçbir satırında birden fazla dolu hücre olmayan sayfa başlıksızdır; her hücre ayrı, etiketsiz satır ("Not 1: Not 2" oluşmaz). Bedel: gerçek başlıklı tek sütunlu liste ("Parça No" ve altında kodlar) etiketsiz yazılır, içerik korunur. Excel kural sürümü 6. Yüklü ve ölçüm setlerindeki 19 xlsx'in çıktısı değişmedi.

### Excel'de her sayfa kendi bölümüyle başlar
- **Ne zaman:** 2026-11-13. `excel-sayfa-bolum` dalı; ürün sahibi onayı.
- **Kural:** Excel sayfa başlığı en üst düzey başlıktır; önceki sayfanın adı ve başlığı
  sonraki sayfanın bölüm yoluna girmez. Yalnız tablo biçimleri (xlsx, xls) etkilenir; Word,
  PDF ve Markdown başlıkları değişmez. Tablo biçimlerinin kural sürümü 3: önceden yüklenmiş
  Excel'ler arayüzde "eski kuralla işlendi" görünür ve yeniden işlenmelidir.
- **Neden:** Sayfa başlığının düzeyi yoktu; ikinci sayfa ilk sayfanın altına alt bölüm
  olarak giriyordu (`PNT-3101 · … · PNT-3102 · …`). Önceki sayfanın kodu sonraki sayfaların
  parçalarında da görünüyor, arama yanlış sayfanın satırını öne çekiyordu (kural 1).
- **Ölçüm** (ölçüm indeksi n10; uygulamanın indeksine dokunulmadı. Yalnız Excel belgeleri
  yeniden işlendi, değişen yalnız çok sayfalı iki
  belge: taban setlerinde `dikim-excel` 7 parça, sınır setinde `sinir-model-sayfa` 9 parça;
  işleme ve vektör birkaç saniye; canlı maliyet toplam ~0,01 $):
  - Sınır setine model başına sayfa düzeninde bir Excel ve 5 soru eklendi (kod yalnız sayfa
    adında). Sızıntı varken 1 doğrulanmış yanlış: "PNT-3102 M beden basen 96 mı?" sorusuna
    PNT-3101 sayfasının satırı getirilip 96 doğrulandı. Düzeltmeden sonra 0: doğru sayfadan
    101. `PNT-3101 S beden boy` gizliyken doğru oldu; olmayan model (PNT-3104) iki koşuda da
    "geçmiyor".
  - Taban 7 ve 11: hiçbir sorunun sonucu değişmedi (`dikim-excel` soruları dahil).
  - Tek sayfalı Excel'lerin parçaları değişmez; sürüm biçim düzeyinde olduğu için onlar da
    "eski kuralla işlendi" görünür, ama yeniden işlenmeleri zorunlu değil.
- **Sonra düzeltilen** (`sinir-olcu-adlari` dalı):
  - Yeni belge eski beden tablosuyla aynı ölçü adlarını (Bel, Basen) taşıyordu; model adı
    vermeyen eski iki sınır sorusu (`sinir-sutun-basen-m`, `sinir-sutun-bel-l-teyit`) haklı
    olarak netleştirme soruyordu. Ölçü adları Göğüs, Omuz, Kol boyu yapıldı.
  - Üreticide grup başlığı son beden sütununa (L) uzanmıyordu; iki soru doğru değeri bulup
    alıntıdaki etiket kaynakla birebir tutmadığı için gizleniyordu. Grup başlığının kapsadığı
    sütun sayısı artık açıkça veriliyor (dikim tablolarında tolerans sütunu dışarıda kalır).
  - Yalnız bu belge yeniden işlendi (9 parça, 4 sn). Sınır seti 32/32, doğrulanmış yanlış 0;
    canlı maliyet 0,0009 $ (yeni 4 soru; değişen bağlamla sorulan 12 eski soru önbellekten).

## Karar belgeleri

<a id="karar-0029"></a>

### 0029: Fark tablosunun notu sorgu anında komşu parçadan okunur (okuyucu düzeltilene kadar)
Tarih: 2026-11-26. Ürün sahibi onayı. Dal: `fark-tablosu-notu` (#153); ek: `suzgec-kesimden-once` (filtre kesimden önce). Kod: `src/visual_agent/ask/steps.py` (`_table_note`, `retrieve`).

**Sorun.** 26 Kasım teşhisi: indeksteki 3.093 tablo satırının hiçbirinde `table_note` dolu değildi; fark filtresi (0006, 0013) hiçbir satırı ayıklamıyordu. Sayfa okuyucusu "Grade Rule Display: Increment" notunu tablonun içinde değil, tablodan sonra ayrı bir metin parçası (11 tablo) ya da tablonun son satırı (13 tablo) olarak veriyor; not ise yalnız tablonun içindeki kaplayan satırdan dolduruluyor (`pdf_tables.py`, `_with_table_context`). Örnek: 6026417 "MD ön ağ" sorusunda s.13'teki fark satırı (MD -3 3/8) s.11'deki ölçüyle (12 1/4) birlikte modele gidiyor, model aynı belgede iki değer görüp netleştirme soruyordu. Fark değeri ölçü diye verilebilirdi (kural 1).

**Kural.** Satırın notu doluysa o kullanılır. Boşsa ve satır sayfada kutulu bir tablodaysa (aynı sayfa ve aynı ilk kutu aynı tablodur): tablonun son satırı fark ifadesi taşıyor ve bir önceki satırı taşımıyorsa not odur; taşımıyorsa tablodan hemen sonraki parça aynı sayfada bir metinse not odur. Önceki satır koşulu inceleme turunda eklendi: satır metni "Sütun: değer" biçiminde olduğu için "Fark" adlı bir sütun her satırda yazılıdır; bu koşul olmadan böyle bir ölçü tablosu bütünüyle gizlenirdi. Tek satırlı tabloda son satır not sayılmaz. Sayfası ya da kutusu olmayan parçalar (Excel, Markdown, düz metin) değişmez. Parça kimliği "belge:sıra" olduğu için komşu parça bellekteki dizinden (`IdentifierIndex.chunk`) okunur; ek sorgu yoktur.

**Fark ifadeleri** (`_RELATIVE_RE`, büyük-küçük harf duyarsız, sözcük sınırıyla): increment, increments, incremental, delta, deltas, difference, differences, fark, farklar, farkı, farki, artış, artışlar, artışı. Türkçe "fark" listede. Eşleşmeyenler: "farkları", "farkın", "farkını", "artışları", "değişim", "sapma"; "farklı" (sözcük sınırı) da eşleşmez. Liste değişmedi; pilot Türkçe belgelerde nota başka bir ifade yazılıyorsa genişletilmesi ayrı karardır.

**Neden sorgu anında.** Okuyucuda düzeltme PDF kural sürümünü artırır: bütün PDF ve Office belgeleri "Eski kural" olur, taranmış belgeler Mac'te ≈ 40 dk yeniden işlenir, sonra veri paketi Windows'a taşınır. Sorgu anı kodu yeniden işleme istemiyor. Ek süre 50 sorguda p50 0,09 ms, p95 0,28 ms.

**İnceleme (yüklü 394 belge; karar kuralı: yanlış eşleşme 0 ve p95 ≤ 50 ms).** 591 tablo. Ardından aynı sayfada metin gelen 318 tablonun 11'inde not eşleşti, hepsi Increment; 14 "Absolute" notu ve FastReact'taki "incremental" metinleri hiçbir tabloya bağlanmadı. Notun tablodan önce geldiği vaka 0. Çok tablolu 11 sayfada not her seferinde hemen önündeki tabloya bağlandı (sayfa başlığı tablosuna değil). Son satır kuralı 13 tabloda, hepsi Increment; son olmayan satırında fark ifadesi geçen tek satır FastReact'taki `@DTVAR … Difference between 2 dates` (kurala girmiyor). Yanlış eşleşme 0.

**Etki.** 14 belgede 297 satır (not satırları dahil) artık kaynak olmuyor: 6013448 44, 6026399 30, 6026400 18, 6026411 9, 6026412 4, 6026416 28, 6026417 20, 6026418 25, 6026419 14, 6026420 25, 6026421 15, 6026450 23, 6026451 16, 6028355 26. Taban parça depolarında 0 satır (Windows'taki 20–21 Kasım kopyaları; güncel Mac parçalarıyla doğrulanmadı).

**Bilinen sınırlar.**
- Okuyucunun notu hiç okumadığı 4 fark tablosu yakalanmaz: 6026412 s.15, 6026422 s.13, 6026411 s.16, 6026400 s.16 (55 satır; sayfa görüntüsünde dördü de fark tablosu, 6026411 s.16'da not sayfada yazılı ama parçalarda yok). 55 satırın 53'ü ölçü satırı (Description taşıyor) ve 53'ünün ölçüsü aynı belgenin önceki bir mutlak tablosunda da var; mutlak karşılığı olmayan 0. Bu 53 satırda bir fark değeri ölçü diye gösterilebilir. Düzeltme yapılmadı; okuyucu düzeltmesiyle birlikte ele alınır.
- Görülmemiş bir belgede tablonun hemen ardından fark ifadesi taşıyan sıradan bir paragraf gelirse ya da yalnız tablonun son satırı böyle bir ifade taşırsa o tablonun satırları kaynak olmaz (gizleme yönünde; bugünkü indekste 0 vaka).
- Sayfaya bölünen tabloda not yalnız kendi sayfasındaki parçaya bağlanır: not s.14'teyse s.13'teki satırlar notu görmez. Yüklü föylerde her sayfanın kendi notu var (biçim 1 ya da 2); notu olmayan sayfa yukarıdaki 4 tablodur.
- ~~Filtre ilk 8 kaynağın içinden siler, yerine parça getirmez~~ Düzeltildi (2026-11-26, `suzgec-kesimden-once`): filtre 8'e kesmeden önce ilk 20 adaya uygulanır, ayıklanan satırın yerine sıradaki parça girer. Filtre bir şey ayıklamazsa ilk 8 eskisiyle birebir aynıdır (yüklü belgelerde 50 sorgunun 42'si; değişen 8 sorgunun hepsinde eskiden 8'den az kaynak gidiyordu). Ek süre, 20 aday üzerinde filtrenin 8 adaya göre fazlası: p50 0,09 ms, p95 0,40 ms (yukarıdaki p95 0,28 ms not aramasının 8 aday üzerindeki süresi).

**Canlı ölçüm (Windows, 2026-11-26, bir kez, 0,00030 $).** "6026417 şortta MD bedende ön ağ kaç?" → "bulunamadı". s.13'ün fark satırları ayıklandı, ama s.11'deki doğru satır (RS005, MD 12 1/4) da ilk 8'de değildi: modele 4 kaynak gitti (#106, #95, #94, #97). Çevrimdışı yeniden kurulum: yoğun kolda satır 12. sırada; BM25 sorgusu "front rise" içerirse füzyonda 2., "front crotch" içerirse 14. Kaynaklar "front crotch" çevirisiyle örtüşüyor (çeviri kaydedilmiyor). Filtre ilk 20'de uygulanıp sonra 8'e kesilseydi satır "crotch" çevirisinde de 7. sırayla kaynaklara girerdi. Bu değişiklik ürün sahibinin ayrı onayıyla aynı gün bu karara eklendi (aşağıdaki bilinen sınır maddesi ve ikinci canlı ölçüm). Hedeflenen sonuç ("netleştirme sormadan 12 1/4, doğrulanmış") bu ölçümde alınmadı; kök neden arama (çeviri sözcüğü), filtre değil.

**Canlı ölçüm, filtre kesimden önce (Windows, 2026-11-26, bir kez, 0,00039 $).** Aynı soru → yine "bulunamadı". Bu kez modele 8 kaynak gitti, s.11'deki doğru satır (RS005 "Front Rise from Top Edge - Straight", MD 12 1/4) 6. sıradaydı, s.13 satırı yoktu. Bilgi kaynaktaydı; model "ön ağ"ı "Front Rise" ile eşleştirmedi ve "bulunamadı" dedi. Aynı soruda 26 Kasım'da (iki "Front Rise" satırı varken) model eşleştirip netleştirme sormuştu. Katman: model (Türkçe terim ile İngilizce ölçü adı); istem değiştirilmedi, yeniden sorulmadı.

**Kaldırma.** ~~Sonraki planlı yeniden işlemede not okuyucuya taşınacak (satırların `table_note`'u dolacak); o zaman sorgu anı kodu (`_table_note`'un komşu arama kısmı ve `IdentifierIndex.chunk`) kaldırılacak.~~ Yapılmadı (2026-11-26, Mac teşhisi): okuyucu notu çıktısında vermiyor; sorgu anı kodu kalır (aşağıda, "Okuyucu notu teşhisi").

**Teşhis alanlarıyla üç koşu (Windows, 2026-11-26, 0,00120 $; `gunluk-teshis-alanlari`).** Modele giden soru üçünde de Türkçe özgün metin; çeviri yalnız BM25'e gidiyor. Koşu 1 ve 3: BM25 "front crotch length", doğru satır 6. sırada, model ham çıktısı `{"tur": "bulunamadi"}`. Koşu 2: BM25 "front rise", satır 1. sırada, model "MD bedende ön ağ 12 1/4." yazdı ve doğru alıntıyı verdi; cevap "OCR değeri belirsiz" diye gizlendi, çünkü bu satırda 12 ve 1/4 dahil değerlerin çoğu iki okumada uyuşmamış (`ocr_uncertain`). Sonuç: model "ön ağ"ı "Front Rise" ile eşleştirebiliyor (koşu 2), ama satır geride ve "Back Rise" kaynaklarda yokken eşleştirmedi (koşu 1 ve 3); tutarlı bir model hatası değil, çeviriye bağlı sıralama ile birlikte çalışan bir zayıflık. Doğru cevap çıksa bile bu satırın değeri okuma katmanında belirsiz olduğu için gizlenir (kural 1 gereği). Düzeltme yapılmadı.

**Okuyucu notu teşhisi (Mac, 2026-11-26).** Dört sayfa (6026412 s.15, 6026422 s.13, 6026411 s.16, 6026400 s.16) sayfa okuyucusuyla yeniden okundu (6–17 sn/sayfa, uygulama verisine yazılmadı). Sayfa görüntüsünde dördünde de not tablonun alt satırında, sağda ("Grade Rule Display: Increment"). Okuyucu çıktısında not hiçbirinde tam yok: 6026411'de alt satır hiç okunmadı; 6026412'de yalnız "Displaying 1 - 18 of 21 results" dipnotu; 6026400'de alt satırın yalnız ilk hücresi; 6026422'de satır "Grade Rule" sözcüğünde kesiliyor, "Increment" yok. Okuyucu notu vermediği için okuma anında `table_note`'a yazılamaz; sorgu anı kodu kalır, bu dört tablo bilinen sınır olarak kalır.

<a id="karar-0048"></a>

### 0048: Para birimi "$" denemesi geri alındı; iki kural 1 açığı koruma testi (2026-12-05, Mac, `dolar-isareti`)

- **Sorun:** `page_reader._QUOTES` her "$" işaretini siliyor; `canonical` okuyucu parçasının gösterilen metnine de uygulandığı için para birimi kayboluyor (QM s.15: "0.00", "0.01-5000.00", başlık "Expense Offset ()"). Açık notlarda "Kural 1 şüphesi (a)".
- **Deneme:** yalnız okuyucunun LaTeX sınırlayıcısı ("$ \\frac{1}{2} $", "$$ … $$") silinecek, para birimi kalacaktı. Sınırlayıcı önce bir işarete dönüp LaTeX düzenlerinden sonra silinmeliydi; erken silinince "For $ \\frac{900}{43m} $" "For900/43m" oluyordu (önbellekte 7 metin). Önbellekteki 2.825 okuma kaydında 9.264 "$" 81 metinde; para birimi yalnız QM s.15'te.
- **Açık 1 (inceleme, KRİTİK):** "$" karşılaştırmaya girince işaret "$16.00" oldu. Cümle ve alıntı "$"sız "16.00" yazınca doğrulayıcı (`_ocr_problems`, `contains_token`) işareti bulamadı; ikinci okumanın yakaladığı yanlış değer doğrulanmış gösterildi. Aynı kökten: "$"lı ve "$"sız geçişler ayrı sayılınca sayım farkı kayboldu ("Min: $5.00" ile "Min: 5.00 Max: $5.00"; YÜKSEK). Düzeltme turu: karşılaştırma ve işaret "$"ı yine yok saydı, yalnız gösterilen metin "$" taşıdı.
- **Açık 2 (ölçüm, düzeltme turundan sonra):** "$" sayının ortasında kalınca ("&gt;$5000.00", "0.01-$5000.00") gösterilen metin "$"lı, işaret "$"sız oldu (">5000.00"); işaret cümlenin ">$5000.00"ında bulunmadı. B2'de gösterilen yanlış 2 → 3 (QM15-21: anahtar ">>$5000.00", okunan ">$5000.00", ikinci okuma ">>$5000.00"; ana dalda işaretli ve gizli).
- **Karar:** CLAUDE.md "tek düzeltme turu": ikinci açıkta değişiklik geri alındı. Kod ana dalla aynı; iki açık koruma testi (`test_currency_value_marked_by_the_second_reading_is_hidden`, `test_currency_dollar_keeps_the_count_difference`): ana dalda geçiyor; ilk deneme sürümünde (dalın ilk işlemesi) ve düzeltme turunda düşüyor (düzeltme turu işlenmedi, inceleme ve ölçüm sırasında yeniden kurularak denendi). Kural sürümü değişmedi.
- **Yeniden denemek için:** "$" gösterilecekse işaret parçası ile gösterilen metin aynı yazımı taşımalı ve doğrulayıcı cümledeki "$"lı ve "$"sız yazımı aynı saymalı (`verification/text.normalize` ya da `contains_token`); bu doğrulamada bir değişikliktir (kural 1, ekip onayı). Okuyucu parçasında para birimi "$" bugün gösterilmez (metin katmanlı sayfada ve Excel'de gösterilir); değer sayı olarak doğrudur.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.
- **Karar (sürüm kapsamı; ürün sahibi, 2026-12-05, oturum 3 talimatı):** "$" bu sürümde bilerek açık kalır. Para birimi okuyucu parçasında silinir, sayılar doğru. Yeniden denemek yukarıdaki koşulla, V2'de.

<a id="karar-0050"></a>

### 0050: Form satırlarında "etiket: değer" denemesi geri alındı; iki incelemenin kural 1 açıkları koruma testi (2026-12-05, Mac, `form-satiri`; kural 8)

- **Sorun (sayım, kod yok):** okuyucu tablolarının okunduğu gibi yazılan satırları ölçüm kopyasının ana dal koşusundan döküldü (betikler repo dışında). 996 satır (Windows dökümü 968; tanımlar birebir değil):
  - form değil 556 (sayfa üst bandı, boş form başlığı, liste, matris; 20 belge);
  - tek hücre 160;
  - form biçiminde 280:
    - **iki okuma aynı çifti veriyor 215 (19 belge): başlıksız yolda eşleme adımı yok**;
    - çift kurulamıyor 43 (tek sayıda hücre ya da etiket yerinde rakam; 18 belge);
    - ikinci okuma yok 15;
    - ikinci okuma çifti doğrulamıyor 7.
- **Deneme:** başlıksız tabloda form satırı "etiket: değer" hücreleriyle yazılacaktı (`_form_rows`). Form şartı: en az iki satır çift sayıda hücreyle en az iki "etiket | değer" yeri taşır; etikette harf var, rakam yok; hiçbir etiket iki kez ya da bir değer hücresinde geçmez. Çift şartı: ikinci okuma çifti de yazıyor.
  - *Ölçüm (ilk sürüm; ölçüm kopyasında önbellekten, bulut kapalı):* 203 satır etiket aldı (18 belge: 17 föyün kapak ve ölçü formu, RL s.85). B2 ve 313 değer tabanla aynı (hedef doğru 54, gösterilen yanlış 2, koruma 0, gerileme 0; 313 değişen 0); işareti değişen parça 0; 40 satırlık örnekte sayfa görüntüsüyle yanlış bağ 0.
- **Açıklar (inceleme, ilk sürüm):**
  - *KRİTİK, birimli etiket:* doğrulayıcı satırın ilk hücresindeki parantezli birimi devrik tablo sayıp satırın bütün değerlerine uygular (`verification.answer._row_measures`). "Width (mm): 56 | Length (cm): 40" satırında "40 mm" cümlesi geçerdi.
  - *YÜKSEK, kayıt tablosu:* başlığı önceki sayfada kalan yıkama ya da malzeme tablosunun devamı form biçimine uyuyor; ikinci okumanın bitişik hücreleri "onaylıyordu" ("Detergent: 30", süre).
  - *YÜKSEK, alt satıra inen birleşik hücre:* alttaki satırın hücreleri bir yer kayıyordu ("White: 200 gsm").
  - *ORTA:* yalnız noktalamadan oluşan değer etiketin kendisiyle doğrulanıyordu.
  - *Düzeltme turu:* parantezli etiket çift kurmaz; çift kanıtı ikinci okumada hücrenin tamamı ya da satırın yalnız bu iki hücresi; alt satıra inen hücreli tablo form değil; boş anahtar çift kurmaz. 161 satır etiket aldı (ilkinin alt kümesi, metin aynı); B2 ve 313 yine aynı.
- **Açık 2 (ikinci inceleme, düzeltme turundan sonra), KRİTİK:** birim değerin içinde ("Torque: 25 (Nm) | Speed: 1500") ya da tam genişlikli parantezle ("Width（mm）: 56 | Length: 40"; doğrulayıcı NFKC ile okur, etiket denetimi okumaz) ilk hücredeyse aynı yayılma sürüyor: "Speed is 1500 Nm", "The length is 40 mm" doğrulanmış gösterilir. Ana dalın biçiminde ("Torque | 25 (Nm) | Speed | 1500") ikisi de reddediliyor. Bağımsız olarak yeniden üretildi. Ayrıca ORTA: değerde iki ":" varsa ("100: White: 690") varyant kuralı susuyor.
- **Karar:** CLAUDE.md "tek düzeltme turu": ikinci açıkta deneme geri alındı. Kod ana dalla aynı; kural sürümü değişmedi. Koruma testleri `test_form_pair_needs_the_second_reading_to_pair_it_too` (6 vaka: kayıt tablosu, satırı tek hücre yazan ikinci okuma, boş kayıt formunun başlığı, alt satıra inen ve yan yana birleşik hücre, noktalama değeri; ilk sürümde düşüyor) ve `test_unit_of_one_form_cell_does_not_pass_for_the_other_values` (3 vaka, doğrulayıcıdan geçirerek: birimli etiket ilk sürümde, değerdeki ve tam genişlikli parantezdeki birim ilk sürümde ve düzeltme turunda düşüyor); ana dalda geçiyor. İlk test "etiket: değer" yazımına bakar; başka ayraçla bir deneme onu sessizce geçebilir, ikincisi yazımdan bağımsızdır.
- **Kök neden ve yeniden denemek için:** asıl açık doğrulayıcıda: `_row_measures` satırın ilk hücresinin birimini bütün etiketli hücrelere sayıyor (devrik tablo için). Okumada çift kurmak bunu her form satırına yayar. Yeniden deneme önce bu davranışı daraltmalı (devrik tabloyu ayırt etmek; doğrulama değişikliği, kural 1, ekip onayı), sonra form eşlemesi; çift kanıtı düzeltme turundaki gibi dar kalmalı. "Bir giren bir çıkar": çift kurmak yeni bir okuma yolu, gösterilmiş bir yanlışı kapatmıyor; yeniden denemede çıkarılacak kural ya da istisna kararı da ekipte. **Not (2026-12-05):** doğrulayıcı tarafı [0052](dogrulama.md#karar-0052) ile daraltıldı.
- Yeniden işleme (gerçek veride), yeniden okuma, bulut çağrısı yok.
- **Karar (sürüm kapsamı; ürün sahibi, 2026-12-05, oturum 3 talimatı):** form satırları bu sürümde yeniden denenmez (V2). Kural 8'in form satırı bölümü açık iş olarak kalır.
- **V2 yeniden denemesi:** tutmadı, [0064](#karar-0064).

<a id="karar-0064"></a>

### 0064: Form satırı yeniden denemesi (ikinci okumanın onayladığı çift): iki incelemede kural 1 açığı verdi, geri alındı (2026-12-09, Mac, `form-satiri-2`; kural 1 ve 8; [0050](#karar-0050)'nin tek yeniden denemesi, V2 adım 3)

- **Denenen:** başlıksız okuyucu tablosunda "etiket | değer" hücreleri yalnız bağımsız ikinci okuma çifti doğrularsa "etiket: değer" yazılır: ikinci okumada satırın yalnız bu iki hücresi ya da tek hücre "etiket+değer". Etikette rakam, parantez, iki nokta yok; değerde birim ve iki nokta yok; birleşik hücreli ve etiketi tekrarlanan tablo eşlenmez. PDF/Office 36.
- **İlk sürümün ölçümü:** ölçüm kopyasında (önbellekten, bulut kapalı, 32 belge) 14 föyde 71 satır eşlendi (hepsi s.1 form tablosu); 40 satırlık örnekte 79 çift sayfa görüntüsüyle denetlendi, yanlış bağ 0. B2 ve 313 değer madde madde aynı. F1 ve F2'nin parçası "Size Range: XS-4XL, SMT-4XLT" ve "Size Range: XS-XXL(4)" oldu; F16 değişmedi (birleşik hücre).
- **Birinci inceleme:** yan yana birleşmiş iki tablo (solda form, sağda başlığı üstte duran tablo), ikinci okuma onları blok blok yazınca sağdaki başlık ve veri satırı çift kanıtını geçiyor: "Pack: 12" (12, Price'ın değeri). Ayrıca Türkçe "İ" etiket korumasını atlıyordu; görsel kural sürümü artırılmamıştı.
- **Tek düzeltme turu:** çiftler ikinci okumada okuyucunun satır sırasıyla (aynı ya da ardışık satırlarda) bulunmalı, tek hücre kanıtı iki noktayla yazılmalı; "İ" katlandı; görsel 25. Bedeli: gerçek föylerde ikinci okuma iki formu da blok blok ve iki noktasız tek hücre olarak yazıyor; eşlenen satır 71 → 0 (dal güvenli ama etkisiz). Ürün sahibi dalın son incelemeye gitmesini, açık çıkmazsa birleşmesini seçti.
- **İkinci inceleme: yeni açık.** Satır sırası denetimi yazılamayan (boş değer, parantezli birim) ya da bulunamayan çiftin yerine bakmıyor; o boşlukla blok blok okunan yan yana tablolar yine çift kuruyor: "Pack: 12" (12, "Weight (kg)"nin değeri), "Qty: Price" (etiket değer sanılıyor). Doğrulayıcının kararı bu cümlelerde ana dalla aynıydı, ama parça belgede olmayan bağı açıkça yazıyor.
- **Karar:** CLAUDE.md "tek düzeltme turu" gereği dal birleşmedi; `src/` ve kural sürümleri ana dalda değişmedi. Altı yan yana tablo girdisi koruma testi (`tests/test_page_reader.py`, `test_side_by_side_tables_read_block_by_block_bind_no_value_to_a_neighbour_label`). Dal (`form-satiri-2`, uç `80b4f6d`) uzakta kayıt, PR yok.
- **Neden tutmuyor (yeniden denemek için):** iki okumanın aynı yapıyı (yan yana iki tablo, blok blok okuma) göstermesi, sağdaki tablonun form mu başlıklı tablo mu olduğunu ayırt etmiyor; föylerin gerçek ikinci okuması ile açığın girdisi aynı biçimde. Yeniden denemenin ön koşulu tablonun yapısını (yan yana iki tablo) okumada ayırmak; çift kanıtı tek başına yetmiyor. Kural 8'in form satırı bölümü açık iş olarak kalır; 0050'nin tek yeniden denemesi kullanıldı, yenisi ekip kararıdır.
- Yeniden okuma yok; bulut çağrısı yok.

<a id="karar-0066"></a>

### 0066: Tablo satırına sütun adı (kural 8) ölçüldü, seçilmedi; V2 için reddedildi (2026-12-09, Mac, ürün sahibi; kod yok)

- **Karar (ürün sahibi, 2026-12-09):** Açık iş, V2 dışı. Asıl engel form satırları (≈705 satır); iki deneme kural 1 açığıyla geri alındı ([0050](#karar-0050), [0064](#karar-0064)). Sütun adı yolu (ii: iki okumada aynı başlık, iii: sayfa devamı) ölçüldü: 109 satır, 5 belge; F1, S1/F2, F16, Q1'e etkisi yok; seçilmedi.
- **Ölçüm (önbellekten, ücretsiz; okuyucu tabloları 25 belgede önbellekten yeniden kuruldu, veritabanıyla birebir; betikler repo dışı):** 4.295 tablo satırından 1.044'ünde (%24,3) hiçbir hücre "Ad: değer" biçiminde değil (2026-12-04 denetimi %23,8; betiği bulunamadı, tanımlar birebir değil). "Ad taşıyor" sayılan 178 satır aslında sayfa üst bandı: 17 föyde 143 bant tablosu başlıklı yazılmış, tarih ve marka yazısı sütun adı olmuş. Adsız satırların nedeni: form, anahtar–değer ve sayfa bandı ≈705; başlık var ama okumada onaylanmadı ≈227 (malzeme tablolarında rakamlı renk başlığı 89); sayfa devamı ≈57 (38'i "başlık onaylanmadı" içinde; kümeler örtüşüyor, toplam 1.044'ü aşar); Markdown ve diğer ≈93.
- **Yollar:** (i) başlıksız tablonun ilk satırını ad yapmak: 462 satır, 430'u form, yanlış ad yazar; ölçülüp elendi. (ii) iki okuma başlıkta hücre hücre aynı, başlık rakamsız, genişlik tutuyor: 79 satır, 2 belge (malzeme tablolarının hiçbiri geçmiyor: başlık iki okumada farklı). (iii) sayfa devamında önceki sayfanın onaylı başlığıyla birebir aynı başlık: 30 satır, 3 belge; bu yolu [0040](surec-ve-turlar.md#karar-0040) (K4) kaldırmıştı. (ii) + (iii) = 109 satır, 5 belge; oran ≈%21,8'e inerdi.
- **Dört soru:** F1 ve S1/F2 form satırı, F16'da doğru parça ilk 8'de yok (arama), Q1 sütun adını zaten taşıyor (eksik olan bölüm adı); hiçbiri değişmezdi.
- **Kural 1 riski:** doğrulayıcı hücre bağını parçanın "Ad: değer" metninden okur, hakem de aynı metni görür: yanlış yazılan sütun adı doğrulanmış görünür (örnek: Bold s.12, [0065](olcum.md#karar-0065) "Başlık onayı").
- **4 Aralık'taki "komşu satır" denemesinden farkı:** o deneme adı satıra yazmıyordu, soru anında tablonun ilk satırını ve komşu satırları modele ekliyordu (okuma ve doğrulama değişmiyordu; [arama](arama.md)); canlıda 8/8/8 (taban 9/8/8), reddedildi. Bu yol adı okumada kalıcı yazar: yeniden işleme (32–33 belge, ≈13 dk, bulut 0) ve doğrulamaya doğrudan etki.
- **Yeniden açmak:** reddedilen, (ii) ve (iii) sütun adı yoludur; yeniden önerilmesi yeni kanıt ister ([02](../02_calisma_kurallari.md), "Kapanan karar") ve okumadaki başlık yoluna dokunduğu için önce [0042](surec-ve-turlar.md#karar-0042)'nin "başlık yoluna dokunulmaz" maddesi netleştirilir ([0065](olcum.md#karar-0065), "Başlık onayı"). Kural 8'in kalanı (form satırları) açık iş olarak V2 dışında; ekip onayıyla seçilir.

