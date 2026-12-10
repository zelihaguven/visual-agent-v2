# Kararlar: Arama

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Arama

### Reranker kullanılmıyor (eklendi, sonra çıkarıldı)
- **Ne zaman:** Eski pilotta ilk sürümle eklendi (bge-reranker-v2-m3, `d36b304`, 2026-10-10).
  Varsayılanda kapatıldı (`f130ac4`, 2026-10-27). Bu repo reranker olmadan başladı
  (0001, `#a32170c`).
- **Neden:** Ölçüm, 36 soru (`b4/asama4_matris_2026-10-27.md`):

  | Yapılandırma | hit@1 | hit@5 | Toplam p50 |
  | --- | --- | --- | --- |
  | Rerank yok | 0,72 | 0,89 | 227 ms |
  | + bge-reranker-v2-m3 int8 | 0,72 | 0,86 | 5,56 sn |
  | + qwen3-reranker-8b (bulut) | 0,72 | 0,94 | 611 ms |

  - 2026-11-03 ölçümü (158–160 soru, onaysız set, `b4/ozet_dondurulan_aday_2026-11-03.md`
    §2; qwen3-reranker-8b) iki yönlü:
    - Qwen3-8B + BM25 yolunda hit@1 0,74'ten 0,80'e çıktı.
    - Üçlü füzyonda 0,81'den 0,83'e çıktı.
    - Yalnız en güçlü aday listede (üçlü füzyon + çevrilmiş BM25) hit@1 0,86'dan 0,83'e
      düştü, hit@5 0,98'den 0,99'a çıktı.
    - `b4/README.md`: "reranker üç yolda da kazandırıyor".
  - Bu üç yol da Qwen3-8B kolunu içeriyor. **Bu reponun yapılandırmasında (bge-m3 +
    çevrilmiş BM25) reranker hiç ölçülmedi.** Kapalı kalmasının dayanağı 36 soruluk ölçüm
    ve gecikme.
  - Reranker skoru "bulunamadı" eşiği olarak da kullanılamadı: 18 soruda cevapsız ve
    cevaplı soruların skorları örtüştü (`docs/PILOT-RAPORU.md` §5.4).
- **Yeniden düşünülür:**
  - "Bulunamadı" kararı için bir skor eşiği gerekirse. Eski pilot bunu açık bıraktı,
    hiç ölçülmedi (kaynakta yazılı koşul).
  - Gerçek belgelerde doğru parça ilk 8'e giremiyorsa (hit@8 düşükse). Bu koşul kaynakta
    yok, kaydı yazanın önerisi.
- **Onay:** Yeni bileşen ve yeni model olduğu için ekip onayı gerekir.

### Yoğun vektör: yerel bge-m3, CPU
- **Ne zaman:** Eski pilotta ilk günden. Bu repoda 0001, `#a32170c`.
- **Neden:**
  - 9 embedding karşılaştırıldı (eski pilot, `b4/asama4_embedding`, 36 soru, 2026-10-27).
    Qwen3-8B (bulut) hit@1 0,78 verdi; bge-m3 + BM25 0,72 / 227 ms.
  - Qwen3-8B "reddedildi" diye yazılı bir karar yok:
    - `3d69fc2` (2026-11-03) Qwen3-8B'li üçlü füzyonu "dondurulan aday" yaptı, ama "hatta
      bağlanmadı". Aynı gün 20 çağrılık gecikme ölçümünde Qwen embed p95 23,9 sn çıktı
      (sağlayıcı kuyruğu).
    - `25df029`: "onaysız set, karar değil".
  - Yerel bge-m3 ile kalınmasının yazılı gerekçesi bu gecikme ve yukarıdaki maddeler.
  - bge-m3 çok dilli: Türkçe soru İngilizce belgede aranabiliyor.
  - Tek süreçte arama ve indeksleme aynı modeli bir kez yükler (0003).
  - Mac'te MPS hep 1,0 benzerlik verdi; o yüzden CPU'ya sabitlendi (eski pilot
    `PILOT-RAPORU` §6.1).
- **Yeniden düşünülür:** Yerel vektörleme gerçek belge hacminde kabul edilemez kalırsa.
  Bu bilgisayarda parça başına ~0,9 sn (açık notlar). Model değişikliği bütün indeksin
  yeniden kurulması demek.

### Seyrek kol: BM25 (bge-m3'ün sözcük ağırlıkları yerine)
- **Ne zaman:** Eski pilot `f130ac4` (2026-10-27). Bu repoda `#a32170c`.
- **Neden:** Rerank'sız hit@1 0,44'ten 0,72'ye çıktı (36 soru).
- **Yeniden düşünülür:** Koşul yazılmamış.

### Birleştirme: istemci tarafında, belirli sırayla RRF
- **Ne zaman:** Eski pilot `5f35276`. Bu repoda `#a32170c` (`retrieval/fusion.py`).
- **Neden:**
  - Qdrant'ın kendi RRF'i ile istemci RRF'i 39 sorunun yalnız 4'ünde aynı sırayı verdi.
  - İstemci tarafında gömülü ve sunucu kipi 39/39 aynı sırayı verdi; sonuç her koşuda aynı.
  - Eşitlikte önce dense skoru, sonra parça kimliği karar verir.
- **Bilinmeyen:** `_RRF_K = 2`, kol başına 30 aday ve birleşik 20 aday değerlerinin
  nedeni bilinmiyor.

### BM25 sorgusu belge diline çevrilir
- **Ne zaman:** Eski pilotta eklendi (2026-11-03) ve hatta bağlandı (2026-11-06). Bu repoda
  `generation/translate.py`; süre sınırı 2,5 sn (`settings.py`,
  `DEFAULT_TRANSLATION_LIMIT_SECONDS`, `VA_TRANSLATION_LIMIT_SECONDS`; 18 Kasım'a kadar 1,2 sn,
  3 Aralık'a kadar 1,5 sn).
- **Neden:**
  - Eski pilot (`adim2/hat_rapor_2026-11-06.md`, Ek): yanlış ret 25'ten 11'e düştü.
    - Ölçüm onaylı 199 sorunun cevaplı 160'ında yapıldı (kural çıkışları hariç), 245
      sorunun tamamında değil.
    - Karşılaştırılan iki hat ("varsayılan yol" ve "ikili yol") yalnız çeviriyle
      ayrılmıyor. Farkın tamamı çeviriye bağlanamaz (`docs/MIMARI.md` A4.13).
  - Çeviri modeli Gemma 4. Yardımcı model sağlayıcı sırası Parasail, Venice, NextBit
    (`settings.py`, `helper_providers`; 18 Kasım'a kadar NextBit). Eski pilotta NextBit
    üzerinde p95 1,04 sn, %2'si 1,2 sn sınırını aşıyordu.
    Aynı model (ayar: `VA_HELPER_MODEL` / `VA_HELPER_PROVIDERS`; eski adı
    `VA_TRANSLATION_*`) takip sorusunu tamamlama ve niyet sınıflandırmasını da yapar.
    Gemma 3 ile DeepInfra'da %96'sı aşıyordu
    (`b4/asama4_ceviri_karsilastirma_2026-11-05`).
  - Yoğun arama özgün soruyla yapılır. Çeviri yalnız soru dili belge dilinden farklıysa
    çalışır; süreyi aşarsa özgün soruyla aranır.
- **Yeniden düşünülür:** Belgeler ve sorular aynı dilde olursa gereksiz kalır. FastReact
  ölçümünde 18 sorunun birinde sınır aşıldı.

- **Sınır ve sağlayıcı değişikliği (2026-11-18, `b3d4552`):** 1,5 sn sınırı ve sağlayıcı
  sırası bu commit'ten (açık notlar). 21–22 Kasım'da 47 sorunun 1'inde çeviri
  düştü.
- **Çeviri iki sağlayıcıda yarışır (2026-12-04, Windows turu 3; ürün sahibinin seçtiği A seçeneği).**
  Çeviri aynı anda iki istemcide başlar (`ask/clients.py`, `translation_rivals`): ikisi de aynı ZDR
  sağlayıcı listesini kullanır, ilk sıradaki sağlayıcı ayrıdır (Parasail ve Venice; yedekler
  ikisinde de kalır). Hedef dil çevirisi taşıyan ilk cevap alınır (tur 4; önce "ilk dolu cevap"), öbür çağrı iptal edilir (`generation/helpers.py`,
  `_first_answer`); hata veren ya da boş dönen çağrı yarışı bitirmez. Tek ZDR sağlayıcı kalırsa yarış
  yoktur. Niyet ve takip tamamlama değişmedi; süre sınırı 2,5 sn, aynı.
  - **Ölçüm (13 arayüz sorusu, üçer koşu + birer kontrol koşusu; günlük 2769–2872):** çeviri
    düşmesi `main` 4/52 (hepsi "zaman aşımı (2.5 sn)"), yarış 0/52. Çeviri beklemesi medyan
    0,17 → 0,14 sn (kontrol 0,22 → 0,11). 52 kaydın 5.inde Venice cevap verdi. Gösterilen yanlış
    değer yok (anlam vakası 2867: açık notlar).
  - **İlk cümle süresi kısalmadı:** medyan `main` 3,23 sn, yarış 3,62 sn (kontrol 3,57 / 4,02).
    Fark çeviri adımında değil: yerel arama adımı ilk yarış koşusunda 1,25 → 1,78 sn çıktı,
    ardından koşulan `main` kontrolünde de 1,66 sn (makine), kontrol çiftinde fark cevap
    modelinde (1,10 / 1,61 sn). Yarışın bu adımlara dokunan kodu yok, ama "ilk cümle süresi uzamaz"
    ölçütü bu ölçümle gösterilmiş sayılmaz.
  - **Bilinen sınır:** yararı kesinti olmadan gösterilemez; asıl hedef sağlayıcı kesintisidir
    (3 Aralık: 13 sorunun 7'si) ve bu turda kesinti olmadı. İptal edilen çağrının maliyeti günlüğe
    girmez (sağlayıcı yine de ücret alabilir). Kayıtlı maliyet aynı
    (39 soru 0,0112 $ / 0,0112 $). İki sağlayıcı birden kesilirse çeviri bugünkü gibi düşer.
- **Sınır 2,5 sn (ürün sahibi kararı; Mac turu `20261204`, günlükte 2026-12-03 18:46–18:49 UTC).**
  Arayüz turunda 13 sorunun 7'sinde çeviri 1,5 sn'de düştü (`translation_error` hepsinde "zaman aşımı (1.5 sn)"). Düşen
  çevirilerden biri yanlış değere yol açtı: #2598'de BM25 Türkçe "beden aralığı" ile aradı,
  "Size Range" satırı (s.1) ilk 8'e girmedi, Kural E uygulanmadı ve şablon aralığı "XS-5XL"
  kısmen doğrulanmış gösterildi (aynı sorgu İngilizce "size range" ile s.1'i 3. sıraya
  getiriyor; Kural E ayrıca #201 ile düzeltildi). Sınır yalnız çeviri beklemesini uzatır
  (yardımcı model yavaşsa ilk cevap en çok ≈1 sn gecikir); niyet adımı ve öbür süreler
  değişmez. **2,5 sn'nin o turu kurtaracağı gösterilmedi:** düşen 7 soruda yardımcı model
  (`helper_providers` boş) ne niyete ne çeviriye cevap verdi, 6'sında niyet adımı da kendi
  1,5 sn sınırında düştü ve aynı dakikalarda cevap sağlayıcıları da takıldı ("ilk token
  süresinde gelmedi", `ReadTimeout`); çevirinin tuttuğu 6 soruda arama en çok 0,33 sn bekledi.
  Tablo dar sınırdan çok o dakikalardaki sağlayıcı kesintisine benziyor. Ölçülmedi: düşme payına
  ve ilk cümle süresine etkisi; çağrının kendi süresi hâlâ kaydedilmiyor (yukarıda). Günlükte
  `translation_failed` ve `translation_error` izlenir.
- **Niyet sınıflandırmasıyla birlikte başlar (2026-11-22, dal `niyet-ceviri-paralel`; ürün sahibi
  onayı).** Niyet sınıflandırıcısı ve çeviri yardımcı modele ayrı çağrılardır ve art arda
  bekleniyordu; 19 Kasım sonrası 3 sn'yi aşan 19 cevapta ortalama niyet 0,81 sn, çeviri 0,96 sn
  (doğrulama 0,00 sn: süreyi doğruluk kuralları uzatmıyor). Artık sınıflandırıcı çağrılacaksa
  çeviri de o anda başlar; arama adımı sonucunu bekler. Mesaj selam ya da envanter çıkarsa
  başlamış çeviri iptal edilir (boşa giden küçük bir çağrı). Sınıflandırıcının atlandığı
  yollarda (soruda kod, seçilmiş belge, bilinen selam) akış aynıdır.
  - **Ölçüm (Mac, uygulama, 394 belge; kod içermeyen 15 soru, her biri önce `main` sonra dalda
    birer kez; maliyet 0,009 USD).** İlk doğrulanmış cümle ortanca 3,02 → 2,25 sn, p95 4,84 →
    3,14 sn, 3 sn'yi aşan 8 → 1; cevap öncesi adımların ortalaması 2,21 → 1,33 sn. İki turda da
    15 soru cevaplandı, durumlar aynı (14 doğrulandı, 1 doğrulanamadı), sağlayıcı hep Makora.
    Taban 7 ve 11 (önbellekten): 39/40, doğrulanmış yanlış 0, kırk sorunun kayıtları öncekiyle
    aynı. Taban setlerinde belgeler Türkçe olduğu için çeviri hiç çalışmaz; süre farkı orada
    ölçülemez, bu yüzden süre uygulamada ölçüldü. Tek tur ve küçük örnek: ikinci turda sağlayıcı
    biraz hızlıydı (cevap modeli ortalaması 1,38 → 1,26 sn), kazancın o kadarı değişikliğe ait
    değildir.
  - **Günlükte anlam değişti:** `translate` süresi artık aramanın çeviriyi beklediği süredir
    (özet satırı "çeviri bekleme"); çağrının kendi süresi kaydedilmiyor. 1,5 sn sınırını
    yeniden ayarlamak için çağrı süresi gerekirse ayrıca kaydedilmelidir.
  - **Ölçülmedi:** aynı sağlayıcıya eşzamanlı iki çağrının yük altında çeviri düşme payına
    etkisi (bu ölçümde 15 soruda 0 düştü; öncesinde 1).
- **Terim seçimi denemesi (2026-11-26, ürün sahibinin istediği deneme; kod birleştirilmedi,
  dal `ceviri-terim-secimi` (`0ada298`) referans olarak `origin`'de).** Sorun: çeviri Türkçe terimi belgedekinden farklı İngilizce adla
  veriyordu ("ön ağ" → "front crotch", belgede "Front Rise"; 6026417'de doğru satır 6. sıraya
  düşüyordu). Çeviri zaten sıcaklık 0; aynı soruda terim koşudan koşuya nadiren değişiyor.
  Ölçüm yalnız arama düzeyinde: kabul seti (16), yüklü sınır seti (32), FastReact (18) ve
  ipucu çıkarılmış Y03/Y06/Y11; 69 soru, 52'si çeviriye gider, her biri bir kez çevrildi,
  ilk 8 çevrimdışı kuruldu. Taban setleri ölçülmedi (belgeler Türkçe, çeviri çalışmaz).
  - **(c) İstem cümlesi** ("teknik terimin hedef dilde birden çok yaygın adı varsa onları da
    yaz"): 52 çevirinin 25'i değişti; 10'unda model Türkçe terimi parantezde ekledi, yalnız
    2'sinde İngilizce alternatif ekledi. Cümle amaçlandığı gibi uygulanmadı. Belge düzeyinde
    65 soruda 1 iyileşen (Y03 ipuçsuz: doğru parça 6. → 1.; çeviri "front rise (ön ağ)",
    "front crotch" yanında yok, yani alternatif değil başka terim seçimi), 0 kötüleşen.
    Tek koşu olduğu için bu iyileşme çeviri değişkenliğinden ayrılamaz (eski istem de canlıda
    3 koşunun birinde "front rise" verdi). Süre p50 0,59 → 0,67 sn, düşen çeviri 0.
  - **(d) Daha güçlü çeviri modeli** (yalnız ZDR: Amazon Bedrock, Google Vertex). Sonnet 5.5
    düşünme kapatılarak çağrılamıyor (400); en düşük düşünmeyle ölçüldü. Haiku 5.5 düşünmesiz
    çalışıyor. İkisi de "ön ağ" için "front rise" verdi (Y03 ipuçsuz 6. → 1.; C7 2. → 1.),
    ama FastReact'ta daha serbest çevirip belgenin sözcüklerinden uzaklaştı ("close" →
    "shut down"): Haiku 3 soruda kötüleşti (FR6 ilk 8'den çıktı), Sonnet 4 soruda.
    Sonnet soru başına 0,00055 $ (Gemma'nın ≈ 25 katı), p95 1,30 sn.
  - **Sonuç:** hiçbir yol terim sorununu güvenilir biçimde çözmedi; (d) BM25'te kötüleştirdi.
    İstem ölçümden sonra yeniden değiştirilip ölçülmedi.
  - **Karar (ürün sahibi, 2026-11-26): çeviri Gemma 4 26B ile ve bugünkü istemle kalır.**
    Neden: daha güçlü model (Haiku ya da Sonnet 5.5) terimi doğru seçse de belgenin kendi
    sözcüklerinden uzaklaştığı için BM25'te 3–4 soruyu kötüleştirdi, iyileştirdiği soru 2;
    Sonnet ayrıca soru başına ≈ 25 kat pahalı ve düşünme kapatılamadığı için yardımcı model
    istemcisine ek ayar ister. İstem cümlesi (c) amaçlandığı gibi uygulanmadı. Terim sorunu
    açık kalır; yeniden ele alınırsa çeviri değil, terimin belgedeki adını bulan başka bir yol
    gerekir.

### Modele 8 kaynak gider (5'ten artırıldı)
- **Ne zaman:** Eski pilot, Adım 2 (2026-11-06). Bu repoda `DEFAULT_TOP_K = 8` (0001).
- **Neden:** Ölçüm `adim2/hat_rapor_2026-11-06.md`, Ek (onaylı 199 sorunun cevaplı 160'ı).
  5 kaynakla 1 doğrulanmış yanlış değer çıktı (B012, "bulunamadı" beklenen soru), 8 kaynakla
  0. Maliyet 0,0525 $'dan 0,0614 $'a çıktı.
- **Yeniden düşünülür:** Yalnız yeni ölçümle. Kaynak sayısını düşürmek bilinen bir
  doğrulanmış yanlışı geri getirmişti.

### Belge düğmesiyle seçilen belgede her sayfada geçen öbek sıralama sorgusundan çıkar (2026-11-26, `s1-dugme-obek`, ürün sahibi kararı)
- **Sorun (S1):** "Challenger Train Pant hangi bedenlerde üretiliyor" netleştirmede 6026412 düğmesiyle seçilince ilk 8'in 7'si sayfa başlığı satırıydı ("6026412 | UA W Challenger Train Pant | Images"), beden parçaları füzyonda 34–38. sıradaydı, cevap "bulunamadı". Ürün adı belgenin her sayfasında geçtiği için belge içinde ayırt edici değil; BM25'in IDF'i koleksiyon geneli olduğu için ağır basıyor.
- **Kural:** istek belge düğmesinden geldiyse (`doc_ids`, tek belge), sorgudaki en az iki sözcüklü bir öbek o belgenin sayfalarının yarısından fazlasında aynen geçiyorsa hem yoğun sorgudan hem BM25 sorgusundan çıkar (en uzun öbek önce; kesmeyle bağlı ek ayrılır, "Pant'ın"). Sorgu boş kalırsa özgün sorgu kullanılır. Modele giden soru değişmez. Sorudaki koddan ya da önceki turdan gelen kapsamda uygulanmaz. Sayfa metinleri snapshot kurulurken bir kez çıkarılır (`IdentifierIndex`, 6.295 parçada ≈20 ms); yeniden indeksleme yok. Öbek en çok 8 sözcük ve ancak iki alt öbeği de sıksa denenir: uzun soruda (300 sözcük) sayfa araması doğrusal kalır (inceleme turu; ilk sürüm sözcük sayısının karesiyle büyüyor, 300 sözcükte 15 sn sürüyordu). Türkçe I/ı i'ye katlanır. Soru kaydında `bm25_query` çevirinin kendisi olarak kalır; çıkarılmış sıralama sorguları ayrı alanda (`ranking_query`).
- **Neden öbek, sözcük değil:** tek sözcük kuralı ("a*", sayfaların yarısından fazlasında geçen her sözcük) beden harflerini ("m", "s", "l", dikim föylerinde), sayıları ve "sample"ı da siliyordu. Öbek listesinde içerik öbeği yok ("size range", "material details", "measurement chart" hiçbir belgede sık değil); en sık 40 öbeğin 34'ü sayfa üst ya da alt bilgisi, kalanı ürün adı. "ölçü föyü" dikim föylerinde sık (belgenin kendi adı, "PNT-1162 ölçü föyü"): ürün adıyla aynı türden sayıldı, kabul edildi. Önceki "a*" denemesi kod kapsamlı 3 soruyu kötüleştirmişti (Y09, C1, dikim etiketi); kural artık yalnız düğmeyle gelen kapsamda çalışıyor.
- **Ölçüm (Windows, çevrimdışı; uygulama indeksi 23 Kasım paketi, taban kopyaları 20 Kasım):** belge düğmesi seti (`evals/belge_dugmesi_seti.json`, 12 soru, ürün sahibi onayı; yalnız arama ölçümü) beklenen parça ilk 8'de 1/12 → 12/12 (S1 6. sırada). Kabul, yüklü sınır ve FastReact (66 soru), taban 7 ve 11 (33'er soru): ilk 8'i değişen 0.
- **Ölçümün yeniden üretimi:** set dosyası repoda, ölçüm betiği değil (tek seferlik; `retrieve` doc_ids ile çağrılır, çeviri önbellekten). İnceleme düzeltmesinden sonra yeniden ölçüldü: aynı sonuç (12/12; mevcut setlerde ilk 8'i değişen 0).
- **Bilinen sınırlar:** tek sözcüklü ürün adında kural uygulanmaz. Takip sorusu kapsamı miras aldığında kural uygulanmaz; tamamlanmış soru ürün adını yeniden taşıyabilir. Kumaş sorularında terim farkı sürüyor: kumaş satırı "Material Details: KNT-…" "fabric" sözcüğünü taşımıyor; sette M7 ve M10 öbek kuralıyla 3. ve 5. sıraya girdi, ama başka sorularda geride kalabilir (açık notlar).
- **Öbek başka bir kodun parçasıysa koddan koparılmaz (2026-12-04, Windows, `kucuk-isler-20261204`; hata düzeltmesi):** belgenin kendi kodu "QC-SP-25" her sayfada geçtiği için "qc sp" sık öbek sayılıyor, düğmeyle seçilen belgede "QC-SP-22 test yöntemi nedir?" sorgusu "-22 test yöntemi nedir?" oluyordu (inceleme, gerçek indeksle). `_phrase_re` artık tire ya da alt çizgiyle başka bir sözcüğe bağlı öbeği saymıyor. Günlükteki 4 düğme kaydı (2178, 2198–2200) düzeltmeyle yeniden oynatıldı: sorgu ve ilk 20 aynı. Düğme seti (12 soru) yeniden ölçülmedi.
- **Öbek kuralının genişletilmesi reddedildi (2026-12-04, `arama-obek-20261204`; birleştirilmedi, dal `origin`'de yalnız kayıt için):** kural, belge soruda adıyla ya da koduyla anıldığında ve sorudaki koda göre daralan tek belgeli kapsamda da çalışacaktı (kural 8, [0042](surec-ve-turlar.md#karar-0042) denetimi).
  - **Önbellekten (günlük 2172 ve sonrası 466 kayıt; gerçek hibrit arama, çeviri kayıttaki `bm25_query`):** sorgusu değişen 57 kayıt. S1 (2259): doğru satır (`:12`, "Size Range | XS-XXL(4)") ilk 20'de yok → 6. sıra. Öbür 55 kayıt 5 sorunun 11'er tekrarı, iki üretilmiş örnek belgede: alıntılanan parça 3. sırada → 3. sırada. Kanıt dar: 5 soru, 2 belge.
  - **Canlı (13 arayüz sorusu × 3):** 13 sorunun hiçbirinde öbek çıkmadı; etkisiz. Doğrulanmış yanlış 0. S1 canlıda yine "bulunamadı" (kayıt 2724): satır modele gidiyor ama sütun adı taşımıyor.
  - **Neden reddedildi:** (1) ölçülen sorularda yararı yok, hedef vaka çözülmedi; (2) kural 1 maruziyeti: öbek çıkınca 6026412'nin notu okunmayan fark tablosunun (s.15; [0029](parcalama-ve-donusturme.md#karar-0029)'un bilinen sınırı) satırları 2258, 2259 ve 2724'te ilk 8'e giriyor (`:134`, `:135`, `:136`, `:142`; 2258'de sorulan ölçünün kendi fark satırı "MD: 1", mutlak satır "MD: 15" ile yan yana). Model fark satırını alıntılarsa değer kaynağında birebirdir, doğrulama yakalamaz. Yanlış değer gösterilmedi. Taban 7 ve 11 Windows'ta ölçülemedi.
  - Yeniden önermek yeni kanıt ister: okuyucunun fark notunu okuması (0029) ve form satırlarının sütun adı alması.
- **Komşu tablo satırlarını modele gönderme reddedildi (2026-12-04, `baglam-komsu-satir-20261204`; ölçüt tutmadı, birleştirilmedi):** hiçbir hücresi sütun adı taşımayan tablo satırı kaynaklara girdiğinde aynı tablonun ilk satırı, önceki ve sonraki satırı da kaynak oluyordu ([0029](parcalama-ve-donusturme.md#karar-0029)'daki komşu yolu; en çok 4 satır; doğrulama değişmeden).
  - **Önbellekten:** 466 kaydın 88'inde satır eklenir; kaynak metni ortanca %23 büyür. 26 kayıtta sütun adı taşıyan bir komşu gelir, 62'sinde komşular da adsızdır.
  - **Canlı (aynı 13 soru × 3):** RL1'in 1. koşusunda "VQA performansı en az %95 olmalıdır." doğrulanmış gösterildi (kayıt 2727; doğrusu ≥97%, aynı cevapta ikinci cümle olarak o da var, çelişki işaretli). %95 VQA Master'ın otomatik yenileme koşulu (s.19); o parça tabanda da kaynaklardaydı, eklenen satırlardan gelmiyor. Anlam hatası: kural yazılmadı. Doğru gösterilen 8 / 8 / 8 (aynı gün taban 9 / 8 / 8).
  - **Hedef vakalar açılmadı:** S1 bulunamadı, D6 netleştirme, 56mm üç koşuda gizli. RL s.25 tablosunda eklenen başlık satırı birleşik hücreli ("LEVEL 2 LEVEL 3 LEVEL 4" tek hücre), değer sütunlarıyla hizalanmıyor.
  - **Neden yetmez:** sütun adı taşımayan 968 satırın 738'inin tablosunda hiçbir satır etiketli değil (açık notlar, döküm). Yeniden önermek yeni kanıt ister (okumada başlık düzeltmesinden sonra).

- **Ne zaman:** Eski pilot `5f35276`. Bu repoda `#a32170c` (`is_table_of_contents`).
- **Neden:** Eski pilotta hit@5 0,86'dan 0,89'a çıktı, hit@1 0,75'ten 0,72'ye indi. Bu
  fark "±1 soru, gürültü" olarak yazılmış. Etkisi kanıtlanmış değil.
- **Not:** Yalnız noktalı satır biçimini tanıyor. FastReact'taki `00_Keyword_Index.md`
  elenmiyor; bir soruda 1. sıraya çıktı (`evals/output/fastreact/gozlemler.md`; bu dosya
  yerel ölçüm çıktısı, repoda yok).

### Soruda geçen kod, kodu içeren parçayı doğrudan kaynağa ekler
- **Ne zaman:** `#a32170c` (kod başına en fazla 2 parça). Sesli yazımlar `#2ad898d`, takip soruları `#c41089d`.
- **Neden:** Kod hiçbir belgede yoksa arama ve model çalışmadan "geçmiyor" denir.
  Parça sınırının (2) nedeni bilinmiyor.

<a id="karar-0071"></a>

### 0071: Parçanın arama metnine ürün adı eklemek ölçüldü, sıra değişmedi; kodsuz kapandı (2026-12-10, Windows, `v3-parca-baglam`, ürün sahibi kararı; V3 adım 6, ilk parça; kural 8)

- **Soru:** V3 adım 3 ölçümünde "parçalama" aşamasına yazılan sekiz kaybı (14 A ve B ikişer koşu, 18 B iki koşu, 25 B iki koşu; `~/va-denetim/v3/olcum-20261210/sonuc.md`) parçanın arama metnine (yoğun vektör ve BM25) belge kimliği ve bölüm yolu eklemek açar mı? Bağlam alıntı metnine ve doğrulayıcının kaynak metnine girmeyecekti ([0066](parcalama-ve-donusturme.md#karar-0066)'daki risk).
- **Bugünkü durum:** arama metni belge adını ve bölüm yolunu zaten taşıyor (`Chunk.embed_text`: "belge adı | bölüm yolu", altında parça metni); başlıklı tablo satırı sütun adını metninde taşıyor. Eksik olan tek şey ürün adı: föylerde belge adı dosya adıdır, model numarası var, ürün adı yok.
- **Ölçülen ek:** belgenin sayfalarının en az %60'ında (en az 3 sayfa) aynen yinelenen, harf içeren tablo hücresi (sayfa bandı) belge adıyla bölüm yolu arasına yazıldı. 17 föyün 17'sinde ürün adını veriyor ("UA W Ch. Train Midlayer"); öbür 382 belgede hiçbir şey üretmiyor. Kural 2 açısından kanıt dar: 17 föy tek şablon.
- **Yöntem (yerel, bulut 0, indekse ve veriye dokunulmadı; betik repo dışı, tek seferlik):** adım 5 ölçümünün günlüğündeki altı koşu (14 A/B, 18 A/B, 25 A/B, birinci koşular; günlükteki kapsam ve `bm25_query` ile). Kapsamdaki 5 belgenin 727 parçası üç arama metniyle bge-m3'te yeniden vektörlendi; BM25 ağırlıkları 8.576 parçanın tamamından, IDF Qdrant'ın formülüyle hesaplandı; kollar `rrf_fuse` ile birleştirildi. Sıra, kodla öne alınan parçalardan önceki hibrit sıradır. Bugünkü metinle benzetim günlükteki ilk 8'i 25 A ve B'de birebir veriyor; 14 A/B ve 18 B'de kodla öne alınan iki parçadan sonrası aynı; 18 A'da yalnız kısmen tutuyor (o koşunun sayıları yaklaşık).

  | Koşu | Hedef parça | Bugün | + ürün adı | + ürün adı ve aynı sayfadaki komşu parçanın başı |
  |---|---|---|---|---|
  | 14 A | Bold `:12` (s.6) | 1 | 1 | 4 |
  | 14 B | Bold `:12` (s.6) | 1 | 1 | 4 |
  | 18 A | Bold `:41` (s.15) | 10 | 11 | 12 |
  | 18 B | Bold `:41` (s.15) | 4 | 5 | 4 |
  | 25 A | Föy B `:53` (s.8 BOM) | 1 | 1 | 1 |
  | 25 B | Föy B `:53` (s.8 BOM) | ilk 20'de yok | ilk 20'de yok | ilk 20'de yok |
  | 25 B | Föy B `:2` (s.1, "233gsm") | ilk 20'de yok | ilk 20'de yok | 6 |

  Üçüncü sütun istenen tasarım değildi; 18'deki "kayıt ayrı parçada" sorununa bakmak için ölçüldü, o da açmıyor ve 14'ü geriletiyor.
- **Neden açmıyor, vaka vaka:**
  - *14 (Bold s.6):* arama sorunu değil; parça aramada 1. sırada, modele 3. sırada gidiyor. Kayıp şekil okumasında: değerler adsız düz satır ("BOLD ESSENTIAL / 14 / 7 / 56mm"), SS25–FW26 ve SS27 blokları aynı parçada, 14 ve 7 belirsiz işaretli.
  - *18 B (Bold s.15):* iki parça da modele gidiyor (`:42` notu 3., `:41` yerleşimi 6. sırada). Model "Above 3S Placement standard applicable for BU Sportswear until FW26" notunu hangi yerleşime bağlayacağını bilemiyor: kaynak etiketi sayfa taşımıyor ve s.16'daki öbür yerleşim (`:46`) `:41` ile aynı bölüm adını taşıyor ("Shoulder seam: · PLACEMENT"). Eksik olan modelin gördüğü bağlamda; arama metni onu değiştirmez.
  - *18 A:* `:41` yoğun kolda ilk 30'da yok; ürün adı ya da komşu parça bunu değiştirmiyor (Türkçe soru; adım 3'te bu koşu "arama" aşamasına yazılmıştı).
  - *25 B (Föy B s.1):* form satırı bölünmesi. "Material Description" etiketi `:1`'de, "233gsm" değeri etiketsiz `:2`'de; `:2`'nin 17 sözcüğü belirsiz işaretli; sorgudaki "gsm" BM25'te "233gsm" ile eşleşmiyor; s.8 BOM satırı iki kolda da ilk 30'da yok. Konu [0050](parcalama-ve-donusturme.md#karar-0050) ve [0064](parcalama-ve-donusturme.md#karar-0064)'ün konusu.
  - *V2 elle kapanış 1 ve 12 ([açık notlar](../acik-notlar.md), "Elle kapanış testi"):* doğru satır zaten modele gidiyordu (7. ve 1.–2. sıra); kayıp modelin satırı ürüne bağlayamaması. Yeniden ölçülmedi; arama metni modelin gördüğünü değiştirmediği için etkisi beklenmez. Belge içinde ürün adının ayırt edici olmadığı yukarıdaki öbek kararında da ölçülmüştü ("Belge düğmesiyle seçilen belgede…").
- **Karar (ürün sahibi, 2026-12-10):** kod yazılmadı; arama metni değişmedi; yeniden vektörleme, yeniden işleme ve yeniden okuma yok. `src/` ve kural sürümleri ana dalla aynı.
- **Yan bulgu (kapsam):** sorudaki sezon kodu kapsamı başka föylere genişletiyor. 14'te "SS27" iki föyün kendi metninde geçiyor (6029278 ve 6029322; "Season | SS27" satırı ve sayfa bandı; 20 ve 23 parça), kapsam Bold ile birlikte 3 belge oluyor ve modele giden ilk iki kaynak 6029278'in parçaları (`:7`, `:21`). 18'de "FW26" 6013448 föyünün üç parçasında geçiyor ("FW26 APPROVED"), kapsam 2 belge oluyor; ilk iki kaynak Bold s.12 satırı (`:28`, "Applicable unit: FW26") ve föyün s.7 parçası (`:38`). Eşleşme föyün metninden geliyor, dosya adından değil (dosya adı kod dizinine kod vermiyor). Ölçülen koşularda doğru parça yine ilk 8'de; etkisi iki kaynak yerinin harcanması. Değişiklik yapılmadı.
- **Yeniden açmak için:** reddedilen, arama metnine belge kimliği (ürün adı, sayfa bandı) eklemektir; yeniden önerilmesi yeni kanıt ister ([02](../02_calisma_kurallari.md), "Kapanan karar"), ör. kodsuz ve ürün adıyla sorulan, kapsamı daralmayan sorularda ölçüm (bu altı koşunun hepsinde kapsam kodla 1–3 belgeye daralmıştı). Uygulanırsa: bağlam indeksleme anında hesaplanır, parça kaydı değişmez; yalnız 17 föyün 2.475 parçası yeniden vektörlenir (bu bilgisayarda 727 parça 271–430 sn sürdü; depoda yalnız yeniden vektörleyen yol yok); çıkma adayı yukarıdaki öbek kuralı (`without_repeated_phrases`), ölçülmedi. 18 B ve V2 1/12 için asıl yol modelin gördüğü bağlamdır (kaynak etiketinde sayfa ya da ürün adı): cevap modelinin girdisi, ekip kararı ister, ölçülmedi.
