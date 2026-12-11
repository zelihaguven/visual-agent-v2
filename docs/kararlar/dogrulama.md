# Kararlar: Doğrulama

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Doğrulama

### Doğrulama yalnız kodla yapılır; LLM hakem yok

Arşivde: [_archive/kararlar-eski.md](../_archive/kararlar-eski.md#llm-hakem-yok). Değişti: hakem açıldı, [0061](hakem.md#karar-0061).

### U+2010 ve U+2011 kısa tire okunur (2026-11-22, #136)
- `canon_chars` iki tireyi kısa tireye çevirir; `prefixed_codes_in` da aynı biçimde okur. Word'ün bölünmez tiresiyle yazılmış kod ("PNT‑1162") kod olarak tanınır; kaynaktaki "‐5" eksi olarak okunur (önce "5" okunuyor, cevaptaki "5" doğrulanıyordu: küçük bir kural 1 açığı kapandı). U+2012 ve U+2013 eklenmedi: – zaten aralık ve eksi işareti olarak ele alınıyor, "M8–M10" tek ad olurdu.
- Docling yolunda kod taşıyan sayfa üst bilgisi de bu yazımı tanır; PDF ve Office kural sürümü 22. Yüklü veride bu karakter 0.
- BM25 normalleştirmesi de U+2010 ve U+2011'i kısa tireye çevirir (2026-11-23, #140, ürün sahibi kararı; okumayla aynı). Yüklü veride bu karakter 0, vektörler değişmedi.

### Sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer
- **Ne zaman:**
  - Eski pilotun ilk doğrulayıcısı model ve hata kodu rakamlarını sayı denetiminden muaf
    tutuyordu (`MIMARI.md` A4.10).
  - Bu repoda kodlar da denetleniyor: 0001, `#cae391f`. Küçük harfli kodlar `#d0fdd01`
    ile eklendi.
- **Neden:** Kodları kapsama kararının gerekçesi bilinmiyor. Genel ilke: yanlış değer
  gösterilmez.

### Alıntı karşılaştırması: elle yazılmış işaret kuralları yerine markdown ayrıştırıcısı (değiştirildi)
- **Ne zaman:**
  1. `#2805840`: elle yazılmış biçim kuralları (`quote_form`).
  2. `#60fa7ad`: Bugbot bulgusuyla düzeltildi.
  3. `#deb693d` (PR #4): kurallar kaldırıldı, yerine markdown-it-py geldi.
- **Neden:**
  - FastReact'ta 4 doğru cümle yalnız biçim farkı (`**`, `\*`, tırnak türü) yüzünden
    gizleniyordu.
  - Elle yazılmış düzenli ifade eşsiz `**` işaretini yanlış eşleştiriyordu. Sonuç hem
    haksız kabul hem haksız retti.
  - Önbellekten ölçüm: FastReact'ta gizlenen cümle 5'ten 0'a indi, kaynakta olmayan değer
    0, taban setleri değişmedi.
- **Bilinen kalan:** Satır içi kodda kaçış artığı yüzünden haksız ret oluyor (açık notlar).

### Sayı kuralları sertleştirildi (PR #7, #8, #9; 2026-11-11)
Bu kurallar haksız kabulü kapatır:

- Alıntı bir sayının ortasından başlayamaz, ortasında bitemez (`#8a6141e`).
- Kesik alıntının denetlenmeyen kuyruğunda sayı, kod ya da yazıyla sayı olamaz
  (`#40f0850`, `#2ec350a`, `#c9d44c5`).
- Binlik ayraç ve eksi işareti değeri değiştiremez (`#9104a31`, `#2c1fca6`).
- Netleştirme sorusu kullanıcının söylemediği değeri taşıyamaz (`#c96aede`).
- Cümle başındaki "sayı + nokta" ("30. Gün içinde") liste numarası sayılıp denetimden çıkıyordu; artık değer gibi denetlenir. Kaynağın liste numarası yalnız aynı numarayı aynı sözcükle karşılar ("2. Bekleyin" adımı "2. Gün"ü karşılamaz), değer olarak geçen sayıya dayanak olmaz. Netleştirme sorusundaki "30. Gün" de kullanıcının söylemediği değer sayılır (2026-11-23, mimari raporunda doğrulanan kural 1 açığı). Önbellekten ölçüm: taban 7 ve 11 (33+33) ile FastReact (18) cevapları önce ve sonra birebir aynı.

Her birinin bulgusu commit mesajında. Sınır durumlarını sınayan set: `#f603b5f`.

### Birim kuralı: birim alıntıda ya da değerin kendi başlığında yazılı olmalı (değiştirildi)
- **Önceki hâl:** `#3059a93` ile yalnız kaynaktaki birimle çelişen birim reddediliyordu.
  - Kaynakta birimi olmayan değere eklenen birim reddedilmiyordu.
  - Gerekçe: Mac'teki önbellek ölçümünde 51 cevap öğesinin 19'unda görülmüştü; reddetmek
    büyük haksız ret sayılmıştı.
- **Ne zaman:** `#676e9e0`, `#f509be4` (PR #24); `#87860fa` (`sadakat-turu-2`).
- **Kural** (`verification/answer.py`, `_unit_problems`):
  - Cümlede sayının yanındaki birim, alıntıda o sayıyla birlikte yazılı olmalı. Ya da sayıyı
    taşıyan hücrenin kendi sütun başlığında yazılı olmalı.
  - Başlıkta yalnız parantez ya da köşeli parantez içindeki birim sayılır ("Ücret (TL)",
    "Boy [mm]"). Parantezsiz tek harfli sütun adı ("Beden M") birim sayılmaz.
  - Başka sütunun başlığı sayılmaz. "(cm)" yalnız Tolerans sütunundaysa beden değeri "cm"
    alamaz.
  - Devrik tabloda satırın ilk hücresindeki parantezli birim ("Tork (Nm)") o satırın
    değerlerine sayılır.
  - Kodun içindeki rakam ("PNT-1126 S") değer sayılmaz.
  - Geçemeyen cümle gizlenir; yeniden yazılmaz.
- **İstem:** Cevap isteminin 3. kuralına eklendi: "Birimi yalnız kaynakta yazılıysa yaz;
  kaynakta birim yoksa sayıyı kaynaktaki gibi ver."
- **Ürün sahibi kararı (2026-11-12):** Desteklenmeyen birim silinmez, uyarıyla da gösterilmez;
  cümle gizlenir. Gerekçe: gösterilen ve seslendirilen her şey doğrulanmış olmalı.
- **Neden:** Kaynakta yazmayan birim değeri doğrulanmış gösteriyordu. Sadakat turundan önce
  iki taban setinde gösterilen 51 öğenin 13'ünde vardı (örnek: "PNT-1162 L beden bel 42,5
  cm"; kaynakta "(cm)" yalnız Tolerans sütununda).
- **Ölçüm** (seed 7, seed 11, FastReact, sınır seti; iki kez canlı, `sadakat-turu-2`):
  - Gösterilen birim eklenmiş öğe 0.
  - Doğrulanmış yanlış her sette 0.
  - Sınır setinde yanlış sütun 7/7, olumsuzlama 5/5.
  - Geçen soru seed 7'de 34 ve 33, seed 11'de iki koşuda da 35 (önce 37 / 37).
  - Gösterilen doğru cümle sadakat öncesine göre %12,2 az: 49'dan 43'e.
  - Kalan düşüşlerin hepsi, model birimsiz değere "cm" eklediği için gizlenen cümle (açık
    notlar).
- **Bedeli:** Doğru değerli bir kısım cümle gösterilmiyor. Ürün sahibi bu bedeli doğrulanmamış
  birime tercih etti.
- **Yeniden düşünülür:** Ürün sahibinin denemesi ve gerçek belgelerle. Gizlenen doğru cümle
  kabul edilemez çıkarsa.

### Birim yüzünden gizlenen cümlenin yerine kaynak alıntısı gösterilir
- **Ne zaman:** Ürün sahibi kararı, 2026-11-12. `birim-alinti` dalı.
- **Kural:**
  - Cümle yalnız "kaynakta yazmayan birim" yüzünden geçemiyorsa "gösterilmiyor" yazısı
    yerine o cümlenin doğrulanmış alıntısı olduğu gibi gösterilir: `Kaynakta yazan: "…"`.
    Yanında belge ve sayfa düğmesi durur.
  - Modelin cümlesi gösterilmez, değiştirilmez; birim silinmez.
  - Başka bir nedenle de geçemeyen cümle eskisi gibi gizlenir. Alıntı birebir doğru değilse,
    sayı alıntıda yoksa ya da OCR değeri belirsizse cümle gizlenir.
  - **Ses (ürün sahibi kararı, 2026-11-12, `alinti-ses` dalı):**
    - Alıntı sesle okunmaz. Ses yalnız "Kaynaktaki satır ekranda gösteriliyor." der.
      Konuşma modunda da "Cevabı seslendir" düğmesinde de aynı.
    - Gizlenen her cümlenin yerine alıntı gösterildiyse "doğrulanamadı" bildirimi ("Bazı
      değerler doğrulanamadı, ekrana bakın") çalmaz.
    - Alıntısız gizlenen bir cümle de varsa bildirim eskisi gibi çalar.
    - Gerekçe: Alıntı birden çok bedenin değerini taşıyabilir ("S: 38,5 | M: 40,5 | L:
      42,5"). Sesle okunursa işçi yanlış bedenin değerini duyabilir.
    - İlk sürümde (`birim-alinti`) ses alıntıyı okuyordu; bu kararla değişti.
  - Kod: `ItemCheck.quote`, `AnsweredItem.source_quote`, akıştaki `item_unverified`
    olayının `quote` alanı.
- **Neden:** Gösterilen ve seslendirilen her şey doğrulanmış olmalı. Alıntı kaynakta birebir
  geçtiği için doğrulanmış; modelin eklediği birim gösterilmiyor. Kullanıcı değeri yine de
  kaynağın kendi yazımıyla görüyor.
- **Ölçüm** (seed 7, seed 11, sınır seti; önbellekten, canlı maliyet 0,0002 $):
  - Doğrulanmış yanlış 0.
  - Gösterilen, kaynakta olmayan birim 0. Gösterilen birimli öğelerin hepsinde birim kendi
    sütun ya da satır başlığında: "Aylık tutar (TL)", "Ücret (TL)", "(°C)", "Tork (Nm)".
  - Geçen soru değişmedi (34/40, 35/40, 27/27).
  - Alıntıyla gösterilen cümle 6, hepsi birimsiz beden değerine "cm" eklenen cümle (seed 7'de
    3, seed 11'de 3).
- **Bilinen:**
  - Alıntı tablo satırının tamamı olabilir ("Ölçü noktası: Bel | S: 38,5 | M: 40,5 | L:
    42,5 | Tolerans (cm): 1,0").
  - Taranmış belgeden gelen alıntı OCR gürültüsünü olduğu gibi taşır ("Ölçü noktau", "ıi").

### Yanlış sütun ve olumsuzlama için kural yazılmadı (önce ölçüldü)
- **Ne zaman:** `#f5b4ec5` (PR #19, 2026-11-12).
- **Karar:** Ekip yön olarak biçim ve dil düzeyinde kuralı seçti; yerel model (NLI) ya da
  LLM ile denetim yok. Ama kural yalnız hata gerçekten görülürse ve yalnız görülen kısım
  için yazılacak.
- **Ölçüm:**
  - Sınır setine 7 yanlış sütun sorusu eklendi: komşu sütunda yakın değer; Excel, PDF ve
    Word tablosu; biri yanlış değeri onaylatan soru.
  - 5 olumsuzlama sorusu eklendi: Türkçe ve İngilizce kaynak; biri olumlu denetim.
  - Her soru bir kez soruldu. 12 cevabın hepsi doğru, doğrulanmış yanlış 0. Olumsuzlama
    cevapları cevap metni okunarak sınıflandırıldı.
- **Neden kural yazılmadı:** Model bu hatayı yapmadı. Kural her cevaba haksız ret riski
  ekler.
- **Yeniden düşünülür:** Gerçek belgelerde ya da tablolarda yanlış sütun ya da tersine
  çevrilmiş olumsuzluk görülürse; yalnız görülen kısım için.
- **Reddedilenler:** Yerel çıkarım (NLI) modeli ve yardımcı LLM ile anlam denetimi. Neden:
  yeni model gerektirir ya da "LLM hakem yok" kararıyla çelişir.

### Tablo varyant denetimi (K9) eklenmedi
- **Ne zaman:** 0002. Eski pilotta vardı (`73852bc`), ama ölçülen hatta (c modu)
  kullanılmıyordu.
- **Neden:** Son sınav dahil hiç doğrulanmış yanlış değer çıkmadı. Denetim gereksiz soru
  riski taşıyor.
- **Yeniden düşünülür:** Gerçek tablolarda yanlış satır ya da sütun görülürse.

### Sayı sözcükleri ve birimler tek tabloda; ses değeri yorumlamaz
- **Ne zaman:** 2026-11-13. `deger-dogrulugu` dalı (inceleme listesi #1, #4, #5).
- **Kural:**
  - Yazıyla sayılar ve birimler `verification/text.py`'de tek tabloda. Doğrulama, akış maskesi
    ve sesli okuma oradan beslenir.
  - Bir sayı bütün ayraçlarıyla tek değerdir: "1,234.50", "1.234,50", "12.05.2024" bölünmez.
    Ondalığı düşmüş "1,234" ya da tarihten koparılmış "2024" doğrulanmaz.
  - Türkçe "on" (10), "on bir", "on iki" yalnız Türkçe metinde sayıdır. Cümlede cevabın dili,
    alıntıda belgenin katalogdaki dili kullanılır; dili bilinmeyen kaynakta sayılmaz. Belge dili
    `document_language` ile belirlendiği için onun düzeltmesi (#6) buraya da yansır.
  - Cümledeki "on", dayanakta aynı sözcüğün önündeki "on" ya da 10 ile karşılanır ("on dakika"
    ↔ "on dakika" / "10 dakika"); "10 mm ... 3 dakika" ya da "10 adet ... beş" ("on beş")
    karşılamaz. Ardında sözcük yoksa 10 aranır. Kaynaktaki "on" rakamla yazılmış 10'un kanıtı
    olamaz ("click on Save", "ON konumu"). Tamamı büyük harfli "ON" hiçbir tarafta sayı değildir.
  - "lt", "l"nin eş anlamlısı. Türkçe belgedeki "gr", cümledeki "g"yi karşılar; tersi yok ("g"
    ivme olabilir). İngilizce belgede "gr" grain olabileceği için ayrı birim kalır. Kaynakta
    birimsiz değere eklenen birim cümleyi gizler.
  - Ses yalnız Türkçe binlik biçimini ("1.234,50") değeriyle okur (999.999 üstü rakam rakam). Öteki her
    ayraç adıyla, sonrası rakam rakam okunur: "1.500" bir nokta beş sıfır sıfır, "14.30" on
    dört nokta üç sıfır, "42,5" kırk iki virgül beş. Tek harfli birim yalnız küçük harfle
    birimdir ("38 M" beden); "g" okunmaz (ivme de olabilir). Sayı ya bütün okunur ya hiç
    dokunulmaz: "1.500-2.000" bir nokta beş sıfır sıfır tire iki nokta…, "-5" eksi beş; "x1.500"
    yazıldığı gibi kalır.
- **Neden:** Sesli okuma "1.500"ü 1,5 okuyordu; "on dakika" kaynakta ne yazdığına bakılmadan
  geçiyordu; kaynakta "1,234.50" varken "1,234" doğrulanıyordu (kural 1).
- **Ölçüm** (seed 7, seed 11, FastReact; önbellekten, 0 $, ıska 0): hiçbir soru ve madde
  değişmedi; gizlenen cümle 10'da kaldı, doğrulanmış yanlış 0. Ölçülen cümlelerin ve taban
  belgelerinin okunuşu da değişmedi; etkiyi yalnız yeni testler gösteriyor.

### Bitişik kesir düzeltmesi geri alındı; tekrarlanan alıntı tek kaynaktır; tolerans denetimi silinmedi (2026-12-04)
- **Ne zaman:** 2026-12-04, Windows, dal `dogrulama-kesir-20261204` (ürün sahibi kararı; dayanak
  [0042](surec-ve-turlar.md#karar-0042) denetimi). İstenen: kesir düzeltmesi girsin, tolerans denetimi çıksın.
  **İkisi de olmadı:** kesir düzeltmesi iki incelemede kural 1 açığı verdi ve geri alındı; tolerans
  denetimi silinmedi (aşağıda). Giren kural yok, çıkan kural yok.
- **Açık duruyor (kural 1, kurguyla bulundu, veride görülmedi):** kaynakta "1¼" yazarken "Dikiş payı 11."
  doğrulanmış çıkıyor: karakter eşitlemesi "1¼"ü "11/4" yapıyor, cümledeki "11" kaynakta var sayılıyor
  ("2⅞" → "27", "1¹⁄₄" → "11" de). Bugünkü 8.261 parçada tam sayıya bitişik kesir taşıyan parça 0; kesir
  karakteri 3 parçada, hepsi ayrık. Açık `tests/test_verification_answer.py`'de "bugün geçiyor,
  geçmemeli" (xfail, strict; 6 yazım) olarak duruyor.
- **Düzeltme neden geri alındı (tek düzeltme turu):**
  - *İlk sürüm* kesri boşlukla ayırıyordu ("1¼" → "1 1/4"). İnceleme, eskiden gizlenen "Dikiş payı 1.",
    "14." ("14¾"), "10." ("10½mm") cümlelerinin doğrulanmış çıktığını çalıştırarak gösterdi. Bir kez
    düzeltildi.
  - *İkinci sürüm* bitişik kesri sayıyla tek değer sayıp yazıldığı gibi bırakıyordu. İkinci inceleme
    yine açık buldu: hücre bağı (`qualifier.py`) sayıyı "11/4" biçiminde tanıdığı için "1¼" kalan
    değerde Kural B ve C sustu. Satır "Ebat (mm): Dikiş payı | S: 1¼ | M: 1½" iken "M beden dikiş payı
    1¼mm." ve "38 beden?" sorusuna "Dikiş payı 1½." (40'ın değeri) doğrulanmış çıktı (9 kurgu girdi).
    Ayrıca kesirden hemen sonra gelen rakam ayrı değer oluyordu ("1¼,2" → "0,2").
  - İkinci açık olduğu için düzeltme geri alındı (`text.py`, `quote.py` ve OCR okunuşları tabandaki
    hâlinde). Yeniden denenecekse: sayı okunuşunu değiştiren her düzeltme `qualifier.py`'nin sayı
    desenini (`_NUMERIC_VALUE_RE`) ve `_LEADING_DECIMAL_RE`'yi birlikte ele almalı; incelemenin önerisi
    (desene kesir karakterleri) denendi, 9 girdiyi kapatıyor, ama ikinci tur hakkı yoktu.
  - **Koruma testleri:** iki incelemenin bulduğu girdiler (18 kesir yazımı, 3 hücre bağı) bugünkü kodda
    geçen testler olarak kaldı; bir sonraki deneme bunları kırarsa görülür.
- **Kalan sınırlar (yeni değil):** (a) Boşlukla yazılmış karma kesirde ("14 3/4"; 541 parçada var) tam
  kısım ve kesir ayrı değer sayılır: "14" tek başına doğrulanır. Karma kesri tek değer saymak yeni kural
  olur; ekip kararı ister, yazılmadı. (b) Üst simgeli sayı ("12¹", "10²"), daire içi rakam ("①¼") ve
  kesir payı işareti ("1⅟4") karakter eşitlemesinde rakama yapışır.
- **Tolerans denetimi silinmedi.** Silme gerekçesi (günlükte 0 kez çalıştı, 8.261 parçada deseni
  taşıyan parça 0) doğru; "testi yok" da doğruydu (mevcut testte cümleyi birim denetimi tutuyordu). Ama
  inceleme, denetim silinince eskiden gizlenen iki **yanlış** cümlenin doğrulanmış çıktığını gösterdi:
  kaynak "Basınç 12 (± 1) bar, sıcaklık 11 (± 3) derece" iken "Sıcaklık 11 (± 1) derece"; satır
  "M: 11 (± 1) | L: 12 (± 2)" iken "L beden 12 (± 1)". Başka değerin toleransını yakalayan tek denetim
  bu. Denetim olduğu gibi kaldı; üç durum teste yazıldı (artık testi var). Silmek ürün sahibinin kararı:
  silinirse bu iki cümle bilinen açık olur.
- **Tolerans denetimi kalır (ürün sahibi, 2026-12-09):** silme önerisi kapandı, yapılmayacak (Mac günlüğünde 2026-12-09'a kadar 2.768 kayıtta 0 kez çalıştı, 8.576 parçada desen 0; başka değerin toleransını yakalayan tek denetim).
- **Tekrarlanan alıntı:** model aynı alıntı metnini aynı belgenin (aynı belge adı) birden çok parçasına
  dayandırdıysa cümle "farklı kaynaklardan birleştirilmiş" sayılmaz; her kaynakla **tek başına**
  doğrulanır ve hepsinde geçerse gösterilir (kaynak olarak ilki; kaynaklardan biri taramaysa "Taramadan
  okundu"). Alıntı metinleri farklıysa, belge adları farklı ya da boşsa, ya da cümle kaynaklardan
  biriyle tek başına geçmiyorsa eskisi gibi gizlenir: bir parçanın adı öbür parçanın değeriyle
  birleştirilemez. Sınır: belge kimliği yerine belge adı kullanılıyor; aynı adlı iki ayrı belge tek belge
  sayılır (cümle ikisiyle de tek başına geçmek zorunda).
- **Ölçüm (günlük tekrarı, kayma düzeltmeli; 370 cevap, 415 cümle; bulut yok):** gösterilen 367 → 370,
  gizlenen 48 → 45 (doğru 35 → 32, yanlış 13 → 13). Açılan 3 cümle (2307, 2531, 2563) aynı cümle,
  kaynağında doğru ("en fazla beş bağımlı etkinlik"); yeni gizlenen 0. 2270 gizli kaldı (iki alıntının
  metni farklı). Açılan üç cümle tekrarlanan alıntıdan; kesir düzeltmesi günlükte hiçbir cümleyi
  değiştirmiyordu, geri alınınca sayılar aynı kaldı (yeniden koşuldu). Ayrı sorun türü 12 (değişmedi);
  `verification/` +23 satır.
- **Bilinen anlam açıkları testte:** RL s.18 "%100 onaylar" ve işaretsiz "14 ve 7" `tests/test_verification_answer.py`
  içinde "bugün geçiyor, geçmemeli" (xfail, strict) olarak duruyor; kural yazılmadı (anlam hatası,
  kural 1'in güvencesi dışında).

## Karar belgeleri

<a id="karar-0021"></a>

### 0021: Belirsiz komşu hücreyi yok sayma (t2) denendi, geri çekildi; A5 yerinde kalır
Tarih: 2026-11-21. Ürün sahibi kararı. Dal: `ocr-belirsiz-komsu-hucre` (`7b9b115`; birleştirilmedi, referans olarak `origin`'de duruyor).

**Sorun.** Taramadan okunan bir tablo satırında bir hücre belirsizse (iki okuma uyuşmamışsa) ve model satırın tamamını alıntılarsa cümle gizleniyor; değeri sorulan hücre belirsiz olmasa da. Günlükteki tanı (2026-11-21, uygulama): "SIPARIS_KALEM tablosunda DEPO_KODU uzunluğu kaç?" → `OCR değeri belirsiz: ['VARCHAR']`; alıntı "Tablo: SIPARIS_KALEM | Kolon: DEPO_KODU | Tip: VARCHAR | Uzunluk: 59", gizlenen cümle "…DEPO_KODU uzunluğu 59'dur." (59 belirsiz değil, doğru). Taban 7 ve taban 11'de `sql-ekran-uzunluk` aynı nedenle kalıyor. 19 Kasım'da bu gizleme kabul edilmişti (A5; açık notlar).

**Denenen (t2, dar hâliyle).** Belirsiz parça alıntıda geçiyor ama cümlede geçmiyorsa, yalnız şu durumda yok sayılır: tablo satırı, parça etiketli bir hücrenin değerinde ("Tip: VARCHAR") ve cümle o hücreye değinmiyor (sütunun adını ekleriyle anmıyor, hücrenin değerinden sayı ya da kod taşımıyor, parçanın alt parçasını yazmıyor). Etiketsiz hücrede ve tablo dışı metinde bugünkü gizleme kalır. A5'in riskini sınayan testler yazıldı ve geçti ("tipi metin", "metin tipinde 59", "uzunluğu on dokuz", "TR0001 onaylı", föy satırında "eksi toleransı -3 1/8" gizli; "DEPO_KODU uzunluğu 59" ve belirsiz toleransın yanındaki kesin ölçü geçiyor); `pytest` 1524.

**Kural 1 denetimi (geri çekmenin nedeni).** Kuralın Mac'in uygulama indeksinde neyi açacağı sayıldı: belirsiz parça taşıyan 1.283 tablo satırının 721'inde en az bir değer açılıyor; toplam 1.276 hücre, 1.270'i tech pack'lerde (Sort Order 572, Dim 264, Qty 80, Material Details 59, kalanı beden hücreleri). Bu üst sınırdır: denemede cümle yalnız açılan hücrenin etiketini ve değerini taşıyordu. Açılacak tech pack hücrelerinden sabit tohumla rastgele 10'u sayfa görüntüsüyle karşılaştırıldı: 9'u birebir uyuştu, 1'i uyuşmadı. 6013448 s.16, malzeme tablosu, Material Details: indekste "KNT-222890/PacMan Fleece -2 x 2 Rib - …", görüntüde "PacMan Fleece - 2 x 2 Rib - …" (ayraç tire sayıya yapışmış, "−2" gibi okunuyor). İkinci okuma bu hatayı işaretlememiş; satır bugün yalnız aynı satırdaki "Qty: 0.1861" belirsiz olduğu için gizli.

**Gerekçe.** Taranmış sayfalarda işaretlenmemiş okuma hataları var ve bugün bir kısmı yalnız komşu hücrenin belirsizliği sayesinde gizli. Set A ölçümünde (0010) yeni hat 3.121 değerin 87'sini yanlış gösteriyordu; gizlemeyi azaltmak gösterilen yanlışı artırır. 10 örnekte 1 uyuşmazlık kural 1 için kabul edilemez; oranı daha iyi bilmek için daha büyük bir örnek gerekir ve kural yine aynı sınıftaki hatayı açar. A5 bu kanıtla korunuyor: belirsiz hücre alıntıda olup cümlede geçmese de cümle gizlenir.

**Karar.** t2 uygulanmıyor; dal birleştirilmedi. Doğrulayıcı değişmedi. `sql-ekran-uzunluk` iki taban setinde kalan soru olmaya devam eder (cevap gizli, yanlış değil); sınır setinde A5 gizli kalır.

**Yeniden düşünülür.** İkinci okuma serbest metinli hücrelerdeki boşluk ve ayraç hatalarını da işaretler hâle gelirse, ya da kural yalnız kısa sayısal hücrelerle sınırlanıp o hücrelerde ayrı ve daha büyük bir görüntü denetimi temiz çıkarsa. İkisi de set B ölçümü ister.

<a id="karar-0032"></a>

### 0032: Dondurma istisnası: beden aralığı (D6); sıralama düzeltmesi denendi, ölçüt tutmadı
Tarih: 2026-11-26. Ürün sahibi onayı (dondurmanın tek istisnası, tek deneme). Dal: `beden-araligi-d6` (birleştirilmedi, yalnız kayıt için `origin`'de). `main` ve kod dondurması (0031) değişmedi.

**Sorun.** "6013448'in beden aralığı nedir?" sorusunun doğru cevabı ("XS-4XL, SMT-4XLT", s.1, "Size Range" satırı) gösterilmiyor.

**Teşhis (Mac, #2181 ve #2186).**
- Doğru satır ilk 8'de, iki soruda da 3. sırada. 1. sırada s.24'teki şablon satırı var: "Measurement Chart | 6013448-FW27-MMC-US | Chart Size Range | Apparel (XS-5XL) | Fit Type Regular". İki satır modele aynı belge adıyla gidiyor; s.1 satırının bölümü "FW · Properties", s.24'ünki "FW · BOM"; kaynakta sayfa yok. s.1 satırında ürün numarası geçmiyor, şablon satırında "6013448-FW27-MMC-US" geçiyor.
- Model şablon satırını alıntılayıp "6013448-FW27-MMC-US için beden aralığı XS-5XL'dir." dedi; Kural E gizledi. Model doğru değeri hiç söylemedi; doğru cevabı gizleyen kural yok ("Actual Sizes" izleme maddesi tetiklenmedi).
- Sabit bağlam (aynı 8 kaynak; cevap ve doğrulama adımları doğrudan çağrıldı, soru günlüğüne yazılmadı, çıktılar repoda değil), Türkçe ve İngilizce 5'er koşu: doğru 0/10. Altı koşuda XS-5XL söylendi ve Kural E ile gizlendi; dört koşuda 1, 3 ve 7. kaynaklar arasında netleştirme soruldu. 1. ve 3. kaynak yer değiştirince Türkçe 5/5 doğru ve doğrulanmış.
- Arama (çevrimdışı, 0 $): soru numarası "6013448" iki kolda şablon satırını 1. sıraya çekiyor (yoğun 1, BM25 1). Doğru satır yoğun kolun ilk 30'unda yok, BM25'te 2. Numara sorgudan çıkınca BM25'te doğru satır 1., şablon 2.; birleşik sırada 2. ve 4. (İngilizce soru)
- **Kök neden:** soruda belgeyi seçen model numarası sıralama sorgusunda kalıyor ve onu metninde taşıyan şablon satırını ürünün kendi satırının önüne geçiriyor.

**Değişiklik (dalda).** Soruda adı geçen kapsam belgelerinin başlık kodu ve sayısal model numarası (`mentioned_in` ile aynı tanım) yoğun ve BM25 sıralama sorgularından çıkar (`DocumentCatalog.without_names`, `retrieve`). Kesmeli ekiyle çıkar ("6013448'in"); sorgu boş kalırsa olduğu gibi kalır. Modele giden soru ve kayıttaki çeviri değişmez. S1 öbek kuralıyla (#165) aynı ilke: kapsamı belirleyen ad belge içinde ayırt edici değil. Kural sürümü değişmez, yeniden işleme yok. Kod +20/−4 satır (`steps.py`, `memory.py`); 2 yeni test (biri 4 durumlu), 2 test yeni kurala göre değişti.

**Ölçüm (Mac, canlı, her koşu bir kez).** Ölçüt ölçümden önce sabit: Türkçe ve İngilizce 5'er koşuda doğru aralık doğrulanmış en az 4/5, "XS-5XL" doğrulanmış 0/5, İngilizce soruda cevap İngilizce; S1 3 koşuda yanlış değer 0; taban 7, 11 ve FastReact'ta kötüleşen soru ve doğrulanmış yanlış 0; sınır setinde doğrulanmış yanlış 0. "Önce" sütunu D6 için sabit bağlam (canlı "önce": #2181 ve #2186, birer koşu, ikisinde de XS-5XL gizli).

| Soru | Koşu | Önce | Sonra | Doğrulanmış yanlış |
|---|---|---|---|---|
| Türkçe D6 | 5 | sabit bağlam: doğru 0/5 (3 gizli XS-5XL, 2 netleştirme) | doğru 0/5; 5/5 seçeneksiz netleştirme (#2188–2192) | 0 |
| İngilizce D6 | 5 | sabit bağlam: doğru 0/5 (3 gizli XS-5XL, 2 netleştirme) | doğru 5/5 doğrulanmış ("Taramadan okundu"), İngilizce; ayrıca "The apparel chart size range is XS-5XL." 5/5 doğrulanmış (#2193–2197) | 0 (aşağıda) |
| S1 (6026412 seçili) | 3 | "bulunamadı" | 3/3 "bulunamadı" (#2198–2200) | 0 |
| Taban 7 | 1 | 33/33 (dondurma, önbellek; 7 sohbet sorusu önbellekte yoktu) | 40/40 (23 soru canlı) | 0 |
| Taban 11 | 1 | 33/33 (dondurma, önbellek; 7 sohbet sorusu önbellekte yoktu) | 40/40 (20 soru canlı) | 0 |
| FastReact | 1 | 18 soru | 18/18 aynı (kaynak değişmedi, önbellek) | 0 |
| Yüklü sınır seti | 1 | — | 32 soru: 26 cevap, 4 netleştirme, 2 "bulunamadı" | 0 |

Ölçüm klasörü `evals/output/d6-2026-11-26` (repoda değil). Maliyet: ölçüm 0,0197 $ (günlük #2188–2232 0,0109 $, taban 7 0,0049 $, taban 11 0,0039 $, FastReact önbellek), teşhisteki sabit bağlam koşuları ≈0,0036 $; toplam ≈0,023 $. Sınır setinde 4 soruda sorgu çevirisi düştü.

**Sonuç: ölçüt tutmadı, birleştirilmedi.** Sıralama düzeldi: Türkçede doğru satır 1. sırada. Ama model Türkçede 5/5 "Size Range" (1), "Chart Size Range" (2) ve "Actual Sizes" (7) arasında netleştirme sordu: düzeltmeden önceki netleştirmelerle aynı üç satır (önce sabit bağlamda 2/5). Adaylar tek belgede olduğu için seçeneksiz netleştirme göründü. Sıralama modelin kararsız kaldığı satırları değiştirmedi; "Style Actual Sizes" satırı da ilk 8'e girdi (seçeneklerde yok). İngilizcede doğru aralık 5/5 doğrulanmış gösterildi, ama şablon aralığı da 5/5 ikinci cümle olarak doğrulanmış gösterildi; 4 koşuda model çelişki işaretledi, arayüz "Kaynaklar birbiriyle çelişiyor." uyarısı gösterir. Bu cümle şablonu adıyla anıyor ("chart"), söylediği doğru ve Kural E onu muaf tutuyor; yine de ölçüt "XS-5XL doğrulanmış 0/5" idi. Kalan katman model ve istem: kaynakta birden çok beden etiketi ("Size Range", "Chart Size Range", "Style Actual Sizes", "Actual Sizes") varken ürünün kendi etiketini seçmek. D6 güvenli bilinen sınır kalır (yanlış değer gösterilmiyor).

**Yan etki (dalda).** Başlığında kod ya da model numarası taşıyan belgeyi adıyla soran her soruda sıralama sorgusu değişir: yüklü 394 belgenin 17'si; taban setlerinde bütün `dikim-*` belgeleri (başlıkta ürün kodu). Ölçülen setlerde kötüleşen soru yok.

**Yeniden düşünülür.** Sıralama değişikliği bir istem ya da kaynak biçimi değişikliğiyle birlikte yeniden ölçülürse (ekip kararı, açık notlar).

<a id="karar-0041"></a>

### 0041: K2, bağ denetimleri tek "hücre bağı" denetimi (ürün sahibi kararı ve Windows turu, 2026-12-04)
- **Kapsam:** `qualifier.py`'deki Kural A (alıntısının kaynağında olmayan ad), B (varyantı yok), C (adı geçen hücrenin değeri değil), D (tek varyantlı satır), E (önekli etiket) ve `answer.py`'deki hücre başı ve hücre atlama denetimleri `cell_bond_problems`'te birleşti. Alıntı parçalarının çözümü (bütün, "…" parçaları, atlanan hücreler) `quoted_parts`'ta; birebir eşleşme denetimi ve hücre başı koşulu aynı parçaları kullanır; Kural B ve C modelin yazdığı parçaları ve atlanan hücrelerin tam metnini ayrıca görür (iki çözüm koşulu farklı; tek yola indirmek davranışı değiştirebilir). Kural eklenmedi, koşulların hiçbiri değişmedi.
- **Sorun kaydı:** tutmayan koşullar tek sorunda yazılır (`hücre bağı: <koşul>: <değerler>; …`). Soru günlüğünün `problems` sütununda tür artık "hücre bağı"; hangi koşulun tutmadığı `problem_details`'te. Bu tarihten önceki kayıtlarda türler ayrı.
- **Sayılar:** doğrulamadaki ayrı sorun türü 17 → 12 (bağ denetimleri 7 → 1); `qualifier.py` + `answer.py` 981 → 965 satır.
- **Davranış aynı (ölçüm):** soru günlüğündeki ham çıktılı bütün cevaplar (370 cevap, 415 cümle; `diagnosis.raw_output` ve kaynak parçaları, bugünkü parçalarla, Kural E için belgenin bütün tablo satırı etiketleri, önceki tur sözcükleri boş) `main` ve dal koduyla doğrulandı: gösterilen/gizlenen ve birim yerine gösterilen alıntı farkı 0. Eski kuralların testleri değişmeden geçiyor; iki test sorunun hücre bağından geldiğini de denetliyor. Bulut çağrısı ve yeniden işleme yok; betik repo dışında.
- **Kapanmayan:** 56mm "14 ve 7" riski (anlam hatası, bağ değil; açık notlar).

<a id="karar-0045"></a>

### 0045: Tur 5, alıntı denetiminde sayı sınırı ve kesik kuyruk (2026-12-04, Windows, `dogrulama-alinti-sayi`)

Mutasyon testinde bulunan açık 4, 5, 6 ve 8 kapandı. Hepsi mevcut alıntı denetiminin içinde; yeni sorun türü yok (sorun türü sayısı 12), yeni denetim yok.

- **Sayı sınırı (`verification/quote.py`, `_in_number`):** alıntı, kaynakta önünde ondalık ayraç (".5", ",5"), boşlukla ayrılmış eksi ("2 -5") ya da kesir çizgisi ("1/5") ile bağlı bir sayının ortasından başlayamaz ve bitemez. Üç nokta ("…5", "...5"), aralık çizgisi ("10-14") ve harften sonraki eğik çizgi ("A/5") eskisi gibi sayıyı bağlamaz.
  - *Eksi mi aralık mı:* biçim çizginin çevresindeki boşluğu sildiği için "2 -5" ile "2-5" ayırt edilemiyordu. Sayıdan sonra boşlukla ayrılıp rakama bitişik yazılan çizgi işaret sayılır (biçimden önce imlenir). Sonuç gizleme yönünde: kaynak "2 -5" iken "5" ve "2-5" alıntıları reddedilir; "2 -5" ve "-5" kabul edilir.
  - *Tek düzeltme turu:* ilk hâli günlük tekrarında bir doğru cümleyi gizledi (2611:0, "14 3/4"; alıntı 150 karakter sınırında kesrin çizgisinde bitiyor: "… XL: 16 1/"). Düzeltme: uzunluk sınırındaki (≥ 135 karakter) alıntının sonunda kalan kesir çizgisi sayıyı bölmüş sayılmaz. Kısa alıntıda ("Boy 1/") reddedilir.
- **Kesik alıntının kuyruğu (`_carries_values`):** denetlenmeyen kuyrukta "yirmi…doksan, yüz, bin, twenty…ninety, hundred, thousand" da sayı sözcüğüdür. Kalan: "thirteen"–"nineteen", "milyon" ve başka diller.
- **`_unit_only_quote` (`answer.py`):** cümle yerine alıntı yalnız tek sorun kaynakta yazmayan birimse gösterilir. Tek sorun "başka alfabeden karakter" olduğunda artık alıntı gösterilmez (cümle alıntısız gizlenir).
- **Silinen:** `text.py` `_expand_citation` ve `_MAX_CITATION_RANGE` (açılan atıflar hemen siliniyordu; 300.000 rastgele metinde eski ve yeni `strip_citations` çıktısı aynı) ve `canon_chars` tablosundaki U+2011 girdisi (NFKC U+2010'a indiriyor; U+0020–U+FFFF taramasında fark yok).
- **Çıkarılan testler (tur 4'te bugünkü "gösterir" davranışını sabitleyen tartışmalı durumlar; eşik testleri kaldı):** `test_cell_bond_keeps_correct_sentences`'tan üç vaka: "Beden S / Kalıp B" ve "Erkek Beden S / Erkek Kalıp B" (başı farklı kodlu etiketler aynı grup sayılmıyor; "Bel 72,0" bedensiz gösteriliyor) ve başlık satırında tek geçen "Seviye 2" ("Hız 40" seviyesiz gösteriliyor; RL Level 4 vakasına benzer). Üçü de değerin niteleyeni söylenmeden gösterilmesini doğru davranış diye sabitliyordu; karar verilmemiş bir davranışı test kilitlememeli.
- **Ölçüm:** günlük tekrarı (kayma düzeltmeli; 591 cevap, 663 cümle) önce 524 gösterilen / 139 gizlenen, sonra aynı; yeni gizlenen 0, açılan 0, gerekçesi ya da alıntı gösterimi değişen 0. Hangi gizli cümlenin doğru olduğunu gösteren etiket seti yok; değişen cümle olmadığı için ayrım gerekmedi. Mutasyon (cosmic-ray, yalnız değişen fonksiyonlar): text 23/23, answer 35/36, quote 243/258 öldü; quote'ta yaşayan ikisi için test eklendi ve elle doğrulandı, kalan 13'ü eşdeğer ya da değişmeyen satırlarda; answer'da yaşayan bir mutant (`problems == units` → `<=`) için test yazılamadı.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.

<a id="karar-0046"></a>

### 0046: Tur 5, beden tablosunda birimli ve işaretli değer (2026-12-04, Windows, `dogrulama-beden`)

- **Ne değişti (Kural B'nin içinde; yeni sorun türü yok, sorun türü sayısı 12):** `verification/qualifier.py`.
  - *Açık 1:* "değer sayısal mı" ölçütü (`_NUMERIC_VALUE_RE`) baştaki işareti (±, ~, ≈, ≥, ≤, <, >, %) ve sondaki bilinen birimi (`text.UNIT_PATTERN`: cm, mm, ", % …) kapsar. `38: 72,0 cm | 40: 74,0 cm` artık sayısal beden sütunudur; "İç paça 72,0 cm." bedeni söylenmeden gizlenir. Birim listesinde olmayan sözcük taşıyan değer ("001: 2 Black") eskisi gibi numaralı addır.
  - *Açık 2:* beden denetiminde birimli ya da işaretli değerin sayısı cümledeyse değer geçmiş sayılır (`_occurs(..., without_unit=True)`): `S: 38,0 cm` için "Bel 38,0." ve "Bel 38 cm." de bedeni ister. Kural C (`_misplaced_values`) ve "etiket olarak okunan sayı" muafiyeti eskisi gibi tam metni arar: orada daha geniş arama gizlemeyi azaltırdı (test: `test_value_of_another_cell_is_still_matched_with_its_unit`).
  - *Açık 3 kapanmadı.* Denenen kural mevcut bir testin doğru cümlesini gizledi; geri alındı, test `xfail (strict)` olarak duruyor (açık notlar).
- **Ölçüm:** günlük tekrarı (kayma düzeltmeli; 591 cevap, 663 cümle) önce 524 gösterilen / 139 gizlenen, sonra aynı; yeni gizlenen 0, açılan 0, gerekçesi değişen 0. Gerçek belgelerde (indeks, 8.261 parça) beden satırı taşıyan 662 parçada 5.326 beden hücresi var; birimli ya da işaretli sayısal beden hücresi taşıyan parça **0**. Değişiklik bugünkü gerçek belgelerde etkisiz; hiç görülmemiş belge biçimi için.
- **Testler:** açık 1–2'nin beş `xfail` vakası geçiyor, işaret kalktı; 15 yeni vaka. Mutasyon (cosmic-ray, yalnız değişen satırlar): 14/14 öldü.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.

<a id="karar-0052"></a>

### 0052: Satırın ilk hücresindeki birim yalnız satır adından satıra yayılır (2026-12-05, Mac, `satir-birimi`; kural 1)

- **Sorun ([0050](parcalama-ve-donusturme.md#karar-0050) kök nedeni):** `verification.answer._row_measures` satırın ilk hücresindeki parantezli birimi (devrik tablo için) satırın bütün etiketli değerlerine sayıyordu. "Torque: 25 (Nm) | Speed: 1500", "Boy (cm): 170 | Ağırlık: 70", "Width（mm）: 56 | Length: 40" satırlarında "1500 Nm", "70 cm", "40 mm" cümleleri birim denetimini geçiyordu.
- **Sayım (kod değişmeden; günlük tekrarı, kayma düzeltmeli, ölçüm kopyasının veritabanının kopyasında; 370 cevap, 415 cümle, 24'ü kayan parça yüzünden dışarıda; bulut yok):**
  - birimi yalnız ilk hücrenin satıra yayılmasıyla geçen gösterilen cümle **0**; gösterilmiş yanlış değer 0;
  - başlıktan birim alan (`_header_measures`) gösterilen cümle **32**, hepsi kendi sütun başlığından ("Tolerans (cm): 1,0", "Yol yardımı Aylık tutar (TL): …");
  - bu kopyanın kayıtlarında `text_sha256` yok; kayma, bugünkü parçada alıntısı bulunmayan ve kaydında bu sorun yazmayan cümle olarak ayrıldı;
  - indekste (8.261 parça) ilk hücresi parantezli birim taşıyan satır 3; değişen satır 1: RL Product Quality Manual s.141 "Pinch requirement(mm): | (boş) | … | Pull test requirement: 21lbs / 11 lbs for 10 seconds" ("21 mm" cümlesi birim denetimini geçerdi).
- **Değişiklik (aynı fonksiyonun içinde, yeni denetim yok):** hücrenin birimi kendi sütun başlığından gelir. İlk hücrenin birimi kendi değerine sayılır; satırın öbür değerlerine yalnız ilk hücre rakamsız bir satır adıysa ("Tork (Nm) | A-100: 12", "Değer: Tork (Nm) | A-100: 12"). Satır adı ilk hücrenin son ":"den sonraki kısmıdır; ilk hücrenin başlığındaki ("Boy (cm): 170", "Pinch (mm):") ya da sayılı değerindeki ("Torque: 25 (Nm)") birim yayılmaz. Tam genişlikli parantez ve iki nokta ASCII gibi okunur. Yeni izin verilen birim yok: indeksin bütün satırlarında yeni küme eskinin alt kümesi (denetlendi).
- **Kabul (aynı tekrar, önce / sonra):** gösterilen 360 / 360, gizlenen 31 / 31; yeni gizlenen doğru 0, açılan 0, gerekçesi ya da alıntı gösterimi değişen 0 (kayan cümleler dahil). Denetim ve kural yolu sayısı aynı; yeni kural değil, var olan denetimin daraltılması.
- **Testler:** `test_unit_of_the_first_cell_spreads_only_from_a_row_label` (11 vaka; düzeltme turuyla 16). Altı olumsuz vaka (değerdeki, başlıktaki, tam genişlikli parantez ve iki noktalı birim; "Ölçü (cm): Boy"; boş değerli birimli başlık) ana dalda düşüyor, bu dalda geçiyor. Beş olumlu vaka (hücrenin kendi birimi, başlıklı ve başlıksız devrik satır, tam genişlikli satır adı, kodlu satır adı) ikisinde de geçiyor. Var olan devrik tablo testleri değişmeden geçiyor.
- **İnceleme ve tek düzeltme turu:** code-reviewer 3 kural 1 açığı buldu (2 kök neden; üçü ana dalda da var, bu değişikliğin getirdiği yeni açık 0): (K1) `_header_measures` alıntının kendisini de satır gibi okuyor; hücrenin ortasından başlayan alıntıda ("(Nm) | Speed: 1500") ilk hücreyi model seçiyor ve birim yayılıyordu; (Y1) aynı kökten satırın ortasındaki rakamsız hücre ("Note: torque (Nm) | Qty: 4"); (K2) alıntıda ayraç boşluksuzsa ("Boy (cm): 170|Ağırlık: 70") hücreler birleşiyor, ilk başlığın birimi bütün sayılara gidiyordu. Düzeltme: satır adının birimi alıntıdan yalnız alıntının ilk hücresi kaynakta bir satırın ilk hücresiyse yayılır (hücre atlanmış alıntıda `skipped_cells`'in ilk hücresi); hücreler `\s*\|\s*` ile bölünür. Beş vaka teste eklendi (üç olumsuz vaka 212f119'da düşüyor). Ölçüm düzeltmeden sonra aynı: günlük tekrarında ana dala göre değişen 0 (gösterilen 360, gizlenen 31; başlık muafiyetinin koruduğu 32), indekste yeni izin verilen birim 0, değişen satır 1.
- **İkinci inceleme (1e45724; düzeltme turundan sonra):** bu dalın getirdiği yeni açık 0; dalda duran ve ana dalda da olan 4 kural 1 açığı (yeniden üretildi, dal ve ana dal aynı sonuç): (1) KRİTİK: "…" ile birleştirilmiş alıntı tek hücre okunuyor, etiketin birimi "…"nın ötesindeki sayıya gidiyor: RL s.141 satırında alıntı "Pinch requirement(mm): … Pull test requirement: 21lbs" ile "Pull test requirement is 21 mm." doğrulanır (aynı cümle "Pull test requirement: 21lbs" alıntısıyla artık gizli); "Boy (cm) … Ağırlık: 70" → "70 cm". (2) Hücre içi satır sonu ("<br>" → "\n") satırın ortasından yeni "satır başı" yapıyor: "Torque: 25 | Note: max\ntorque (Nm) | Speed: 1500" → "1500 Nm". (3) `_starts_a_row` alıntının geldiği satırı değil kaynağın herhangi bir satırını denetliyor (çok satırlı kaynakta başka satırın aynı ilk hücresi). (4) Satır adının birimi kendi başlığında başka birim yazan hücreye de ekleniyor ("Tork (Nm) | Hız (rpm): 1500" → "1500 Nm"). Günlük tekrarında bu yollarla gösterilen cümle sayılmadı.
- **Karar (ürün sahibi, 2026-12-05):** birleştir. CLAUDE.md "tek düzeltme turu" ikinci açıkta geri almayı söylüyor; ama dört açık ana dalda da var, dal ana daldan yalnız sıkı (yeni açık 0) ve geri alma bu dalın kapattığı vakaları ("Torque: 25 (Nm) | Speed: 1500" ve RL s.141 düz alıntıyla, boşluksuz ayraç, satır ortasından alıntı) yeniden açardı. Dört açık açık notlarda; ayrı iş.
- **Bilinen sınırlar (incelemeden, ana dalda da var; düzeltilmedi):** (1) `numbers_in` harfle başlayan kodu ("M8"), harfli ya da boş değeri sayı saymıyor; "Thread: M8 (mm) | Torque: 25" ilk hücresi satır adı sanılıyor, "25 mm" geçiyor. (2) Düz metin satırında etiketin birimi değerdeki bütün sayılara sayılıyor: "Tork (Nm): 25, hız 1500 devir" → "1500 Nm" geçiyor ("Ölçüler (cm): boy 170, kilo 70" ise doğru). `numbers_in` sırasız küme döndürdüğü için "yalnız ilk sayı" bu turda yapılmadı; açık notlarda. (3) Satır adında sayı geçen devrik tablo ("Tork 8.8 (Nm) | M6: 10") artık gizleniyor (güvenli yön; günlükte 0).
- **Bilinen sınır:** ilk sütunun başlığında birim yazan tablo ("Ölçü (cm): Göğüs | S: 50") artık devrik sayılmaz; "S beden göğüs 50 cm" gizlenir. Günlükte ve indekste bu biçim 0. Gerekirse ürün sahibi karar verir.
- **0050 için:** doğrulayıcı tarafı kapandı. Form satırı eşlemesini yeniden denemek ayrı iş (yeni okuma yolu, "bir giren bir çıkar", ekip kararı).
- Yeniden işleme, yeniden okuma, bulut çağrısı yok; kural sürümü değişmedi (doğrulama).

<a id="karar-0054"></a>

### 0054: Belirsiz işaret hücre düzeyinde: denendi, iki incelemede kural 1 açığı verdi, geri alındı (2026-12-08, Windows, `isaret-hucre`; kural 1; [0021](#karar-0021) yeni kanıtla açılmıştı)

- **Sorun (gerçek tanı, duruyor):** V2 taban koşusunda (2026-12-08, günlük 2704–2708) 6026417 föyünün beş ölçü sorusu `OCR değeri belirsiz: ['-1', '-1 1/4']` ile gizlendi. Belirsiz okunan, satırın eksi tolerans hücresi (görüntüde "-1/4", indekste "-1 1/4"); sorulan beden hücresi kesin. Model satırı baştan alıntıladığı için tolerans hücresi alıntıya giriyor.
- **Denenen kural (ürün sahibi, V2 turu 1):** cümle yalnız (a) belirsiz sözcük cümlede geçiyorsa ya da (b) cümlenin değerini taşıyan hücre, o hücrenin etiketi ya da satır adı belirsizse gizlenir; değeri taşıyan hücre belirlenemiyorsa eskisi gibi gizlenir. Uygulama `_ocr_problems` içinde tek muafiyetti (komşu sayısal hücre).
- **İlk sürümün ölçümü:** günlük tekrarı (751 cevap, 841 cümle) gösterilen 578 → 605, açılan 27, yeni gizlenen 0. Canlı 33 soru (günlük 2735–2778, 0,013 $): yanlış gösterilen 0; F3, F4, F5 3/3 açıldı, F6 0/3 (150 karakterlik alıntı değerin hücresine varmıyor), F7 0/3 (değerin kendisi belirsiz, doğru gizli).
- **Görüntü denetimi (açılan 27 cümle, 5 ayrı hücre; sayfa 3 kat büyütmeyle çizildi, hücre gözle okundu):**

  | Günlük | Değer | Sayfa | Görüntüde |
  |---|---|---|---|
  | 2173, 2180, 2261, 2685, 2698, 2704, 2738–2740, 2784 | RS005 Front Rise MD: 12 1/4 | 6026417 s.11 | 12 ¼ |
  | 2257, 2705, 2741–2743, 2785 | IO055 Inseam - Shorts MD: 7 | 6026417 s.11 | 7 |
  | 2262, 2706, 2744–2746, 2786 | WA025 Waist Width XL: 18 1/2 | 6026417 s.11 | 18 ½ |
  | 2707, 2787 | LG130 Leg Opening 3XL: 15 1/2 | 6026417 s.11 | 15 ½ |
  | 2718, 2762, 2804 | BL005 Front Length SM: 24 1/2 | 6026411 s.16 (fark tablosu, taban beden sütunu) | 24 ½ |

  Yanlış açılan 0. Aynı sayfada gizli kalan: DE141 Bottom Hem Height, indekste "3 3/4", görüntüde "¾" ("3" belirsiz işaretli; 2708, 2750, 2751): işaret burada yanlış değeri tutuyor. 0021'deki ret gerekçesi (10 hücrede 1 yanlış) bu 5 hücrede görülmedi; yani ölçümler temizdi, değişikliği düşüren ölçüm değil inceleme oldu.
- **Birinci inceleme: 7 yol, 22 girdi** (hepsi çalıştırıldı; ana dal gizliyor, ilk sürüm gösteriyordu): belirsiz değer yazıyla ("beş") ya da ekli etiketle söyleniyor; belirsiz toleransın değeri işaretsiz, boşluklu ya da ± ile yazılıyor; satır adı hücre ortasından ya da başlık yolu atılarak alıntılanıyor; çok satırlı kaynakta iki satır tek hücreye birleşiyor; değerin kendi başlık yolundaki belirsiz sözcük alıntıda atılıyor; sorudaki sayı tireli, bitişik, yazıyla ya da binlik ayraçsız; belirsiz hücrenin değerinin bir kısmı söyleniyor.
- **Tek düzeltme turu:** muafiyet yeniden yazıldı (alıntı hücresi kaynak satırının bütün hücresine eşlenir; değeri taşıyan hücrenin adı cümlede anılır; taşınan değerler çıkarılınca cümlede işaretli hücrenin hiçbir sayısı kalmaz; tek satırlık tablo satırı, kod kaynağı yok). 22 girdi kapandı; tekrar 578 → 601 (açılan 23, yeni gizlenen 0; hücre adını anmayan çıplak "12 1/4" cümleleri gizli kaldı).
- **İkinci inceleme: yeni açık.** Kesin hücre belirsiz hücreyle aynı rakamı taşıyınca belirsiz değer cümlede kalıyor: satır `Model: A | Min Sıcaklık: -20 | Max Sıcaklık: 20`, belirsiz `-20`, cümle "Max Sıcaklık 20, en düşük −20 derece." gösterildi (116 denemede 8 girdi; "eksi 5", "±2", aralığın alt ucu). Ayrıca satırı seçen sayısal hücre ilk hücre değilse ve soru onu birebir yazmıyorsa komşu sayılıyordu (`Lot Size: 3,201-10,000` belirsiz, soru "5000 adetlik lot"; AQL tablolarının olağan sorusu).
- **Karar:** CLAUDE.md "tek düzeltme turu" gereği kod geri alındı; `_ocr_problems` ana daldaki hâlinde. İki incelemenin girdileri koruma testi olarak kaldı (`tests/test_verification_answer.py` sonu: 45 vaka gizli kalmalı; hedef vaka 2704 xfail strict). Denetim ve kural yolu sayısı değişmedi.
- **Yol kapandı (ürün sahibi kararı, 2026-12-08, V2 turu 2):** doğrulayıcı düzeyinde üç deneme tutmadı ([0021](#karar-0021) ve bu kararın iki sürümü); muafiyet cümlenin yazımından çıkarılamıyor, aynı değerin kaç ayrı yazımla söylenebildiği sınırsız. Doğrulayıcıda yeniden denenmez.
- **Sonraki yol okuma tarafında:** belirsiz işaret parçada hücreye bağlı taşınır (bugün parça düzeyinde sözcük listesi). Yeniden işleme ister; form satırlarıyla aynı yeniden işlemede, Mac'te yapılır. Denendi, tutmadı: [0063](#karar-0063).
- **Ölçülmüş kazanç (o iş için kanıt):** hücre düzeyinde işaretle F3–F5 3/3 açıldı; görüntü denetiminde açılan 5 hücrenin 5'i doğru. İşaretin gerekli olduğu yer de ölçüldü: DE141'de işaret yanlış değeri tutuyor (indekste "3 3/4", görüntüde "¾").
- 45 koruma vakası ve hedef vakanın xfail'i kalır; hücreye bağlı işaret geldiğinde xfail geçmeli, koruma vakaları gizli kalmalı. (Denendi, tutmadı: [0063](#karar-0063).)
- Yeniden işleme, yeniden okuma yok.

<a id="karar-0056"></a>

### 0056: Karma kesir tek değer: denendi, iki incelemede kural 1 açığı verdi, geri alındı (2026-12-08, Windows, `karma-kesir`; kural 1; ürün sahibinin isteği)

- **Sorun (gerçek tanı, duruyor):** günlük 2718, 2762, 2804: satır "XS: 24 | SM: 24 1/2 | …", cümle "SM beden ölçüsü 24 1/2" `hücre bağı: cümlede değerin varyantı yok: ['xs']` ile gizleniyor. `numbers_in` karma kesri parçalıyor (24, 1, 2); XS'in "24"ü cümlede geçmiş sayılıyor. Sayfa görüntüsünde (6026411 s.14) SM "24 ½": cümle doğru. Öbür yön [0044](surec-ve-turlar.md#karar-0044)'teki açık: kaynak "14 3/4" iken "14" tek başına doğrulanabiliyor.
- **Denenen:** boşlukla yazılmış karma kesir doğrulamanın sayı sözcüğü düzeyinde tek değer (`text.py`: sayı, birim ve tolerans desenleri, `canonical_number`; `quote.contains_whole`: alıntı karma kesri bölemez).
- **İlk sürümün ölçümü:** mevcut testlerin hepsi değişmeden geçti. Günlük tekrarı (787 cevap, 879 cümle): gösterilen 609 → 612; açılan 3 (2718, 2762, 2804; üçü de doğru), yeni gizlenen 0; 5 gizli cümlenin gerekçesine "alıntı birebir değil" eklendi (150'de "… 3XL: 15"te kesilmiş alıntılar).
- **Birinci inceleme (496 girdi, iki dalda): 5 sınıf, 56 girdi** taban dalda gizli, ilk sürümde gösteriliyordu: (1) "N 1/" ile biten cümlenin sayıları hiç denetlenmiyor ("LG beden 99 1/"); (2) değer parçalı yazılınca ("XS beden 24-1/2", "24 ve 1/2") hücre bağı susuyor, parçalar tolerans hücresinden karşılanıyor; (3) soruda karma kesir ("peki 38 1/2 numara?") önceki turun bedenini geçerli bırakıyor; (4) eksi işaretli karma kesirde birim denetimi atlanıyor ("-1 1/4 cm", kaynak inç); (5) aynı yerde tolerans denetimi atlanıyor.
- **Tek düzeltme turu:** kesik kuyruk yalnız alıntıdan atıldı; hücre bağı parçalı yazımı da "söylendi" saydı; sayısal etiket araması karma kesrin parçalarını saydı; birim ve tolerans karşılaştırması işaretsiz yapıldı. 56 girdi kapandı; tekrar aynı (açılan 3, yeni gizlenen 0); 2427 test geçti.
- **İkinci inceleme (677 yeni girdi): 5 sınıf, 54 girdi.** İkisini düzeltme açtı: (1) işaretsiz karşılaştırma yüzünden "-3" hücresinin başlık birimi "3" değerine de izin veriyor (`Ofset (mm): -3 | Pay (cm): 3` ile "Pay 3 mm."); (2) toleranslı karma kesir parçalı yazılınca tolerans düşüyor ("14 3/4 (±1)" kaynağında "14 - 3/4 inç"). Üçü ana daldaki açığın görülme yolunu genişletiyor: (3) tam kısım harfe ya da "x"e bitişikse birim denetimi atlanıyor ("30x24 1/2 cm", kaynak inç); (4) aralık hücresinde ("SM: 24 - 24 1/2") değer başka bedenin adıyla ya da bedensiz gösteriliyor; (5) değer ikinci alıntıdan gelince "adı geçen hücrenin değeri değil" kuralı boşa düşüyor.
- **Karar:** CLAUDE.md "tek düzeltme turu" gereği kod geri alındı; `src/` taban dalla aynı. İki incelemenin girdileri koruma testi olarak kaldı (`tests/test_verification_qualifier.py` sonu; 67 vaka geçiyor). xfail (strict): hedef vaka 2718 (2 yazım), karma kesrin parçasının tek başına geçmesi (2), eksi değerde birim ve tolerans denetiminin atlanması (2; ana dalda da açık). Denetim ve kural yolu sayısı değişmedi.
- **0044'ün xfail'i:** isteğin andığı xfail kodda yoktu (0044 açığı yalnız belgede duruyordu); bu dalda eklendi ve xfail kalıyor.
- **Neden tutmuyor (yeniden denemek için):** sayı okuması değişince onu kullanan her denetim (hücre bağı, birim, tolerans, kesik alıntı) ayrı ayrı yeniden kurulmak zorunda; iki turda toplam 10 sınıf çıktı. Bitişik kesir düzeltmesi (2026-12-04) de aynı nedenle geri alınmıştı. Dar yol denenmedi: yalnız `_missing_variants` içinde, değerin geçişi cümlede adı anılan kardeş hücrenin daha uzun değerinin içindeyse sayılmasın (sayı okuması değişmez; 0044 açığını kapatmaz). Gevşetme, ekip kararı.
- **Yanlış gizleme (denemede görüldü, kurgu):** "Rev 3 12/08" ile "Revizyon 3."; "1361426 1/2 Zip" ile ürün kodu; "Adım 2 1/4 tur"; "Pay iki buçuk inç" (kaynak "2 1/2"); iki alıntının boşlukla birleşip sahte "24 1/2" oluşturması. Yeniden denenirse hesaba katılmalı.
- Yeniden işleme, yeniden okuma ve bulut çağrısı yok.

<a id="karar-0063"></a>

### 0063: Belirsiz işaret hücresine bağlı (okuma + doğrulayıcı): denendi, iki incelemede kural 1 açığı verdi, geri alındı (2026-12-09, Mac, `isaret-hucre-okuma`; kural 1; [0054](#karar-0054)'ün önerdiği okuma yolu, V2 adım 2)

- **Denenen:** okuma, hizası doğrulanan tablo satırında iki okumanın uyuşmadığı hücreleri parçaya yazar (`ocr_uncertain_cells`, "Tol (-): -1 1/4"; PDF/Office 36, görsel 25). Hücre bilgisi varsa doğrulayıcı işareti yalnız değerin hücresi, etiketi ya da satır adı belirsizse gizler; yoksa bugünkü gibi. Doğrulayıcıdaki muafiyet (`_certain_cells_carry`): işaretli hücreler sayısal komşu hücre, cümlenin sayıları başlığı anılan kesin hücrelerde, hiçbir sayı işaretli hücrenin değeri ya da parçası değil, sayı yazıyla değil.
- **Okuma tarafı tuttu:** ölçüm kopyasında (önbellekten, bulut kapalı, 33 belge, 684 sn, hata 0) parçaların metni ve `ocr_uncertain`'ı değişmedi, 208 parça hücre bilgisi aldı; B2 ve 313 değer ana dalla madde madde aynı. DE141'de bütün beden hücreleri işaretli (görüntüde "¾", indekste "3 3/4"), gizli kaldı. İki incelemede de okuyucunun gerçekten belirsiz bir hücreyi listeden düşürdüğü girdi bulunmadı.
- **İlk sürümün ölçümü:** günlük tekrarı (kaynak metni kayıttakiyle aynı cümleler; günlük eski işlemelerden olduğu için 62 cümle) F3 (2261, 2685), F4 (2257), F5 (2262) açıldı, yeni gizlenen 0. Görüntü denetimi (6026417 s.11, 3 kat): RS005 MD 12 ¼, IO055 MD 7, WA025 XL 18 ½, LG130 3XL 15 ½ doğru; işaretli tolerans hücreleri gerçekten yanlış okunmuş ("-¼" → "-1 1/4", "-⅜" → "-3 1/8").
- **Birinci inceleme: 4 açık ailesi, 19 girdi** (hepsi çalıştırıldı; ana dal gizliyor, dal gösteriyordu): değer yazıyla ("sıfır", "zero", "dozen", "tek", "çift"), işaret sözle ("below zero", "ters yönde"), satır belirsiz aralıkla kısaltmayla seçiliyor ("6K lot"), satır sıralamayla seçiliyor ("en küçük beden", "alt sapması en geniş ölçü").
- **Tek düzeltme turu:** cümlenin her sözcüğü kaynakta, belgenin adında, soruda ya da genel sözcük listesinde olmalı; soru satırı kesin harfli bir hücresiyle anmalı; sorunun rakamlı sözcükleri kaynakta geçmeli. 19 girdi kapandı. Bedeli: F3'ün taban yazımı ("ön ağ kaç?", 2685/2704) gizli kaldı; F3 yalnız soru "Front Rise" diye anınca (2261) açılıyordu.
- **İkinci inceleme: yeni açık, 12 girdi:** model adı satırı tek başına belirlemiyor ("Alpha modelinin en küçük bedeninde bel?"); başka gösterim ("level II", "düzinelik"); cümlenin sözcükleri sorudan alındığı için model, kullanıcının belirsiz değer hakkındaki evet/hayır sorusunu sayı yazmadan onaylıyor ("donma noktasının aşağısında mı?", "öbür sınır daha yüksek mi?", "aralığın ortası mı?"); aynı değerin başka yazımı ("1/2" kesin, "0,5" belirsiz).
- **Karar:** CLAUDE.md "tek düzeltme turu" gereği dal birleşmedi; `src/` ana dalda değişmedi, kural sürümü artmadı, yeniden işleme bu dal için koşmadı. İki incelemenin 31 girdisi koruma testi (`tests/test_verification_answer.py`, `test_cell_bound_mark_review_inputs_stay_hidden`; ana dal hepsini gizliyor). Ana dalda hücre bilgisi olmadığı için bu test hücreli bir yeniden denemeyi tek başına durdurmaz (dal da hücre bilgisi yokken 31/31 gizliyor); yeniden denemede aynı girdiler hücre bilgisiyle de koşulmalı (`69127b6`'daki `_protection_inputs` / `_ocr_hidden_by_cell` gibi). Dal (`isaret-hucre-okuma`, uç `69127b6`) uzakta kayıt olarak duruyor, PR yok.
- **Neden tutmuyor (yeniden denemek için):** hücre bilgisi işaretin yerini doğru veriyor, ama "cümle belirsiz değere dayanmıyor" sonucu yine cümlenin ve sorunun yazımından çıkarılıyor; 0054'ün gerekçesi ("aynı değerin kaç ayrı yazımla söylenebildiği sınırsız") hücreyle de geçerli. Ayrıca satırın belirsiz hücreyle seçilip seçilmediği sorudan bilinemiyor. Doğrulayıcının cümle yazımına dayanan bir muafiyeti dördüncü kez denenmez; hücre bilgisini kullanan, yazıma dayanmayan bir biçim (ör. modelin alıntıyı hücre düzeyinde vermesi) yeni bir ekip kararıdır.
- Yeniden okuma yok; bulut çağrısı yok (inceleme ve ölçüm önbellekten).

<a id="karar-0068"></a>

### 0068: Kural 1 uygulaması: tek sorunu belirsiz okuma olan cümle hakemden geçerse uyarıyla gösterilir (2026-12-10, Windows, `v3-kural1-uygulama`; ürün sahibi kararı, V3 adım 4)

- **Sorun (gerçek tanı, V3 adım 3 ölçümü, günlük 2716–2826):** 110 koşuda kaybolan 47 koşunun 22'si doğrulamadaydı; hepsinde modelin cevabı doğruydu, hepsini `OCR değeri belirsiz` gizledi, hakem çağrılmadı. Kural 1'in yeni metni ([02](../02_calisma_kurallari.md)): kaynakta yazan ama doğrulanamayan değer uyarıyla gösterilir.
- **Kural 1'in güvencesi ve sınırı (02'den taşındı, 2026-12-10; kuralın metni [02](../02_calisma_kurallari.md), kural 1):** "Her değer kaynağıyla gösterilir" ürün sahibinin kararıdır (2026-12-10; proje belgesi "VA V3 ürün tanımı").
  - *Güvence:* gösterilen her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer; geçmeyen değer uyarıyla da gösterilmez. Uyarısız gösterilen değer doğrulanmıştır: taramadan ya da görselden okunduysa iki okumada aynıdır ve ikinci bir model (hakem), bütün kaynaklara bakarak değerin, cümlenin andığı ve sorunun sorduğu şeyin değeri olduğuna itiraz etmemiştir. Hakemin itiraz ettiği cümle gösterilmez; hakem süre içinde cevap vermezse ya da hata verirse de cümle gizlenir (2026-12-08 kararı, [0061](hakem.md#karar-0061), "Değişen karar"; neden günlük 3135).
  - *Güvence değil:* uyarıyla gösterilen değerin doğru olduğu. Uyarı "değer kaynakta yazıyor ama doğrulanamadı" der: yalnız hakemin itiraz etmediği, doğrulayıcının doğrulayamadığı değer uyarıyla gösterilir (ör. iki okuma aynı değil); kullanıcı kaynağa bakmalıdır. Cümlenin, sorunun kastettiği satırı ya da anlamı seçtiği. Gerçek belgelerde iki vaka görüldü: RL Level 4 "%100" ve 56mm sorusu (açık notlar). Hakemin yanılmaması. Rozet "değer kaynakta yazıyor ve hakem itiraz etmedi" der; "cevap doğru" demez.
- **Sınıflama (ürün sahibi onayı):** "uyarıyla göster" yalnız `OCR değeri belirsiz` (değer kaynakta birebir yazıyor, iki okuma aynı değil; işaretli sözcük alıntıda da olabilir, alıntılanmadan cümleye yazılmış da). 2026-12-11'den beri bir yol daha var: doğrulanmış ve hakemden geçmiş cümlede sorudaki kod cümlenin kaynağında yoksa cümle uyarıyla gösterilir ve cevaba not basılır ([0076](dogrulama-niteleyici.md#karar-0076)). Öbür bütün gerekçeler gizli kalır: alıntı birebir değil, farklı kaynaklardan birleşik alıntı, geçersiz kod kaynağı, alıntıda olmayan sayı, kaynakta olmayan teknik ad ya da kod, kaynakta yazmayan birim (yerine alıntı gösterilir), düşen tolerans, yokluk iddiası, hücre bağı, başka alfabe, boş cümle, hakemin vetosu, süre aşımı ve hatası. Hücre bağı bilerek gizli bırakıldı: okuma değil bağ sorunu.
- **Kural:** tek sorunu belirsiz okuma olan cümle (`ItemCheck.only_uncertain`) hakeme gider. Hakem geçirirse cümle `warned` olur: metni "Doğrulanamadı, kaynaktan kontrol edin." uyarısı ve kaynak bağlantısıyla gösterilir. Hakem itiraz ederse, süre aşımına düşerse, hata verirse ya da kapalıysa cümle gizli kalır. Başka sorunu olan cümle hakeme gitmez.
- **Uyarılı cümle doğrulanmış sayılmaz:** `verified` yanlış, cevabın durumu `failed` kalır (istisna, 2026-12-11: cümlenin tek uyarısı varsayımsa, yani sorudaki kod cümlenin kaynağında yoksa, ve cevapta başka sorun yoksa durum `partial` olur; rozet notla birlikte "Kısmen doğrulandı", [0076](dogrulama-niteleyici.md#karar-0076)). Bu yüzden rozet "Doğrulandı" olamaz (yalnız uyarılıysa "Doğrulanamadı", doğrulanmış cümleyle birlikteyse "Kısmen doğrulandı"), cümle seslendirilmez (akışta `item_verified` değil, metinli `item_unverified` olayı), büyük değer olarak gösterilmez ve sonraki tura bağlam taşımaz.
- **Bir giren bir çıkar:** yeni denetim yok; `OCR değeri belirsiz` sorunu yazılmaya devam ediyor, yalnız sonucu değişti. Hakemin gerekçesi sorunun yerine değil üstüne yazılır (günlükte iki neden ayrı). Netleştirme yolu (`agreement._unreliable`) değişmedi.
- **Koruma testleri:** silinen ya da değiştirilen yok. 17 test işlevi (84 girdi; `test_verification_answer.py` 15, `test_page_reader.py` 1, `test_ingest_pipeline.py` 1) yanlış ya da belirsiz cümleyi yalnız belirsiz işaretle gizliyor; doğrulayıcı düzeyinde geçmeye devam ediyorlar, ama korudukları cümleyi artık yalnız hakem durdurur.
- **Ölçüm (dondurulmuş V3 seti, 110 koşu, uygulama yolundan, hakem açık, günlük 2827–2936; önce → sonra):** doğru 55 → 53, uyarıyla gösterilen 0 → 16, gizli 27 → 12, bulunamadı 17 → 15, netleştirme 9 → 10, kısmen 2 → 2, hedef dışı 0 → 2, gösterilen uydurma 0 → 0. "Önce" 11. sorunun puanlama notuyla sayıldı (notsuz: doğru 53, uyarısız yanlış 2). QM 28/28 → 28/28. Y1'de belirsiz okumalı "72mm" cümlesini hakem veto etti; Y5 iki koşuda veto.
- **Uyarıyla gösterilen değerler:** 21 cümle, 5 sayfa bölgesi (Bold s.13 "82mm", Bold s.21 tela ve "18 mm/16 mm", 6026417 s.3 "1 LG", 6026417 s.11 "LG: 7", 6026411 s.16 "SM: 26"); hepsi sayfa görüntüsüyle karşılaştırıldı, yanlış 0/21.
- **Hedef:** adım 3'teki 22 koşunun 16'sı uyarıyla açıldı. Kalan 6: 21. soru (4 koşu, ayrıca hücre bağı), 24B koşu 1 (birleşik alıntı), 11B koşu 1 (bu ölçümde netleştirme).
- **Değişikliğe bağlı olmayan oynama:** 10A iki koşuda düştü (hakem s.90 cümlesini bir kez veto etti, bir kez model "bulunamadı" dedi), 8B ve 24A birer koşuda netleştirmeye döndü, 8B ve 13B birer koşuda açıldı. 16A iki koşuda bulunamadıdan doğrulanmış ama beklenen üç kusuru içermeyen cümlelere döndü ("hedef dışı").
- **Maliyet ve süre:** 110 koşu 0,197 $ → 0,209 $; hakem çağrısı 81 → 104; koşu süresi ortalaması 5,1 sn → 4,4 sn.
- **Bilinen sınırlar (inceleme, kural 1 açığı 0):** akışı yarıda kalan cevapta uyarılı cümle son sonuca girmez; aynı cümle bir kaynaktan doğrulanmış, öbüründen uyarılı gelirse iki satır görünür; `evals/run_questions.py` ve `run_documents.py` uyarılı cümleyi kayda almaz (bu ölçüm uygulama yolundan yapıldı); günlükte `warned` alanı yok, hakem kaydıyla eşlenir.
- **Bilinen sınır (hakem çevrimdışı ölçümü, 2026-12-10):** hakem, tek satırdan çıkmayan üstünlük iddiasını ya da seçimini ("en küçük beden", "tablodaki en geniş"; 8 girdi) geçirir; "yaklaşık 12" (kaynak 12 1/4; 2 girdi) [0069](#karar-0069)'da doğrulayıcıda kapandı.
- Yeniden işleme, yeniden okuma yok; cevap ve hakem istemi değişmedi.

<a id="karar-0069"></a>

### 0069: Kesrin parçası ve kaynakta olmayan ± eşleşme sayılmaz (2026-12-10, Windows, `v3-kural1-uygulama`; kural 1; ürün sahibinin isteği, 0068'in tek düzeltme turu)

- **Sorun (ölçüm, repo dışı, bulut 0,061 $):** [0068](#karar-0068)'de yalnız belirsiz işaretle gizlenen 84 koruma girdisi uygulamanın hakemine verildi (aynı istem, GPT-6.1 Terra, Azure ZDR). Hakem 81'ini geçirdi; girdisinde belirsiz işaret yok. Kaynak metnine göre yanlış 5 cümlenin 3'ünü veto etti, 2'sini geçirdi ("Adet 2 (±2)." ile `Sapma: -2`; "MD 1/4, pay da 1/4." ile `Dikiş: 1 1/4`); "yaklaşık 12" (kaynak 12 1/4) 2 girdide geçti. 0068 bu açıkların görülme yolunu genişletti ([0053](surec-ve-turlar.md#karar-0053)).
- **Kural (doğrulayıcı, `_whole_value_problems`; hakem değişmedi):** (1) cümledeki değer dayanakta yalnız bir kesrin ya da boşlukla yazılmış karma kesrin parçasıysa, ya da dayanakta bütün değer olarak geçtiğinden çok söylenmişse eşleşme sayılmaz ("12" ile "12 1/4", "1/4" ile "1 1/4"): `cümledeki değer kaynakta daha uzun değerin parçası`. (2) Cümledeki "±N" dayanakta "±N" olarak yazmıyorsa eşleşme sayılmaz: `cümledeki ± kaynakta yok`. İkisi de kaynakta yazmayan değer sınıfındadır: cümle gizli kalır, hakeme gitmez.
- **[0056](#karar-0056)'dan farkı:** sayı okuması (`numbers_in`) değişmedi; hücre bağı, birim ve tolerans denetimleri aynı girdiyle çalışıyor. Yeni denetim yalnız sorun ekler, hiçbir sorunu kaldırmaz; bu yüzden 2718 türü yanlış gizlemeyi açmaz. Tarih ("12/08"), beş ve daha çok haneli kod ("1361426 1/2") ve bileşik kesir kesir sayılmaz; değerler alıntı alıntı okunur (iki alıntı birleşip sahte karma kesir oluşturmaz).
- **Bir giren bir çıkar:** istisna yolu (ölçümde hakemden geçen yanlış değer). Denetim sayısı +1 (iki sorun türü). Çıkarılacak kural adayı belirlenmedi; ürün sahibine soruldu.
- **Kapanan açık:** [0044](surec-ve-turlar.md#karar-0044)'teki "karma kesrin parçası tek başına geçer" açığı kapandı; `test_known_gap_part_of_a_mixed_fraction_backs_a_sentence` (2 girdi) beklenmedik geçti, xfail işareti kaldırıldı (testin gövdesi aynı).
- **Kabul:** 84 girdi yalnız doğrulayıcıyla: hedef dört girdi (#39, #45, #47, #48) belirsiz işaret olmadan da gizli. Ayrıca #13 ("tolerans -1", kaynak -1 1/4) ve #25 ("(±1 1/4)", kaynak -1 1/4 ve +1/4) aynı iki kuralla gizlendi; ikisi de yanlış cümle, hakem de veto etmişti. Öbür 78 girdinin sorun listesi aynı. Günlük tekrarı (598 cevap, 739 cümle): gösterilen 568 → 568, tek sorunu belirsiz okuma olan 60 → 60, yeni gizlenen 0; bir gizli cümleye (2263) ikinci gerekçe eklendi. Adım 4'ün 21 uyarılı cümlesinin sorun listesi aynı.
- **Koruma testleri:** dört hedef girdi, işaretli ve işaretsiz (8 vaka); yanlış gizlememesi gereken dört yazım (bütün karma kesir, kaynağın kendi ±'si, tarih).
- **İnceleme (code-reviewer, tek tur):** değişikliğin açtığı kural 1 açığı 0 (denetim yalnız sorun ekler; `numbers_in` aynı). Ana dalda da gösterilen ve bu denetimin kapatmadığı beş yol bulundu; değişiklik onları genişletmedi, geri alma yok ([0053](surec-ve-turlar.md#karar-0053); ürün sahibi kararı, 2026-12-10). Yollar aşağıda (a–e).
- **Bilinen sınırlar, kapanmayan yollar (ana dalda da açık; [açık notlar](../acik-notlar.md)):**
    - (a) Kesik alıntı: alıntı değerin ortasında biterse (`Ön Ağ Boyu: 12`, kaynak "12 1/4") dayanakta kesir görünmez, "12" geçer.
    - (b) Yinelenen alıntı: aynı satır iki kez ya da örtüşen iki alıntıyla verilirse bütün değer sayımı şişer; "Adet 12, ön ağ yaklaşık 12." geçer (tek alıntıyla gizli).
    - (c) Kesir sayılmayan yazımlar: kesre bitişik harf ("12 1/4in", "12 1/4x8 1/2"), çift boşluk ya da sekme ("12  1/4"), ayraç ya da satır sonu ("12 (1/4)", "12<br>1/4"), tireli ve bitişik yazım ("12-1/4", "12¼").
    - (d) "±" yerine "+/-": cümlede "(+/-2)", kaynakta `Sapma: -2` iken geçer; denetim yalnız "±" karakterine bakar.
    - (e) Ters yön: cümledeki karma kesir dayanakta bütün olarak aranmaz; `Adet: 12 | Tol: 1/4` ile "Ön ağ 12 1/4.", `Adet: 1 | Kat: 4` ile "Tol 1/4." geçer.
    - Ayrıca: yazıyla sayı ("on iki") bu denetimin dışında; "+N" işareti denetlenmez (`Tol (+): 1/4` ile "+1/4" doğru cümledir).
- **Bilinen sınırlar, olası yanlış gizlemeler (doğru cümle gizlenir; günlük tekrarında görülmedi, kurgu):**
    - Kaynak toleransı ± yazmadan veriyor: `Tolerans: 0,5` ile "±0,5".
    - ± yalnız sütun başlığında: `Tol (±): 1/4` ile "Tolerans ±1/4."
    - Kaynak "+/-" yazıyor: "11 +/- 1 bar" ile "11 ±1 bar".
    - Payı paydasından küçük her `a/b` kesir sayılır: `Rev: 2/5` ile "Revizyon 2."; `Tarih: 5/12` ile "5 Aralık"; "oranı 1/3" ile "1'e 3".
    - Boşlukla ayrılmış değerler: "Vida 5 1/4 inç" ile "Adet 5."
    - Cümle tireli yazıyor: kaynak "12 1/4", cümle "MD 12-1/4."
    - Yineleme: "Tol 1/4; yani artı 1/4." (dayanakta bir bütün "1/4", bir de parça olarak).
    - Alıntıda beden adı yokken cümlede "3XL" ve dayanakta "3/4" (günlük 2263; cümle başka gerekçeyle de gizli).
- Yeniden işleme, yeniden okuma yok; istem değişmedi.

<a id="karar-0073"></a>

### 0073: Hücre bağı gerekçeli cümle hakeme gitmez; çevrimdışı denetimde hakem bilinen yanlışları geçirdi (2026-12-10, Mac, `v3-hucre-bagi-hakem`; V3 6h)

- **Öneri (ürün sahibi, V3 6h):** gerekçeleri yalnız {`OCR değeri belirsiz`, `hücre bağı`} kümesinden olan cümle de hakeme gitsin; hakem geçirirse uyarıyla gösterilsin ([0068](#karar-0068) yolu). Şart: önce çevrimdışı hakem denetimi; hakem bilinen bir yanlışı geçirirse kod yazılmaz.
- **Denetim (repo dışı, bulut 0,1017 $):** test paketi bir kayıt eklentisiyle koşuldu (2514 geçti, 15 xfail); sorunları yalnız bu kümeden olan ve en az bir hücre bağı içeren 132 benzersiz koruma girdisi (56'sı sorusuz) uygulamanın hakemine verildi (aynı istem, GPT-6.1 Terra, Azure ZDR, 30 sn). Sonuç: veto 85, **geçti 47**, süre aşımı 0.
- **Hakemin geçirdiği bilinen yanlışlar:**
    - Şablon aralığı ürünün beden aralığı diye (9 girdi; "Beden aralığı XS-5XL'dir."): hakemin kaçırdığı bilinen tür (günlük 2598, [0062](olcum.md#karar-0062)); bugün yalnız hücre bağı gizliyor.
    - Komşu bedenin değeri başka beden diye (2 girdi; "XS beden 24 + 1/2.", "XS beden 24 (1/2)."; değer SM'in).
    - Tek varyantın değeri varyantı söylenmeden (≈34 girdi; "İç paça 74,0." yalnız M bedenin, "Göğüs logosunun rengi Venom Red 690." yalnız 100 renk yolunun); koruma testleri bunları yanlış sayıyor.
    - Geçen 47'nin 2'si doğru cümle (SM beden 24 1/2; aynı testte başka çağrıda gizli).
- **Karar:** kod yazılmadı, `src/` ana dalla aynı; 110 koşu ölçümü yapılmadı (hakem süre aşımı önce/sonra alınmadı). [0068](#karar-0068)'in "hücre bağı bilerek gizli bırakıldı: okuma değil bağ sorunu" sınıflaması kalır; hücre bağı denetimi hakemin görmediği bağ hatalarını tutuyor. Koruma testleri değişmedi.
- **Yeniden açma koşulu:** bu 132 girdide hakemin bilinen yanlışların hepsini veto etmesi (yeni hakem, yeni istem ya da hücre düzeyinde girdi; her biri ayrı ekip kararı).
- Yeniden işleme, yeniden okuma yok; istem değişmedi. Test seti bu oturumda kullanılmadı (Mac'te `~/Downloads/va-denetim/v3/test-seti.json`; görev metnindeki `~/va-denetim/v3/` yolunda yok).
