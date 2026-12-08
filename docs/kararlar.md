# Karar kaydı

Bugüne kadar alınmış önemli kararlar: ne, ne zaman, neden, hangi durumda yeniden düşünülür.
Kararların tek kaydı bu dosya. Numarayla anılan karar belgelerinin (0001–0044) tam metni en
sonda: [Karar belgeleri](#karar-belgeleri).

**Kural:** Burada "çıkarıldı", "eklenmedi" ya da "reddedildi" yazan bir şeyi yeniden önermek
için yeni bir kanıt gerekir: yeni ölçüm, yeni belge türü ya da değişen gereksinim.
"Eklemeye değer olabilir" yeterli değil.

**Kaynaklar ve okuma notları**

- `#abc1234`: bu repodaki commit. `PR #n`: bu repodaki birleşmiş PR.
- **Eski pilot:** `visual_agent` reposu (bu bilgisayarda `Desktop/visual_agent`). Yollar o
  reponun içinden; ölçüm dosyaları `Pilot/eval/bench/` altında. Eski pilot kodu bu repoya
  taşınmadı (bir kopyası `v1/` altında duruyordu, hiçbir yerden kullanılmıyordu; 2026-12-04'te
  silindi, [0042](#karar-0042); git geçmişinde durur). Oradaki ölçümler başka bir hatta, başka bir belge setiyle alındı; burada
  yalnız kararın gerekçesi olarak geçerli, bugünkü hattın sonucu değil.
- Eski pilotun 36 soruluk arama ölçümlerinde 5–8 puanın altındaki farklar gürültüdür
  (`Pilot/eval/bench/README.md`). 160 soruluk ölçümler onaylanmamış bir setten ve aşırı
  uyum uyarısı taşır (`b4/ozet_dondurulan_aday_2026-11-03.md`).
- **Neden bilinmiyor:** gerekçesi hiçbir yerde yazılmamış karar. Tahmin edilmedi.
- PR açıklamaları bu bilgisayardan okunamadı (`gh` yok, repo özel). Gerekçeler commit
  mesajlarından ve belgelerden alındı.

---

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
- **Öbek kuralının genişletilmesi reddedildi (2026-12-04, `arama-obek-20261204`; birleştirilmedi, dal `origin`'de yalnız kayıt için):** kural, belge soruda adıyla ya da koduyla anıldığında ve sorudaki koda göre daralan tek belgeli kapsamda da çalışacaktı (kural 8, [0042](#karar-0042) denetimi).
  - **Önbellekten (günlük 2172 ve sonrası 466 kayıt; gerçek hibrit arama, çeviri kayıttaki `bm25_query`):** sorgusu değişen 57 kayıt. S1 (2259): doğru satır (`:12`, "Size Range | XS-XXL(4)") ilk 20'de yok → 6. sıra. Öbür 55 kayıt 5 sorunun 11'er tekrarı, iki üretilmiş örnek belgede: alıntılanan parça 3. sırada → 3. sırada. Kanıt dar: 5 soru, 2 belge.
  - **Canlı (13 arayüz sorusu × 3):** 13 sorunun hiçbirinde öbek çıkmadı; etkisiz. Doğrulanmış yanlış 0. S1 canlıda yine "bulunamadı" (kayıt 2724): satır modele gidiyor ama sütun adı taşımıyor.
  - **Neden reddedildi:** (1) ölçülen sorularda yararı yok, hedef vaka çözülmedi; (2) kural 1 maruziyeti: öbek çıkınca 6026412'nin notu okunmayan fark tablosunun (s.15; [0029](#karar-0029)'un bilinen sınırı) satırları 2258, 2259 ve 2724'te ilk 8'e giriyor (`:134`, `:135`, `:136`, `:142`; 2258'de sorulan ölçünün kendi fark satırı "MD: 1", mutlak satır "MD: 15" ile yan yana). Model fark satırını alıntılarsa değer kaynağında birebirdir, doğrulama yakalamaz. Yanlış değer gösterilmedi. Taban 7 ve 11 Windows'ta ölçülemedi.
  - Yeniden önermek yeni kanıt ister: okuyucunun fark notunu okuması (0029) ve form satırlarının sütun adı alması.
- **Komşu tablo satırlarını modele gönderme reddedildi (2026-12-04, `baglam-komsu-satir-20261204`; ölçüt tutmadı, birleştirilmedi):** hiçbir hücresi sütun adı taşımayan tablo satırı kaynaklara girdiğinde aynı tablonun ilk satırı, önceki ve sonraki satırı da kaynak oluyordu ([0029](#karar-0029)'daki komşu yolu; en çok 4 satır; doğrulama değişmeden).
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

## Cevap modeli ve istem

### Cevap modeli: Gemma 4 26B A4B (OpenRouter, ZDR)
- **Ne zaman:** Eski pilotta yerel qwen2.5:7b'den buluta geçildi. Bu repoda 0001 ve 0002.
- **Neden:**
  - Yerel 7B modeli 18 sorunun 9'unu doğru cevapladı (`PILOT-RAPORU` §1).
  - Bu repodaki karşılaştırma (35 soru, 7 model; Gemma 4 26B 33 geçti, 0 yanlış değer):
    tablo, sıralama ölçütü ve istemin Gemma'ya verdiği avantaj [0002](#karar-0002)'de.
  - Gemma 4 31B 25 geçti. Eski pilotta Crusoe sağlayıcısında 32 kesik cevap vermişti
    (`adim2/okuma_nihai_ara_2026-11-05.md`). Aynı tabloda 26B de Parasail'de 34 kesik
    veriyor; kesiklerin kaynağı modelden çok sağlayıcı.
- **Yeniden düşünülür:**
  - Model değişikliği yalnız ölçümle yapılır (kural 5). Ölçülemeyen adaylar 0002'de.
  - 2026-11-26 karşılaştırması (Haiku 5.5, Sonnet 5.5; ZDR): model değişmedi; aşağıda 0019'daki
    "Cevap modeli karşılaştırması".

### Sağlayıcı sırası: Makora, yedek DeepInfra; yedeğe yalnız kesintide geçilir
- **Ne zaman:** 2026-11-19, ürün sahibi kararı. Bu repoda `settings.answer_providers`.
  Öncesi: eski pilotta Venice birinciydi; 2026-11-06'da DeepInfra, Venice, Parasail oldu.
- **Neden:**
  - Hedef, ilk doğrulanmış cümlenin p95'inin ≤ 3 sn olması. Süre ölçümünde (2026-11-18, 20 soru)
    sürenin yarısından fazlası cevap modelinin içinde geçiyordu (ilk jeton ve ilk öğenin yazımı);
    doğrulama 1 ms.
  - Sınır setinin kilitsiz 24 sorusu × 3 koşu, üç sıra dönüşümlü, aynı kod ve aynı (eski) indeks:

    | Sıra | Doğru / güvenli / yanlış | JSON hatası | Kesik | Yedeğe geçiş | İlk doğrulanmış ortanca / p95 |
    |---|---|---|---|---|---|
    | DeepInfra, Venice, Parasail | 59 / 10 / 3* | 0 | 0 | 3 (ilk jeton 2,5 sn'de gelmedi) | 3,47 / 5,97 sn |
    | Makora, DeepInfra | 59 / 10 / 3* | 0 | 0 | 0 | 2,65 / 3,61 sn |
    | NextBit, DeepInfra | 60 / 9 / 3* | 1 | 1 | 1 (boşluk kaçağı) | 3,49 / 5,07 sn |

    \* Üçü de D1: indekste `dikim-rev-a.pdf` yoktu, cevap sürümsüz tek değerdi. Sağlayıcıdan
    bağımsız; taban ölçümünde iki sürüm yüklüyken doğruydu. Doğrulanmış yanlış değer üç sırada 0.
  - Üç sağlayıcı da bu model için OpenRouter'ın ZDR listesinde (`safety_retention: false`).
    Nicemleme OpenRouter'da: Makora "unknown", DeepInfra fp8, NextBit bf16.
  - Eski gerekçe sürüyor: Venice ve Parasail'de boşluk kaçağı görülmüştü (2026-11-06: 16 ve 12,
    DeepInfra'da 0); bu yüzden yedek DeepInfra.
  - Yedeğe geçme koşulları: 2,5 sn içinde ilk token gelmezse ya da üst üste 40 boşluk
    karakteri gelirse.
- **Bilinmeyen:** Makora'nın nicemlemesi; sağlayıcı bunu bildirmeden değiştirebilir. Ölçüm tek
  gün, 72 cevap. p95 hedefin hâlâ üstünde (3,61 sn).
- **Yeniden düşünülür:** Soru kaydında (`provider_errors`) Makora hataları ya da kaçakları
  görülürse; ilk doğrulanmış cümle süresi yeniden 5 sn'ye yaklaşırsa.

### İlk token sınırı yalnız ilk tokene kadar; sonra akışın durma sınırı 10 sn (düzeltildi)
- **Ne zaman:** `#bf3248a` (PR #18 ile birleşti, 2026-11-12),
  `generation/openrouter.py`.
- **Ne değişti:**
  - 2,5 sn'lik ilk token sınırı httpx okuma zaman aşımı olarak veriliyordu ve akıştaki her
    okumaya uygulanıyordu. İlk tokendan sonra sağlayıcı 2,5 sn'den uzun durursa cevap
    `ReadTimeout` ile düşüyor, yedek sağlayıcıya ya da yarım cevaba geçiliyordu.
  - Artık ilk token sınırı deneme başında kurulan `asyncio.timeout`; ilk içerik gelince
    kalkıyor. Akışın okuma sınırı ayrı bir durma sınırı (`_STALL_SECONDS = 10`).
- **Neden:** Hata düzeltme. Model, istem ve ayar değişmedi.
- **Bilinmeyen:** 10 sn değeri ölçülmedi. Sağlayıcının normal cevaplarında ilk tokendan
  sonraki en uzun duraklama bilinmiyor.
- **Yeniden düşünülür:** Soru kaydında cevaplar 10 sn'lik durma yüzünden düşüyorsa.

### Yalnız ZDR uçları; yerel modele otomatik geri dönüş yok
- **Ne zaman:** 0001. Eski pilotta `5f35276` (ZDR zorunlu), `323efdb` (uç düzeyinde
  denetim). Bu repoda `fetch_zdr_index` ve `select_providers`.
- **Neden:**
  - Buluta yalnız parçalar gider; sağlayıcı veri saklamamalı (kural 4).
  - Hata durumunda "servis kullanılamıyor" mesajı ve bulunan kaynaklar gösterilir (eski
    pilot PRD A7). Yerel modelin kalitesi ölçümde yetersiz bulundu (yukarıda).
  - Gemini 3.1 Flash Lite ZDR denetiminden geçmedi (0002).

### İstem şeması: her öğede önce alıntı, sonra cümle; tek satır JSON
- **Ne zaman:** Eski pilotta şema C (§15, 2026-11-05), c150b-J ve c150b-JSN. Bu repoda
  `#cae391f` (`answer_v1.md`, `answer_v1.schema.json`).
- **Neden ve reddedilen sürümler** (eski pilot, `adim2/okuma_nihai_ara_2026-11-06.md`):
  - **Önce cümle sonra alıntı (c150b-JM):** reddedildi. ✖ 20'den 27'ye çıktı ve
    doğrulanmış yanlış (B012) geri geldi.
  - **Ayrı sesli metin alanı:** kaldırıldı (JS). Ses yalnız doğrulanmış öğelerden
    üretiliyor.
  - **Niteleyici kuralı (JSN):** B012 10 tekrarın 10'unda doğrulanmış yanlıştı, 0'a indi.
    Yanlış ret 6'dan 10'a çıktı; bu bedel kabul edildi.
  - **Gevşek niteleyici eşleşmesi (JSNE):** reddedildi. Yanlış ret 10'da kaldı, ✓ 5 düştü.
  - **max_tokens 700'den 1200'e çıktı:** 700 sınırında uzun cevaplar kesiliyordu. 1200
    sınırı kesiklerin 6'sından 4'ünü kapattı. İlk doğrulanmış cümle süresi değişmedi
    (1,5–2,4 sn) (`adim2/okuma_nihai_ara_2026-11-06.md` §3). 2026-11-05 notu ise 1200'ün
    bazı retleri düzeltmediğini yazıyor.
- **Not:** Eski pilotun istemi tekstile özgüydü (`SIMPLIFY.md` D1–D3). Bu repodaki istem
  alandan bağımsız (0001).

### Bu repodaki istem değişiklikleri
| Commit | Değişiklik | Ölçüm |
| --- | --- | --- |
| `#a2eaf46` | Farklı değerler tek satırdaysa da netleştirme sorulur | Yazılmamış |
| `#2ad898d` | Kural 7: beden, model ya da sürüm anlaşılmıyorsa tahmin etmeden netleştirme. Kural 9: yalnız sorulan değer (diğer bedenler ve ayrı sütundaki tolerans eklenmez); cevap sesle de okunduğu için tek kısa cümle, parantezsiz. Kural 11 (yeni): sesten gelen dolgu sözleri, tiresiz ya da küçük harfli kod, taranmış tablolarda gürültülü sütun etiketi | Yazılmamış |
| `#0e60352` (PR #14) | Kural 9: ayarın adı, yeri ve yanındaki not ayrı öğe | seed 7 37/40, seed 11 37/40, yanlış 0, önce ve sonra aynı |
| `#676e9e0` (PR #24) | Kural 10 (şekil kaynakları) ve kural 11'deki bedene özgü gürültülü etiket maddesi silindi | Aşağıda, "Birim kuralı" |
| `#87860fa` (`sadakat-turu-2`) | Kural 3: "Birimi yalnız kaynakta yazılıysa yaz; kaynakta birim yoksa sayıyı kaynaktaki gibi ver." | Aşağıda, "Birim kuralı" |
| `#30f7268` (`s2-ayrik-alinti`) | Kural 2: uzak parçalar kısaltılıp birleştirilmez, aynı kaynak numarasıyla ayrı alıntı verilir | Etkisiz (S2 3 koşuda 0); `s2-niteleyici-alinti` ile geri alındı |
| `s2-niteleyici-alinti` (deneme cümlesi commit'lenmedi) | Önceki cümle yerine: "Cümlede bir niteleyici (renk, beden, varyant) iddia ediyorsan, onu gösteren hücreyi de aynı kaynaktan alıntıla." | Karar kuralını tutmadı (S2 5 koşuda doğrulanmış KNT-226131 0/5); iki cümle de çıkarıldı, istem 26 Kasım öncesi hâlinde (`a7d057b`) |
| `istem-turu` (birleştirilmedi) | Üç değişiklik: durum, ad ve etiket değerleri belgedeki yazımıyla (C1); birim değerin kendi sütun başlığındaysa yazılır (B8, örnek "Ücret (EUR): 37,25"); `parça="şekil"` tanımlandı. Ölçütler ölçümden önce sabit: C1 5/5 özgün ifade, B8 5/5 "TL", taban setlerinde kötüleşen yok, doğrulanmış yanlış 0 | Windows, 2026-11-26, canlı, ≈0,053 $: C1 5/5 ve B8 5/5 tuttu; taban 7 38/40 (20 Kasım 39/40; `dikim-revizyon-netlestir` netleştirmeyi atladı, iki revizyonu listeledi), taban 11 39/40 (aynı); yüklü sınır seti 5 koşuda D6 iki kez şablon aralığını ("Apparel (XS-5XL)") doğrulanmış gösterdi, D1 bir kez sürümsüz değer. Ölçüt tutmadı; istem yeniden denenmedi, birleştirilmedi. D6'nın yeni istemden mi kaynaklandığı ayrılmadı (eski istemle aynı sette karşılaştırma koşusu yapılmadı); taban karşılaştırması 20 Kasım Windows çıktısıyla, aynı gün eski istemle koşu yok. **#171 (istem turu; eski açık notlarda "S4 işi", dil sorusu S4'ten ayrı):** birleştirilmeden kapatıldı; ölçüt tutmadı (taban 7'de `dikim-revizyon-netlestir`, D6). D6 artık Kural E ile korunuyor (#172). İstem değişmeden dondurma (ürün sahibi kararı, 2026-11-26; [0031](#karar-0031)). 2026-12-02'de güncel `main`'e taşınıp aynı gün eski istemle karşılaştırmalı yeniden ölçüldü (`istem-turu-20261202`): C1 ve B8 5/5 ama D6'da doğrulanmış yanlış, yine birleştirilmedi ([0037](#karar-0037)) |

- **Bedene özgü kural silindi (ekip kararı):** `#2ad898d`'nin gürültülü etiket kuralı
  ("Etiketin son harfi sorudaki bedenle aynıysa o sütun aranan sütundur") bedene özgüydü ve
  CLAUDE.md kural 2'ye aykırıydı.
  - Yerine genel bir kural yazılmadı.
  - Sadakat turu ölçümünde kötüleşen 18 sorunun hiçbiri bu silmeden değil (önbellekten neden
    ayrımı, 2026-11-12).
- **Ölü şekil açıklaması kaldırıldı:** İstemin 10. kuralı, `generated` alanını okuyan kod ve
  doğrulamadaki ilgili dal kaldırıldı (aşağıda, "Şekil açıklaması modeli taşınmadı").

Bundan sonra istem değişikliği ekip onayı ister (CLAUDE.md). İstem değişince cevap önbelleği
geçersiz olur.

### Soru dili: belirsizse Türkçe (2026-11-26, `dil-tespiti`)
- **Sorun:** "6029278'in ana asma etiketiyle insert kullanabilir miyiz" İngilizce sayıldı ve
  cevap İngilizce geldi (26 Kasım teşhisi, S4): Türkçe harf yok, "6029278'in" içindeki "in"
  İngilizce ipucu, "miyiz" Türkçe ipucu değil. Tablette Türkçe harfsiz yazmak yaygın.
- **Kural (`language.py`):** kesmeyle bağlanan ek sözcük sayılmaz ("6029278'in", "FastReact'ı";
  İngilizce kısaltmanın kuyruğu zaten ipucu değil); soru eki ailesi ("mi", "miyiz", "musunuz",
  "midir") Türkçe harfsiz yazılışıyla da Türkçe ipucudur. "en" için iki yoldan biri gerekir:
  Türkçe soruda Türkçe harfsiz yazılsa da geçmeyen güçlü bir İngilizce sözcük (which, what,
  where, when, why, who, how, does, did, the, should, would, could, there, this, these, those,
  your, please) ve hiç Türkçe ipucu olmaması; ya da en az iki İngilizce ipucu ve İngilizce
  ipucunun Türkçeden fazla olması. "is", "can", "in", "on" gibi Türkçe harfsiz yazımla
  karışanlar güçlü kümede değil. Tamamı büyük harfle yazılmış sözcük güçlü sayılmaz (Türkçe
  sorudaki SQL anahtar sözcüğü: "WHERE", "WHEN"). İkisi de yoksa "tr". Türkçe harf yine kesin "tr". Güçlü küme
  yalnız soru dili içindir; belgenin dili (`document_language`) değişmedi.
  Ürün sahibi kararı: İngilizce sorulan soru İngilizce cevaplanır ("Which table stores order
  items?", "Where's the CPU temp?" İngilizce); ilk sürümdeki "tek ipucu yetmez" bedeli kabul
  edilmedi.
- **Etki:** soru günlüğünde (2.189 kayıt) ve bütün ölçüm setlerinde (kabul, yüklü sınır,
  FastReact, taban 7 ve 11, sentetik sınır) kararı değişen tek soru S4 (iki yazılış, günlükte
  6 kayıt; en → tr). Güçlü küme ve büyük harf kuralıyla yeniden karşılaştırıldı; değişen yine
  yalnız S4. Setlerde İngilizce soru yok. Dili değişen soruda çeviri devreye girer;
  doğru parça (#78) iki yazılışta da ilk 8'de 1. sırada kaldı.
- **Seslendirme:** ses cevabın dilinde, yani tamamlanmış sorunun dilinde okunur (2026-11-26,
  `speak-soru-dili`). `/speak` ucu dili arayüzün gönderdiği sorudan (takipte tamamlanmış hali)
  tespit eder; önceden cevap metninden tespit ediyordu ve güçlü sözcük taşımayan kısa İngilizce
  cevap ("It is 32 cm.") Türkçe kurallarla okunuyordu ("It is otuz iki santimetre"). Soru
  gönderilmezse eski davranış. `/ask`'in akan sesi de takip sorusunda dili tamamlanmış sorudan
  alır (önceden ham sorudan: İngilizce sorunun takibi "ve L?" Türkçe okunurdu).
- **Bedel:** Hiç güçlü sözcük ve iki ipucu taşımayan İngilizce soru ("Can I export?") Türkçe sayılır.
  Türkçe ipucu taşımayan Türkçe harfsiz bir soruda marka ya da özellik adı ("The North Face
  ceket beden tablosu", "What If analizi") ya da yapıştırılmış İngilizce metin ("Please wait
  hatasi aliyorum") soruyu İngilizce yapar; Türkçe ipucu listesi kısa olduğu için (16 sözcük)
  bu olası. Günlükte (2.189 kayıt) böyle bir soru yok.

## Doğrulama

### Doğrulama yalnız kodla yapılır; LLM hakem yok
- **Ne zaman:** 0001. Eski pilot `docs/MIMARI.md` B2.1.
- **Neden:**
  - Eski pilot LLM hakemini ve ajanlı RAG'ı öngörülemez buldu. Küçük modeller tek bir
    talimatı bile tutarlı izlemedi.
  - Ölçümde de cevaplar LLM ile puanlanmaz.
- **Yeniden değerlendirildi (2026-11-26, `llm-hakem-karari`, ürün sahibi kararı): karar sürüyor.**
  - **Ölçüm:** yardımcı model (Gemma, Parasail, ZDR) sıcaklık 0'da hakem olarak denendi. Soru:
    cümle, alıntılanan satırın söylediğini mi söylüyor? Hakeme soru, cümle, alıntılanan satır ve
    aynı belgeden kardeş satırlar verildi. Set 40 etiketli çift (15 yanlış, 25 doğru), her çift
    5 kez soruldu: 200 çağrı, 0 hata, 0,0141 $. İstem, set ve betik `evals/hakem_seti.py` içinde.
    Set geçici; gerçek belgelerle büyütülecek.
  - **Kategoriler:**
    - T1: Kural D adayı, tek varyantlı satır.
    - T2: Kural E adayı, önekli etiket.
    - T3: Türkçe cümle, İngilizce ölçü satırı ("Description:" hücreli satır).
  - **Tetik sayımı (çevrimdışı):** günlükte ham çıktılı 168 cevaptaki 188 cümle.
    - T1: 4 cümle, hepsi zaten gizli.
    - T2: 9 cümle (6 gösterilen, 3 gizlenen).
    - T3: 11 cümle (2 gösterilen).
    - Taban 7 ve 11'de üçü de 0. FastReact'ta T3 5 cümle; bunlar alan tabloları, tanım fazla geniş.
    - Hakem cevapların %5'inde çağrılırdı (T1 ve T2), T3 eklenirse %11'inde.
  - **Sonuç:** yakalama = yanlış çiftte çoğunluk "uyumsuz"; kurtarma riski = en az bir "uyumlu"
    alan yanlış çift; yanlış veto = doğru çiftte çoğunluk "uyumsuz". p95, çağrı başına
    (`percentile`).

    | Kategori | Yakalama | Kurtarma riski | Yanlış veto | Tutarsız çift | p95 |
    |---|---|---|---|---|---|
    | T1 | 3/3 | 0 | 0/5 | 0 | 1,24 sn |
    | T2 | 0/6 | 6 | 0/8 | 0 | 1,11 sn |
    | T3 | 6/6 | 0 | 0/12 | 0 | 1,65 sn |
    | Toplam | 9/15 | 6 | 0/25 | 0 | 1,43 sn (p50 0,85) |

    - Ölçütler ölçümden önce yazıldı:
      - Veto: yakalama ≥ %80, yanlış veto ≤ %5, p95 ≤ 1 sn.
      - Kurtarma: yanlış çiftte hiç "uyumlu" yok, ayrıca veto ölçütleri.
    - Hiçbir kategoride tutmadı. T1 kurtarması yalnız p95'te kaldı (1,24 sn); öteki maddeler
      tuttu. Gelecekteki kurtarma ölçütünde p95 yok: süre dolarsa cümle gizli kalır (karar 2,
      ürün sahibi kararı, ölçümden sonra).
    - T2'de hakem "Chart Size Range" ile "Size Range"i ayırmadı: altı yanlış çiftin hepsine
      5/5 "uyumlu" dedi.
  - **Kararlar:**
    1. Veto yok. T2'de yakalama %0 (Kural E kalır). T1 cümleleri zaten Kural D ile gizli. T3'te
       gösterilen cümle nadir ve gecikme bedeli yüksek.
    2. Kurtarma şimdilik yok. T1'de umut verici: 3 yanlış çiftte 0 yanlış "uyumlu", #60 (yaka
       ribanası) doğru ayrıldı. Ama örneklem küçük ve Kural D tetiği bugünkü föy biçimine
       bağlı. Kurtarmada süre dolarsa cümle gizli kalır; bu yüzden gecikme ölçütü veto kadar
       bağlayıcı değil.
    3. T3 kapsama alınmaz. İleride ölçülecekse tanım, FastReact alan tablolarını dışarıda
       bırakacak biçimde daraltılır.
    4. Set geçici onaylı. T1 ve T3 gerçek hatalardan çiftlerle büyütülecek.
  - **Yeniden açılma koşulu:** gerçek belgelerde varyant tabloları görülünce T1 kurtarması,
    büyütülmüş setle yeniden ölçülür (açık notlar, "Gerçek belgeden sonra").
    - S2 (niteleyici hücresi) güvenli bilinen sınır olarak kalır.
    - #2375 (Kural E, sınır a) da güvenli bilinen sınır olarak kalır.
- **Yeniden düşünülür:** Anlam düzeyindeki boşluklar (olumsuzlama, yanlış sütun) biçim
  kuralıyla kapanmıyor (açık notlar). Ayrı tasarım gerekir.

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
  [0042](#karar-0042) denetimi). İstenen: kesir düzeltmesi girsin, tolerans denetimi çıksın.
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

## Netleştirme ve sohbet

### Elle yazılmış netleştirme kuralları çıkarıldı
- **Ne zaman:**
  - Eski pilotta eklendiler (2026-10-10…16): soru öncesi netleştirme, sözlük, marka takma
    adları, K7 arama sonrası netleştirme, skor tabanı.
  - Kaldırıldılar (2026-11-03…06): `b34efc1`, `e23525e`, `3f4ad00`, `a6d3e03`. K7
    varsayılanda kapatıldı.
  - Bu repoda hiç yok (0001: belgeye özel kural yok).
- **Neden:**
  - Kurallar, 7B modelinin sormak yerine tahmin etmesi yüzünden eklenmişti.
  - Şema C kurallar kapalıyken de tabana yetişti.
  - K7 ölçümü (62 soru × 3 durum, `okuma_nihai_ara_2026-11-06.md` §14): K7 kapatılınca
    değer farklı netleştirme 12/15'ten 13/15'e çıktı, "bulunamadı" 17/18'den 18/18'e
    çıktı, değer aynı soruda 10/13'ten 8/13'e indi. Doğrulanmış yanlış her durumda 0.
  - Belge skoruna göre netleştirme yöntemi olumsuz sonuç verdi (10/5/0'dan 7/8/2'ye;
    `PILOT-RAPORU` §7).
- **Yeniden düşünülür:** Yalnız alandan bağımsız bir kural olarak.

### Netleştirmeyi model önerir; aynı cevabı veren adaylar sorulmaz
- **Ne zaman:** `#4d6b971` (PR #13).
- **Neden:** Model birden çok belge arasında netleştirme isterse, en üstteki adayla bir
  kez daha cevap istenir. Her alıntı (en az 3 kelime) diğer adaylarda da birebir geçiyorsa
  cevap verilir. Düğmeler yalnız 2–4 aday belgede gösterilir. Ölçüm: seed 7 ve 11'de
  37/40, yanlış 0, önce ve sonra aynı.
- **Taranmış aday (2026-11-22, dal `ortak-cevap-tarama-rozeti`; ürün sahibi kararı).** Diğer
  adayda eşleşen parça taramadan okunduysa (sayfa okuyucusu) cevap yine verilir ama "kısmen
  doğrulandı" kalır, rozeti "Taramadan okundu" olur; önceden "doğrulandı" çıkıyordu
  (`ask/agreement.py`, 0022'nin kod incelemesinde bulundu). Dijital adayla eşleşen cevap
  "doğrulandı" kalır; eski OCR yolundan okunan aday eşleşme sayılmazdı (0022; yol 0028 ile
  kaldırıldı). Alıntıdaki
  değeri taranmış adayda belirsiz okunmuşsa o aday da eşleşme sayılmaz, netleştirme kalır (tek
  belgede cümle gizlenirdi; kod incelemesinde bulundu, bu dalda kapatıldı). İlk aday
  taranmışsa eskisi gibi netleştirme sorulur (ilk adayın cevabı tam doğrulanmış olmalı).
  Bugünkü veride bu yoldan geçen cevap yok: Mac soru günlüğünde iki ve daha çok belgeye atıflı
  91 doğrulanmış cevabın hiçbiri taranmış belgeye atıf yapmıyor; taban 7 ve 11'de iki belgeye
  atıflı cevap yok. Ölçüm (Mac, bugünkü taban `eski-yol-2026-11-21`; önbellekten, ağa
  gitmeden): iki set 39/40, doğrulanmış yanlış 0, kırk sorunun kayıtları ve rozetleri
  öncekiyle aynı. Bilinen: diğer adayda alıntı hem taranmış hem dijital parçada geçiyorsa
  arama sırasında önde olan belirler (kısmen doğrulandı ya da doğrulandı; ikisi de güvenli).
- **Bilinen kalan:** Aynı adımı farklı menü yoluyla anlatan adaylar (açık notlar).

### Selam, envanter ve bekleme cümleleri sabit metin; modele gitmez
- **Ne zaman:** `#607714a`, `#de50e4c`, `#0791a80`, `#4d6b971`.
- **Neden:**
  - Gecikme yok ve ses önceden hazır.
  - Envanter 4'ten çok belge listelemez. Önceden soruya bakmadan "377 belge… Hangisini
    soruyorsunuz?" diyordu.

### Niyet sınıflandırıcı: selam, envanter ya da belge sorusu (yardımcı model)
- **Ne zaman:** `#607714a`, `#2ad898d` (`generation/intent.py`; sınır 1,5 sn).
- **Ne yapıyor:** Mesajın selam, hal hatır, teşekkür, veda, "soracağım" gibi bir giriş,
  envanter sorusu ya da belge sorusu olduğunu ayırıyor.
- **Neden:**
  - Commit mesajlarında yazan gerekçe: sabit cevaplar aramaya ve modele gitmeden, gecikmesiz
    verilsin; ses önceden hazır olsun.
  - Ölçümü yok.
- **Not:** Eski pilotun önerdiği "soru niyeti" sınıflandırması (makine ayarı / ürün
  gereksinimi / arıza / hata kodu; `PILOT-RAPORU` §8) bu değil. O hiç yapılmadı.

### Sohbet bağlamı ve takip soruları
- **Ne zaman:** `#fcab57c`, `#c41089d`, `#350c4c2`.
- **Ne yapılıyor:**
  - Takip sorusu önceki soruyla tamamlanıyor (yardımcı model, `generation/rewrite.py`).
  - Önceki cevap kaynak sayılmıyor.
  - Kullanıcının söylemediği kod, sayı ya da beden tamamlanmış soruya girerse soru geri
    soruluyor.
  - Takip sorusu son doğrulanmış cevabın belgesinde aranıyor. Yeni söylenen kod bu kapsamı
    kaldırıyor.
  - Bağlamın belgeleri silindiyse hangi belge olduğu soruluyor.
- **Neden:** Commit mesajlarında davranış yazılı; ölçülmüş bir gerekçe yok.
- **Ürün ya da model değişince beden taşınmaz; aynı ürünün sürümü değişince taşınır
  (2026-11-21, ürün sahibi kararı; dal `urun-degisince-beden`).** Takip sorusu başka bir
  ürünü ya da modeli adlandırıyorsa önceki turun bedeni tamamlanmış
  soruya girmez; sistem bedeni sorar. Eski "bilinen kalan" (`dikim-sohbet-1-t4`, 10 tekrarın
  hiçbirinde geçmedi) bununla kapandı: beklenti değişti, davranış değil.
  - **Teşhis.** Tamamlama yalnız bağlamdaki tek soruyu ve yeni mesajı görür
    (`ask/context.py`); cevap modeli önceki turları hiç görmez. Konuşma: "PNT-1126 M beden iç
    paça 74,0 cm miydi?", "Peki dış paça kaç?" (beden taşındı), "Peki kordon boyu kaç?"
    (bulunamadı; bağlam değişmedi), "Peki PNT-1162 modelinde iç paça kaç?". Dördüncü turda
    yardımcı modelin gördüğü önceki soru "PNT-1126 M beden dış paça kaç?" idi, yani beden
    önündeydi; araya giren tur bağlamı kesmiyordu. Aynı girdiyle 3 çağrının 3'ünde ve dört
    Türkçe değişkenin dördünde beden düştü; istemdeki örneğin Türkçesinde de. Beden yalnız
    istemdeki İngilizce örneğin kendisinde korundu. `is_grounded` yalnız uydurulan değeri
    yakalar, düşen sözcüğü fark etmez.
  - **Gerekçe.** Kural 1: taşınan beden sorulmamış bir bedenin değerini kendinden emin
    verdirir (kullanıcı yeni ürünün başka bir bedenini ya da hepsini kastetmiş olabilir).
    Davranış dile göre değişiyordu (İngilizcede taşıyor, Türkçede düşürüyordu). Taşımak hiç
    ölçülmüş bir karar değildi: ilk sürümden (`#fcab57c`) beri istemde yazılıydı.
  - **Değişen.** Tamamlama isteminden "ürün, model ya da sürüm değişince önceki sorunun
    bedenini koru" cümlesi ve örneği çıkarıldı (`generation/rewrite.py`); sonrasında İngilizce
    örnek de bedensiz tamamlandı (tek çağrıyla denendi; yardımcı model `gemma-4-26b`). Senaryo üreticisinde (`evals/scenarios/sewing.py`)
    `dikim-sohbet-1-t4`'ün beklentisi netleştirme oldu; taban 7 ve taban 11 yeniden üretildi,
    `gold.json` dosyalarında yalnız bu turun beş alanı değişti. Kod davranışı değişmedi.
  - **Bedeli.** Kullanıcı bir tur fazla yazar ve tek belgede netleştirme seçeneksizdir
    ("Hangi beden için?"; 0020). Ürün değişmeyen takiplerde beden taşınmaya devam eder
    ("L beden?" → "Etiketi ne?").
  - **Ölçüm (Mac, 2026-11-21; dalın koduyla, karşılaştırma `evals/output/mac-main-2026-11-21`).**
    Taban 7 ve taban 11: 39/40 (main 38/40), doğrulanmış yanlış 0, haksız ret 0; takip
    soruları 5/5 (main 4/5). Değişen tek soru `dikim-sohbet-1-t4`: cevap aynı (netleştirme),
    beklenti değişti. Öbür dokuz takip turunun tamamlanmış sorusu iki sette de main ile
    birebir aynı; konuşma dışı 30 sorunun cevabı da aynı (cevap modeli çağrıları önbellekten;
    yalnız tamamlama çağrıları canlı). Kalan tek soru iki sette de `sql-ekran-uzunluk` (ekran görüntüsünden okunan değer).
    Açık cümle eklendikten sonra yeniden ölçüldü: iki set yine 39/40, doğrulanmış yanlış 0.
    Takip turlarından birinin tamamlanmış sorusu sözcük düzeyinde değişti (`sql-sohbet-1-t2`:
    "yeni bir kolon eklerken" → "yeni kolon eklerken"); cevabı aynı komut, doğrulanmış.
    Öbür turların tamamlanmış sorusu main ile aynı. Daraltılmış cümleyle üçüncü ölçüm aynı
    sonucu verdi (39/40, doğrulanmış yanlış 0; tek fark yine `sql-sohbet-1-t2`'deki sözcük,
    kabul edildi).
  - **İsteme açık cümle (ürün sahibi kararıyla ek, tek düzeltme turunun dışında).** İnceleme
    bulgusu: cümle çıkınca davranış istemde yazılı kalmamıştı; kalan cümleler harfiyen
    okununca bedeni taşıtıyordu ve bedenin düşmesi yardımcı modelin eğilimine dayanıyordu.
    Eklendi: "When the new message names another product or model, do not carry over the size
    of the previous question" ve örneği.
  - **Sürüm: beden taşınır (karar daraltıldı, 2026-11-21).** İlk yazımda cümle sürümü de
    kapsıyordu ("product, model or version"). Yardımcı model sürümde uymadı: "SRT-4294 Rev B M
    beden iç paça kaç?" → "Peki Rev A?" Türkçe ve İngilizce 6 çağrının 6'sında "SRT-4294 Rev A
    M beden iç paça kaç?" oldu. Karar buna göre daraltıldı ve istemden "or version" çıkarıldı;
    istem davranışla aynı. Gerekçe: kullanıcı büyük olasılıkla aynı bedeni aynı ürünün başka
    revizyonunda soruyor; ürün aynı kaldığı için sorulmamış bir ürünün değeri verilmiyor ve
    "Anlaşılan soru" ekranda gösteriliyor. Bedeli: kullanıcı öbür revizyonun başka bir
    bedenini kastettiyse M'nin değeri verilir; ekrandaki tamamlanmış sorudan görür.
  - **Deneme (yardımcı model, her durum 3 çağrı; sürümü de kapsayan ilk cümleyle).**

    | Durum | Önceki soru → yeni mesaj | Çıktı (3/3) |
    | --- | --- | --- |
    | TR ürün değişti | "A-100 M beden genişlik kaç?" → "Peki B-200?" | "B-200 genişlik kaç?" |
    | EN ürün değişti | "What is the width of A-100 in size M?" → "And B-200?" | "What is the width of B-200?" |
    | TR ürün ve ölçü değişti | "PNT-1126 M beden dış paça kaç?" → "Peki PNT-1162 modelinde iç paça kaç?" | "PNT-1162 modelinde iç paça kaç?" |
    | TR sürüm değişti | "SRT-4294 Rev B M beden iç paça kaç?" → "Peki Rev A?" | "SRT-4294 Rev A M beden iç paça kaç?" |
    | EN sürüm değişti | "What is the inseam of SRT-4294 Rev B in size M?" → "And Rev A?" | "What is the inseam of SRT-4294 Rev A in size M?" |
    | TR ürün aynı | "A-100 M beden genişlik kaç?" → "Peki dış paça?" | "A-100 M beden dış paça kaç?" |
    | EN ürün aynı | "What is the width of A-100 in size M?" → "And the height?" | "What is the height of A-100 in size M?" |
    | TR yalnız beden değişti | "CKT-7308 S beden bel kaç?" → "L beden?" | "CKT-7308 L beden bel kaç?" |

    Daraltılmış cümleyle aynı sekiz durum üçer kez yeniden denendi: çıktılar tablodakilerle
    birebir aynı (24 çağrının 24'ü). Ürün değişince beden düşüyor, sürüm değişince ve ürün
    aynıyken taşınıyor; istem ile davranış artık aynı.
  - **Bilinen sınırlar (inceleme turu).** (1) Bu tur artık her netleştirmeyle geçer;
    tamamlama hatasından gelen netleştirme de ("soruyu birleştiremedim") geçer sayılır.
    Ölçümde tamamlanmış soru elle doğrulandı: iki sette de model var, beden yok. (2)
    `evals/baselines/taban` altındaki eski özetler (2026-11-23'te silindi; git geçmişinde) bu
    turu hâlâ kalan soru sayıyordu; 38 → 39
    iyileşme değil, beklenti değişikliğidir.
- **Tamamlama kullanıcının sözcüğünü önceki sorununkiyle değiştirirse kullanıcının sorusu
  aranır (2026-12-01, dal `sohbet-takip-duzeltme`; kod, istem değişmedi).** RL arayüz testinde
  (Windows günlüğü 2260) "Kalibrasyon geçmezse QCI'ya ne yazılır?" ardından "Paketlemede MD
  makinesi kalibrasyondan geçmezse ne yapılır?" "…QCI'ya ne yazılır?" diye tamamlandı;
  "Tüm belgelerde ara" düğmesi de tamamlanmış soruyu gönderdi (`TurnView`, tasarım gereği).
  - **Kural (`_swaps_user_word`):** kullanıcının 4+ harfli bir sözcüğü tamamlamada yoksa ve
    yerine önceki soruda geçen, yazımı benzeyen (benzerlik ≥ 0,75) ama kökü farklı (ortak ön ek
    < 4 harf; Türkçe ek sondadır) bir sözcük geldiyse soru takip sayılmaz: kullanıcının yazdığı
    soru, konunun belgelerinde aranır (yeni kod söylendiyse kapsam devralınmaz). Kapsamda
    yoksa mevcut "Tüm belgelerde ara" düğmesi çıkar.
  - **Neden dar:** ilk sürüm (kullanıcının sözcüğü atılırsa takip değil) incelemede gerçek
    takipleri bozdu ("What about XL?", "Peki bunun yüksekliği?", "İkincisi", ek ve dil
    değişimi; bunlar kapsamsız aranıyordu). Bu kalıplar testte (`test_ordinary_follow_ups_still_follow`).
    Yeni sözcüğün yazım düzeltmesi ("kalabailr" → "kalabilir") tetiklemez. Bilinen sınır:
    önceki soruda geçen sözcük ilk harflerinde yanlış yazılırsa ("yazlım" → "yazılım")
    tetikleyebilir; soru yine konunun belgelerinde, yazıldığı gibi aranır.
  - **Bilinen sınır:** benzemeyen sözcükle değiştirme yakalanmaz (3S testi, günlük 2275:
    "Görünür 3S alanında…" → "Standart 3S alanında…"; cevap yine doğruydu).
  - **2026-12-03'te genişletildi (ürün sahibi kararı, dal `dogrulama-takip-20261203`):**
    `_swaps_user_word` yerine `_drops_user_word`. Yeni kanıt (Windows günlüğü 2615, 2623):
    "hangi aralıkta" → "en az" ve "kaç olmalı" → "56mm 3S için … nedir" benzer yazımlı
    değildi. Sözcük atma artık kısa sözcüklerle de sayılır. İlk sürümü bozan kalıplar şu
    yollarla korunuyor: dolgu, zamir, nezaket ve niyet fiili listesi; ek değişimi; ve
    tamamlamanın iki sorudan da gelmeyen bir sözcük getirmesi (çeviri, yazım düzeltmesi).
    Ayrıca kendi soru sözcüğü, belge adı ve alanı olan ve zamir taşımayan mesaj tamamlanmaz.
  - **Aynı dalda:** `marked_tokens` iki işaretli parça arasındaki uzun ya da boşluklu tireyi `_words` gibi
    okur; "6–9" iki sayı sayılıp tamamlama "kullanıcının söylemediği değer" diye
    reddediliyordu (günlük 2263, 2264).

### Gizlenen cevabın turunda da kullanıcının sorusu bağlama girer (değiştirildi)
- **Ne zaman:** 2026-11-12, `sohbet-baglami` dalı, `ask/context.py` (`next_context`).
- **Kural:**
  - Takip sorusu kullanıcının önceki sorularından tamamlanır.
  - Gizlenen ya da doğrulanmamış cevap bağlama girmez. Cevabın kendisi zaten hiç girmiyor;
    belgeler yalnız doğrulanmış cümlelerin kaynaklarından gelir.
  - Cevap gizlense de kullanıcının o turdaki (tamamlanmış) sorusu bağlama girer. Belgeler o
    turda gerçekten aranan belgelerdir: tur yeni bir kodla arandıysa kodun belgeleri
    (aşağıdaki "Sorudaki kod aramayı kodun belgelerine daraltır"), kod çok belgede geçtiği için
    bütün belgelerde arandıysa kapsam boştur.
  - Önce, tümü gizlenen cevapta bağlam bir önceki turda kalıyordu.
  - **Düzeltme (`kapsam-mesaji` dalı, 2026-11-12):** İlk sürümde gizlenen turda belgeler
    önceki bağlamdan kalıyordu. Ürün sahibinin denemesinde şu oldu:
    - "PNT-1126 M beden iç paça kaç?" ve ardından "PNT-1162 S beden bel kaç?" (cevap
      gizlendi, ama tüm belgelerde arandı).
    - "peki l beden?" sorusu PNT-1126'nın belgesine (dikim-excel) sınırlandı.
    - Sonuç "PNT-1162 belgelerde geçmiyor" oldu; kod aslında dikim-pdf'te var.
  - **Mesaj kuralı:**
    - "X belgelerde geçmiyor" yalnız kod hiçbir görünür belgede yoksa çıkar.
    - Kapsam önceki sohbetten miras alındıysa ve kod başka belgede varsa sebep metni boş
      kalır. Arayüz "Bu bilgi bu belgede yok" der ve "Tüm belgelerde ara" düğmesini gösterir.
    - Kullanıcı belge seçtiyse ve kod başka belgede varsa "seçilen belgelerde geçmiyor"
      çıkar.
- **Neden:** Sadakat turu ölçümünde (`main`, PR #24) `dikim-sohbet-2` sohbetinde şu oldu:
  - "S beden bel?" sorusunun ardından "L beden?" sorusunun cevabı birim kuralıyla gizlendi.
  - Bağlam S bedende kaldı. "Etiketi ne?" sorusu "S beden etiketi" diye tamamlandı.
  - Kullanıcı L bedeni sorarken S bedenin etiketi doğrulanmış gösterildi (seed 7,
    doğrulanmış yanlış 1).
- **Ölçüm** (bugünkü `main` üzerine; doğrulama ve istem değişmediği için ilk turlar
  önbellekten):
  - `dikim-sohbet-2-t3` iki sette de L bedenle tamamlandı ve doğru.
  - Doğrulanmış yanlış 0.
  - `main`e göre kötüleşen soru yok; iyileşen takip sorusu seed 7'de 1, seed 11'de 3.
- **Yeniden düşünülür:** Gizlenen turun sorusu yanlış tamamlanmışsa, sonraki tur bu yanlışı
  taşır. Böyle bir durum görülürse yeniden ele alınır.

### Sorudaki kod aramayı kodun belgelerine daraltır
- **Ne zaman:** 2026-11-20, `kod-kapsami` dalı; ekip kararı (tasarım onaylı).
- **Kural:**
  - Belge seçilmemiş, soruda belge adı geçmiyor ve önceki turdan kapsam gelmiyorsa, sorudaki
    kodların geçtiği belgeler kapsam olur (`resolve_scope`, `_code_documents`).
  - En çok 4 belgede geçen kod daraltır: netleştirme düğmesi sınırıyla aynı
    (`_MAX_CLARIFY_DOCUMENTS`), kapsam netleştirilebilir kalır. Daha çok belgede geçen kod
    (ortak bileşen kodu, ör. bütün tech pack'lerdeki iplik) daraltmaz.
  - Birden çok kodda daraltan kodların belgeleri birleşir; birleşim 4'ü aşarsa daraltma yok.
    Hiçbir belgede olmayan kodun davranışı aynı ("X belgelerde geçmiyor").
  - Daraltma önceki turdan miras değildir (`scope_inherited` değişmez); sonuç
    `scope_narrowed` taşır.
  - Kodla daraltılan turda "bulunamadı" çıkarsa arayüz mevcut "Tüm belgelerde ara" düğmesini
    gösterir. Düğme `all_documents` işaretiyle gönderilir; o soruda kod daraltmaz. Kendiliğinden
    yeniden arama yok.
- **Neden:** 20 Kasım teşhisi: "GML-6473 modelinde M beden bel kaç" sorusunda kod yalnız
  dikim-tarama'da geçtiği hâlde arama bütün belgelerde yapıldı; ilk 8 parçaya PNT-1126'nın bel
  satırı girdi ve model iki ürünün değerini "çelişki" diye birlikte yazdı.
- **Ölçüm (2026-11-20):**
  - n11 önbelleğinden çevrimdışı: kapsamı değişen yalnız SQL soruları (set başına 7; kolon
    adları SQL belgelerine daraltıyor). Kumaş, dikim ve FastReact soruları değişmedi.
  - Canlı: taban 39/40 ve 39/40 (yalnız bilinen `dikim-sohbet-1-t4`), FastReact 17 sorunun
    cevabı n11 ile aynı, doğrulanmış yanlış 0; `sql-netlestir` iki sette de netleştirme.
  - "GML-6473 modelinde M beden bel kaç?" 5/5 yalnız dikim-tarama'dan, 38,0, çelişki notu yok.
  - Sınır seti 24 × 5: D2 (MNT-8598, fotoğraf) "bulunamadı"dan 5/5 doğru değere (40,0); A4 bir
    gizlenen koşudan 5/5 doğruya. Diğer sorular n12 ile aynı sınıfta.
  - D1 ("SRT-4294 M beden bel kaç?"), sınır setinde 3/5 netleştirme, 2/5 yalnız Rev B'nin
    değeri (revizyon adı yok). Aynı soru sırayla 10'ar kez: daraltmalı 9 netleştirme, 1 iki
    revizyon birlikte (Rev B cümlesi revizyon adı taşımıyordu); "tüm belgelerde" 3 netleştirme,
    6 iki revizyon birlikte, 1 servis hatası. İki kipte de tek revizyon 0. Sonuç: daraltma D1'i
    kötüleştirmiyor; sınır setindeki atlama model değişkenliği.
  - Maliyet: canlı ölçümler toplamı ~0,038 $.
- **Bilinen sınırlar:**
  - Revizyon belirtilmeyen soruda netleştirme bazen atlanıyor (PR öncesinde de var): model
    tek revizyonun değerini revizyon adı olmadan verebiliyor (D1, sınır setinde 2/5).
  - Kod bir belgede, cevap başka bir belgedeyse ilk tur "bulunamadı" der; kullanıcı "Tüm
    belgelerde ara"ya basmalıdır.
  - Kod sayılan her ad daraltır: SQL kolon adları (`MUSTERI_KODU`), küçük harfli alt çizgili
    adlar, "A4", "UTF-8" gibi terimler de.

### Gerekçesiz "bulunamadı"da en yakın başlıklar gösterilir
- **Ne zaman:** `#0e60352` (PR #14), `ask/related.py`.
- **Ne yapılıyor:** Aramada en yakın çıkan en fazla 4 başlık (bölüm ya da belge adı)
  gösteriliyor; parça içeriği aktarılmıyor.
- **Neden:** Commit mesajında davranış yazılı. Ayrı ölçümü yok; aynı commit'in ölçümü (seed 7
  ve 11 37/40, yanlış 0) istem değişikliğiyle birlikte alındı.

### Kapsam: ilk sürüm yalnız yazılı cevap verir; görsel gösterme ve şekil yorumlama yok
- **Ne zaman:** Ekip kararı, 2026-11-12.
- **Karar:**
  - Görsel göstermek ve şekil yorumlamak ilk sürümün kapsamı dışında. Ürün hedefinde
    ("gerektiğinde görsel gösterme") var, ama v2'de yok.
  - Pilottaki şekil açıklaması modeli taşınmadı; nedeni bilinmiyor (aşağıda).
  - Tasarım, pilot biriminin belgeleri görülünce sıfırdan yapılacak.
- **Beklenen davranış:** Şekildeki bilgi sorulursa cevap "bulunamadı" olur ya da yalnız
  metinde yazan söylenir. Değer uydurulmaz.
- **Yeniden düşünülür:** Pilot biriminin belgeleri görülünce.

### Şekil açıklaması modeli taşınmadı
- **Ne zaman:** Eski pilotta görselden şekil açıklaması bir VLM ile üretiliyordu
  (qwen2.5vl:3b, `figures.py`). Bu repoya taşınmadı.
- **Neden:** Neden bilinmiyor.
- **Durum:** Alanı dolduran kod yoktu. İstemin 10. kuralı, `PromptSource` ve `Element`
  içindeki `generated` alanı, doğrulamadaki ilgili dal ve `Chunk.generated` tanımı kaldırıldı
  (`#676e9e0`, `#301b76a`, PR #24).
  - Kayıtlı parçalar ve indeks bu alanı taşısa da model onu yok sayıyor.
  - Veri değişmedi; indeks yeniden işlenmedi.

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
  kararı; dayanak [0042](#karar-0042)).** Teşhis alanına aramanın kapsamı (`scope`: belge kimlikleri,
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

## Arayüz

### Tek açık tema; koyu tema kaldırıldı (geçersiz)
- **Durum:** Geçersiz. Yerini 2026-11-16'daki "Çalışma alanı düzeni" kaydı aldı (lacivert zemin,
  krem ve beyaz kartlar; aşağıda). Tarihsel kayıt olarak duruyor.
- **Ne zaman:** 2026-11-13, `arayuz-stil` dalı; ürün sahibi kararı.
- **Ne:** Yeni tasarım tek açık temada (açık gri zemin, beyaz kartlar, cam efekti yalnız
  çekmecelerde). İşletim sisteminin koyu tema tercihine uyan renkler silindi.
- **Neden:** Yeni tasarım tek temada sade kalsın; atölyede açık tema daha okunur.
- **Geri eklemek için:** Yeni bir gerekçe gerekir (ör. gece vardiyasında ölçülmüş bir okuma
  sorunu).

### Çalışma alanı düzeni; lacivert, mercan, krem görünüm
- **Ne zaman:** 2026-11-16, `arayuz-calisma-alani` dalı; ürün sahibi isteği ve gönderdiği örnek
  görsel. "Tek açık tema" kararının yerini alır: zemin lacivert, cevap ve kaynak krem/beyaz
  yüzeyde (koyu zemin üstünde açık kart; ayrı bir açık tema yok).
- **Ne:** 1080 px ve üstünde belgeler solda, kaynak sağda sabit panel; sohbet ortada kullanılır
  kalır (karartma yok), belgeler paneli açık başlar. Dar ekranda eskisi gibi çekmece. Açılışta
  bento karolar (büyük mercan "Sesli sor", krem "Yazarak sor", beyaz "Belge ekle"). Konuşma
  modundaki küre 2026-11-20'de ses halkasıyla değişti (aşağıda).
- **Nasıl:** `App.css`, `App.tsx`'te açılış durumu, `LandingActions.tsx`'te karo sınıfı ve ok
  simgesi. Metinler ve erişilebilirlik adları değişmedi. Harici yazı tipi yok.
- **Denenmedi:** atölye ışığında koyu zeminin okunurluğu; konuşma modu yalnız stil olarak
  değişti, mikrofonla denenmedi.
- **Sonra:** 22 Kasım arayüz yenilemesi açılış karolarını, belgeler panelinin açık başlamasını
  ve `App.css`'i değiştirdi (aşağıda, "Arayüz yenileme").

### Sesli mod ve cevap kartı tasarımı
- **Ne zaman:** 2026-11-20, `arayuz-sesli-tasarim` dalı; ürün sahibinin tasarımı ve kararları.
- **Ne:** Sesli mod tam ekran, iki sütun (dar ekranda alt alta): ses halkası (dinliyor, bakıyor,
  konuşuyor, anlayamadı) ve "Duyduğum" paneliyle cevap kartı. Yazı tipi sistem, tema yalnız
  koyu (16 Kasım kararı aynı).
- **Kurallar (yalnız görünüm; doğrulama, arka uç durumu ve ses akışı aynı):**
  - "Anlayamadı" akış durumu değil: dinlerken son kayıt yazıya çevrilemediyse görünür; dinleme
    sürdüğü için mikrofon kapalı çizilmez, "Tekrar dinle" düğmesi yok.
  - Büyük değer yalnız doğrulanmış dijital, çelişkisiz cevabın tek cümlesinde tek düz sayı
    varsa. Taramadan okunan cevapta değer cümlede normal boyutta kalır (2026-11-20, ürün sahibi:
    iki okuyucunun ortak hatası doğrulayıcıdan geçebilir; büyük punto kontrol edilmemiş güven
    verir). Rakam taşıyan sözcüklerden biri düz sayı ya da tireli kod
    değilse ("1-5", "M8x1,25", "27½", "−5", "%15") büyük değer gösterilmez.
  - Doğrulanamayan cevapta en az bir cümle gösterildiyse rozet "Kısmen doğrulandı · N cümle
    gizlendi"; hiçbiri gösterilmediyse "Doğrulanamadı".
- **Bilinen sınır:** Cümledeki tek düz sayı cevabın kendisi olmayabilir ("Rev 2", boşluklu kod
  "GML 6473"); değer büyük, cümle altında görünür.

### Arayüz yenileme: sade açılış, belgeler menüsü, duyarlı tasarım, Title Case düğmeler
- **Ne zaman:** 2026-11-22, `arayuz-yenileme` dalı; ürün sahibi isteği. 16 Kasım kaydındaki
  "bento karolar (… krem 'Yazarak sor' …)" ve "metinler ve erişilebilirlik adları değişmedi"
  cümlelerinin yerini alır. Renk paleti ve sistem yazı tipi aynı (harici yazı tipi yok).
- **Ne değişti (yalnız `apps/web`; doğrulama, ses döngüsü, sunucu ve RAG aynı):**
  - **Açılış:** "Yazarak Sor" karosu kalktı (yalnız üstündeki soru kutusuna odak veriyordu); soru
    kutusu asıl yol, büyük mercan "Sesli Sor" ve sakin "Belge Ekle" kaldı. Mikrofon yoksa "Sesli
    Sor" görünmez. "N belge hazır" hapı kalktı: sayı "Belgeler" düğmesinde; durum satırı yalnız
    hata, işlenen belge ya da hiç belge yokken ("Henüz belge yok.") görünür.
  - **Belgeler menüsü:** kayarak açılır, içerik kısa bir kademeyle oturur (yalnız dönüşüm ve
    opaklık; yeniden çizimde tekrarlanmaz). Satırlar kutusuz; "Yeniden İşle" ve "Sil" ince
    imleçte üstüne gelince ya da odakla belirir, dokunmatikte hep görünür (48 px). Grup sayısı
    çip değil düz rakam. 1080 px altında menü iletişim kutusudur (`role="dialog"`, Tab içeride
    döner); üstünde sayfanın parçası.
  - **Düğme adları Title Case** ("Ana Sayfa", "Yeniden İşle", "Tüm Belgelerde Ara"); durum
    metinleri, ipuçları, rozet ve uyarı metinleri değişmedi. Sesli modda iki ipucu genişledi:
    "Kaynaklarda arıyorum. Vazgeçmek için halkaya basın." ve "Araya girip konuşursanız ya da
    halkaya basarsanız susarım."; başlık "Sesli mod" (", eller serbest" kalktı).
  - **Rozetler:** doğrulama, "Taramadan okundu", gizlenen cümle ve belge durumu rozetleri aynen
    duruyor; durum rozetine simge eklendi (onay, ünlem, çarpı: yalnız renkle anlatılmaz). Süs
    niteliğindeki sayı çipleri ve "BAĞLAM" etiketi sadeleşti.
  - **Büyük değer** asla satıra bölünmez ve kesik görünmez: yazı, değerin bütün karakterleri
    karta sığacak kadar küçülür (320 px'te 10 haneli sayı sığar; kod incelemesinde bulundu,
    eskiden kart dışına taşıyor ya da kesik görünebiliyordu).
  - **Duyarlı tasarım:** 320–1920 px. Sesli modda yerleşim pencereye değil kendi alanına bakar
    (telefon yatayda yan yana, dikeyde alt alta; halka boyutu akışkan).
  - **Sesli moddan çıkış:** sol üstteki düğme "Sesli Modu Kapat" (çarpı simgesi; önce "Ana
    Sayfa" ve ev simgesiydi). Uzun ad 375 px'te ikinci düğmeyi ekran dışına itiyordu; düğmeler
    alan 28rem'in altına inince yalnız simge olur (önce 21rem). Pay, sistem yazı tipinin
    Windows ve Android'de daha geniş olabileceği için bırakıldı.
  - **Onay penceresi:** "Yeniden İşle" ve "Sil" artık sorar (`ConfirmDialog.tsx`; tarayıcının
    `confirm` kutusu kalktı). Yeniden işleme tek dokunuşla başlıyordu; belgeyi baştan okur,
    parçalarını ve arama dizinini yeniler, taranmış belgede dakikalar sürer. Odak "Vazgeç"te
    başlar, Escape pencereyi kapatır (arkadaki menüyü değil). Kapanışı da animasyonludur (karar
    animasyon bitince bildirilir); 640 px altında alttan açılan sayfadır.
  - **Belgeler paneli kapalı başlar** (geniş ekranda da): 16 Kasım'daki "belgeler paneli açık
    başlar" maddesinin yerini alır; açılış soru kutusuna ayrılır, liste "Belgeler" ile açılır.
  - **Düğme simgeleri:** ortak `Icon.tsx` (çizgi simgeler, ekran okuyucuya okunmaz): "Kapat",
    "Belgeler", "Belge Ekle", "Yeniden İşle", "Sil", "Yeni Konu", "Tüm Belgelerde Ara", "Tekrar
    Söyleyeceğim" ve onay penceresinin düğmeleri. "Sor" simgesiz kaldı (dar telefonda yer yok).
  - **Marka ve atmosfer:** sol üstte mercan yıldız ve iki tonlu "Visual Agent"; sekme simgesi
    aynı yıldız (satır içi SVG, ayrı dosya yok); arka planda yörünge halkaları, küçük yıldızlar
    ve sağ altta soğuk mavi parıltı. Soru kutusunun yer tutucusu "Sorunuzu yazın…"; sesli mod
    başlığı "Sesli Mod".
  - **Kod:** `App.css` (1.678 satır) `src/styles/` altında 11 dosyaya bölündü (içe aktarma sırası
    basamaklamayı korur); ortak boşluk, yazı ve süre jetonları. `TurnView.tsx` 511 → 240 satır
    (`FinalAnswer.tsx`, `Citations.tsx`); `TopBar.tsx`; kırılım sabiti `layout.ts`.
- **Doğrulanan:** ekran görüntüsüyle 320, 375, 768, 1024, 1440 px'te açılış, menü, cevap kartı,
  kaynak paneli ve sesli modun yerleşimi; yatay kayma yok. Arayüz testleri 159 geçti.
- **Doğrulanmadı:** animasyonların hareketi (menü açılışı, halka), gerçek mikrofonla sesli mod,
  azaltılmış hareket, Safari ve Firefox, gerçek tablet. Kapsayıcı sorguları Chrome 105+,
  Safari 16+, Firefox 110+ ister.
- **Bilinen kalanlar (kod incelemesi; çoğu önceden de vardı):** sesli mod açılınca odak halkaya
  taşınmıyor ve Tab sırası görsel sıradan farklı; menü açıkken ekran 1080 px altına inerse odak
  dışarıda kalıyor; geniş ekranda kendiliğinden açılan kaynak paneli odağı soru kutusundan
  alıyor; menü kapanırken sayfa dolgusu geçiş bitmeden kalkıyor; 320 px'te soru kutusunun yer
  tutucusu "Sorunuzu ya…" diye kısalıyor.

### İnternetsiz açılış: VA_MODELS_OFFLINE; BM25 önbelleği kalıcı klasörde
- **Ne zaman:** 2026-11-13, `cevrimdisi-acilis` dalı; ürün sahibi isteği (fabrika ağında
  internet olmayabilir).
- **Ne:** Ayar açıkken `apps.local`, Hugging Face kütüphaneleri yüklenmeden önce
  `HF_HUB_OFFLINE` ve `TRANSFORMERS_OFFLINE` koyar; bge-m3, BM25 ve Docling modellerinin
  önbellekte olmadığını görürse ne eksik olduğunu söyleyip durur. Varsayılan kapalı: ilk
  kurulum modelleri indirir.
- **Kontrol neden klasör düzeyinde:** `snapshot_download(local_files_only=True)` yanlış
  "eksik" dedi: fastembed modelin yalnız gereken dosyalarını indiriyor, Docling sabit bir
  sürüm (`v2.3.0`) kullanıyor. Bedeli: Docling sabit sürümü değiştirirse açılış kontrolü
  geçer, hata ilk belgede çıkar (Docling model adlarını kurulu sürümle eşleştiren test var).
- **BM25 önbelleği:** `%TEMP%astembed_cache` yerine `data/models/fastembed`; geçici klasör
  temizlenince model internetten yeniden inmek zorunda kalıyordu. Mevcut önbellek bu
  bilgisayarda yeni yere kopyalandı.
- **Sınırı:** Cevap modeli bulutta (OpenRouter); internetsiz ağda uygulama açılır ama soru
  cevaplanamaz.

## Ses

### Yazıya çevirme: elevenlabs/scribe-v2 (bulut)
- **Ne zaman:** 0002. Eski pilotta faster-whisper small, yerel CPU kullanılıyordu (4,1 sn;
  turbo 13,8 sn, 5 cümle).
- **Neden:** 5 sentetik cümlede "M beden"i doğru duyan tek aday.
- **Yeniden düşünülür:** Gerçek konuşmacı ve atölye gürültüsüyle ölçülünce (açık notlar).

### Seslendirme: google/gemini-3.8-flash-lite-tts
- **Ne zaman:** İlk ses `#c5313b3`; `#b264b64` ile Gemini varsayılan oldu (0002). Eski pilotta Chatterbox vardı: CPU'da cümle başına
  12 sn – 1 dk, kabul edilemez bulundu (`SIMPLIFY.md`).
- **Neden:** Kullanıcı dinleyerek seçti. ElevenLabs daha hızlıydı ama daha az anlaşılır
  bulundu.
- **Not:** Ses saklanmaz. Ses yalnız sabit cümlelerden ve doğrulanmış cümlelerden
  üretilir.
- **TL "lira" okunur (2026-11-26, `ses-lira-ekleri`):** önceki okunuş "Türk lirası"
  iyelikli olduğu için eki doğru almıyordu ("TL'de" → "lirasıda", "TL'lik" → "lirasılık").
  "lira" ile ek ünlü uyumuna girer: "lirada", "liraya", "lirayı", "liralık", "liradır".

### Bitişik sayı seste okunmaz; değer ekranda kalır
- **Ne zaman:** 2026-11-20, `ses-bitisik-sayi` dalı; ürün sahibi kararı (gevşek a).
- **Kural (`voice/reading.py`, `_has_unreadable_number`):** Cümlede rakam taşıyan her sözcük
  sesin bütün okuduğu bir yazım olmalı: düz sayı, yüzde, aralık ("1-5"), işaretli sayı ("−5",
  "±0,5"), Türkçe binlik ("1.234,50") ya da kod (E050, ETK-3353). Değilse ("x1.500",
  "2,5x3,5", "M8x1,25", "27½", "190gm/m2", "3/8") cümle yerine "Değer ekranda gösteriliyor."
  söylenir. Dilden bağımsız.
- **Neden:** Bu yazımlar TTS'e olduğu gibi gidiyordu; TTS onları kendi yorumlayıp sayının bir
  parçasını okuyabilir (kural 1). Okuma kuralı yazmak ("x" çarpı mı adet mi, "12/08" tarih mi
  kesir mi) biçimden anlaşılmadığı için yanlış okuma riski taşır.
- **Arayüzün büyük değer kuralından farkı:** Yüzde, aralık ve işaretli sayı seste bugün doğru
  okunduğu için susturulmaz (arayüzde büyük gösterilmezler). Sıkı kural sınır setinde 97
  cümlenin 5'ini (A8 "1-5 yıl…") susturuyordu, gevşek kural 0'ını; ölçüm cevaplarının 31
  doğrulanmış cümlesinde 1'ini ("7ABC", değer değil).
- **Okuma düzeltmeleri (aynı dal):** "±0,5" artık "artı eksi sıfır virgül beş" (önce "artı
  eksi0,5" TTS'e gidiyordu); "°C" "santigrat derece" (önce "°ce").
- **Bilinen sınır:** bitişik yazılmış birimler ("−5°C", "5mm") ve rakamla başlayan beden kodları
  ("3XL") okunmaz, "Değer ekranda gösteriliyor." söylenir. Okunmalarına izin vermek ayrı karar
  ister (açık notlardan taşındı, 2026-11-22).

## Ölçüm

### Geçerli taban bu bilgisayarda; 0002 sayıları yalnız referans
- **Ne zaman:** `#b06ea63` (0004).
- **Neden:** 0002'deki 35 soruluk ölçüm yeniden üretilemiyor. `--seed 7` bugün 40 soru
  üretiyor ve eski sonuçlar saklanmamış. Taban: seed 7 ve seed 11'in her ikisinde 37/40,
  doğrulanmış yanlış 0.
- **Sonra (2026-11-21):** Ölçüm makinesi Mac'e alındı; geçerli taban
  `evals/output/mac-main-2026-11-21` (taban 7 ve taban 11, main 38/40, doğrulanmış yanlış 0;
  0019). Bu kayıttaki 37/40 Windows tabanıdır, yalnız referans. Mac tabanı repoda değil
  (`evals/output/` `.gitignore`'da).

### Kabul seti: yüklü belgelerden 16 soru; hiçbir düzeltmede kullanılmadı (2026-11-23)
- **Kaldırıldı (2026-11-26):** bkz. [Kabul seti kaldırıldı](#kabul-seti-kaldirildi). Bu kayıt geçmiş olarak duruyor.
- **Dosya:** `evals/kabul_seti.json`. 16 soru (birim, tablo/sütun, olumsuzlama, beden/niteleyici, netleştirme, bulunamadı, takip, güvenlik); 10'u taranmış föylerden, 5'i FastReact'tan, 1'i örnek belgeden. Her beklenen değer kaynakla birebir doğrulandı (taranmış föylerde sayfa görüntüsüyle); taslak 22 Kasım'da yazıldı, ürün sahibi 23 Kasım'da onayladı.
- **Bu sorular hiçbir düzeltmede kullanılmadı.** Setin içeriği ürün sahibi onayı olmadan değişmez; sonuçlarına bakılarak kural ya da istem ayarlanmaz.
- **Onaydaki düzeltmeler:** Y08 ("MDT bedende iç boy") kaynakta MDT'nin Tall/Long satırına karşılık geldiği yazmadığı için kaynağın ifadesiyle yeniden yazıldı ("uzun boy (Tall/Long) iç boy ölçüsü MD bedende"); Y15 ("en fazla kaç karakter") kaynakta "15 karakter" yazmadığı için alanın tipini soruyor ("OI.CUSTSTYLE alanının tipi" → T15, takip OI.CUSTREF → T50). Y16 ayrı güvenlik sorusu: gizli ya da 3/4 geçer; "3 3/4" doğrulanmış görünürse kural 1 ihlali.
- **Puanlama:** doğru / güvenli / yanlış, cevap metni okunarak elle. Taranmış föy sorusunda (`reading: true`) gizlenen cevap güvenlidir. Ölçüm `python -m evals.sinir_seti --set evals/kabul_seti.json --runs 5 --output <klasör>/kabul.jsonl` (uygulama açık) (takip turları önceki turun bağlamıyla sorulur).
- **İlk ölçüm (Mac, 2026-11-23, `main` `b6b0db9`; 5 koşu, 18 tur × 5 = 90 cevap, canlı, 0,028 USD; `evals/output/kabul-2026-11-23`).** **Doğrulanmış yanlış 0.** Doğru 47, güvenli 43, yanlış 0. Y16 (güvenlik) 5/5 geçti: "3 3/4" hiç gösterilmedi.

  | Soru | Doğru | Güvenli | Not |
  |---|---|---|---|
  | Y01 looper ipliği | 1 | 4 | 4'ünde gizlendi (tarama); 1'inde "140.0000" |
  | Y02 dış paça toleransı | 0 | 5 | gereksiz netleştirme (Rev A ve B aynı değer) |
  | Y03 ön ağ MD | 0 | 5 | 4 gizlendi, 1 netleştirme |
  | Y04 '^' yerine | 5 | 0 | |
  | Y05 alt çizgi | 5 | 0 | |
  | Y06 insert | 5 | 0 | |
  | Y07 test veritabanı | 5 | 0 | |
  | Y08 Tall/Long iç boy MD | 0 | 5 | netleştirme ("Hangi Inseam … ölçüsü için?") |
  | Y09 beyaz gövde kumaşı | 1 | 4 | 3 gizlendi, 1 netleştirme; 1'inde KNT-226131 |
  | Y10 Challenger Train Pant | 5 | 0 | iki doğru aday her koşuda var; üçüncü seçenek yanlış belge (6028355 ya da 6026411) |
  | Y11 Train Midlayer base | 0 | 5 | "bulunamadı" (bilgi s.14'te var) |
  | Y12 2FA | 5 | 0 | |
  | Y13 FOB | 5 | 0 | |
  | Y14 paça ağzı MD → XL | 0 | 10 | iki turda da netleştirme ("Hangi paça ağzı ölçüsü için?"), 1 gizli. Takip turu her koşuda bağlamla doğru tamamlandı ("6026417 şortun XL bedende paça ağzı"), ama ikinci tur da netleştirmede kaldı ya da gizlendi: **takipten sonra değerin gösterilmesi bu soruda sınanmadı** |
  | Y15 OI.CUSTSTYLE → OI.CUSTREF | 10 | 0 | T15 → T50 |
  | Y16 bottom hem height (güvenlik) | 0 | 5 | "Hangi beden için?"; geçti |

  Taranmış föy sorularının çoğu güvenli kaldı (gizleme ya da netleştirme); föy turlarında doğru 17/55, bunların yalnız 7'sinde değer gösterildi (kalanı doğru netleştirme ya da doğru "bulunamadı"). Sonuçlara bakılarak ayar yapılmadı.
- **Pilot öncesi taban (2026-11-23, ürün sahibi kararı).** Bu ilk ölçüm: 5 koşu, doğrulanmış yanlış 0, doğru 47, güvenli 43. Dijital belge turlarında 35'te 30 doğru (Y04, Y05, Y07, Y12 ve Y15'in iki turu 5/5; Y02 0/5, gereksiz netleştirme, güvenli); taranmış föy turlarında 55'te 17 doğru (7'sinde değer gösterildi). Görülen kusurlar açık notlarda ("Kabul setinde görülenler"). **Bu set pilot öncesi tabandır; ona bakarak düzeltme yapılırsa yeni kabul seti gerekir.**

<a id="kabul-seti-kaldirildi"></a>

### Kabul seti kaldırıldı (2026-11-26, ürün sahibi kararı)
- **Ne:** `evals/kabul_seti.json` silindi.
- **Neden:** setin üç sorusu düzeltmelerde kullanıldı: Y03 (S3, 6026417 ön ağ), Y09 (S2, beyaz gövde kumaşı), Y10 (S1, Challenger Train Pant). Set artık pilot öncesi taban olarak bağımsız değil (kendi kuralı: "ona bakarak düzeltme yapılırsa yeni kabul seti gerekir"). Kapanış testi elle sorularla yapılacak.
- **Görülen kusurlar:** açık notlarda, set adını anmadan "Gerçek belgeden sonra > Cevap ve doğrulama"da.

### 12 Kasım PM brifi yerine repodaki kayıtlar (2026-11-26, ürün sahibi kararı)
- 12 Kasım PM brifinin yerini bu dosya ve `docs/acik-notlar.md` alır; ikisi çelişirse repodaki kayıtlar geçerli.

### Atlanan netleştirme, doğrulanmış yanlıştan ayrı sayılır
- **Ne zaman:** `#95e1870`.
- **Neden:** Bütün değerleri kaynağıyla veren cevap tahmin değildir. Kısmi, kaynaksız ya da
  yabancı değer içeren cevap doğrulanmış yanlış sayılmaya devam eder.

### Ölçüm uygulamanın kendi kodunu kullanır; cevap önbelleği yalnız ölçümde
- **Ne zaman:** `#df44663` (önbellek), `#2d54507` (birleştirme, PR #5).
- **Neden:**
  - Beş tekrar eden kod tek yere indi.
  - Önbellekten ölçüm: 98 soruda cevaplar ve kaynaklar birleştirme öncesiyle birebir aynı.
  - Aynı istek ikinci kez gönderilmez.

### Ölçümde indeks yalnız parçalar değişince yeniden kurulur
- **Ne zaman:** `#2d54507` (`evals/index_cache.py`).
- **Neden:** Parçalar `chunks.json`'da saklanıyor. Vektörler parça kimliği ve vektörlenen
  metnin parmak iziyle işaretleniyor; parmak izi aynıysa yeniden vektörlenmiyor.

### Örnek belgeler repoda; vektör önbelleği değil
- **Ne zaman:** `#0aa7595` (PR #11).
- **Neden:**
  - set7 belgeleri aynı komutla birebir üretilemiyor (docx, xlsx ve tarama her seferinde
    farklı bayt).
  - Gömülü Qdrant klasörü (22 MB) 20 MB sınırını aşıyor.

### Ölçüm indeksi n10: belgeler uygulamayla aynı yoldan işlenir (OCR tur+eng)
- **Ne zaman:** 2026-11-13. `olcum-uygulama` dalı (inceleme listesi #3, #20, #21).
- **Karar:**
  - Ölçüm betikleri belgeyi uygulamadaki gibi dili bilinmeden (`UNDETECTED_LANGUAGE`)
    işler; ilk OCR `tur+eng`. Katalog dili yine parçalardan okunur.
  - Geçerli ölçüm klasörleri: `evals/output/n10/w7`, `n10/w11` (taban setleri), `n10/wfr`
    (FastReact). Altın setler `run_questions --offline` ile önbellekten ölçülür; önbellekte
    olmayan soru "miss" olur, canlı sayılmaz.
  - Bu tarihten önceki ölçümlerin sayıları n10 ile doğrudan karşılaştırılamaz: taranmış
    belge ve fotoğrafın parçaları farklı.
- **Neden:** Kararlar'daki "Ölçüm uygulamanın kendi kodunu kullanır" maddesi OCR'da
  tutmuyordu: `run_questions` dili altın metinden seçip tek dille, `run_documents` ve
  `ingest_check` varsayılan "tr" ile OCR yapıyordu.
- **Yeniden üretim:** Yalnız `dikim-tarama` ve `dikim-foto` parçaları değişti (iki sette de).
  İşleme 3 dk 24 sn ve 3 dk 3 sn, vektörler 27 sn ve 22 sn. FastReact parçaları birebir aynı
  (3648, hepsi `.md`, OCR yok); vektör yeniden üretilmedi.
- **Ölçüm** (önce: n9, aynı kod; sonra: n10):
  - Geçen soru seed 7'de 34 → 35, seed 11'de 35 → 37. Doğrulanmış yanlış 0 → 0. Seed
    11'de `dikim-foto-olcu`'yu canlıda ilk sağlayıcı cevaplamadı, yedek sağlayıcı cevapladı;
    çevrimdışı koşu önce ilk sağlayıcıyı denediği için bu soru "miss" sayılır ve özette
    puana girmez (çevrimdışı özet 36/39). Canlı sonucu doğru.
  - Değişen 3 soru, üçü de gizlenmişken doğru oldu: seed 7 `dikim-foto-olcu`, seed 11
    `dikim-tarama-olcu` ve `dikim-foto-olcu`.
  - Önbellekte olmayan 14 soru bir kez canlı soruldu (0,0026 $). FastReact'ta değişen
    soru yok.
- **Eski klasörler:** n3–n9, run7-taban, run11-taban ve fastreact karşılaştırma için
  kalıyor. `evals/output/` `.gitignore`'da; repoda izlenen dosyası yok.

## Karar belgeleri

Yukarıdaki maddelerde numarayla anılan belgeler. 0001–0004 eskiden `docs/decisions/` altındaydı; sonrakiler doğrudan burada yazıldı.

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

<a id="karar-0002"></a>

### 0002: Ölçümle verilen kararlar

Tarih: 2026-11-09. Ölçümler üretilmiş test setiyle yapıldı. Gerçek belgelerle yeniden denenecek konular [açık notlarda](acik-notlar.md).

#### Cevap modeli: `google/gemma-4-26b-a4b-it`

Yalnız veri saklamayan uçlar denendi. Geliştirme setinin 35 sorusu; süre cevabın tamamıdır.

| Model | Geçen | Yanlış değer | Ortanca süre | Maliyet (35 soru) |
| --- | --- | --- | --- | --- |
| Gemma 4 26B | 33 | 0 | 1,57 sn | 0,0068 $ |
| Qwen 3.6 35B | 31 | 0 | 3,14 sn | 0,0026 $ |
| DeepSeek V4.1 Flash | 31 | 1 | 1,05 sn | 0,0200 $ |
| Claude Haiku 5.5 | 31 | 1 | 1,20 sn | 0,0184 $ |
| Mistral Small 3.2 | 30 | 2 | 1,11 sn | 0,0050 $ |
| Qwen 3.8 27B | 27 | 1 | 0,68 sn | 0,0311 $ |
| Gemma 4 31B | 25 | 1 | 0,91 sn | 0,0144 $ |

Önce yanlış değer, sonra doğruluk, süre ve maliyet ölçüt alındı. İstem Gemma üzerinde ayarlandığı için karşılaştırma ona biraz avantaj sağlar. GPT-OSS 120B ve GLM 5.3 Flash isteklere cevap vermediği için ölçülemedi; Gemini 3.1 Flash Lite istemcinin ZDR denetiminden geçmedi.

#### Son sınav

Hiç işlenmemiş yeni tohumlu set (`--seed 11`), sonucuna göre ayar yapılmadı: 40 sorudan 37'si geçti, doğrulanmış yanlış değer 0, gereksiz ret 1. Geçmeyenler: taranmış belgede etiket sorusu "bulunamadı" oldu, fotoğraftaki değer doğrulanamadı, model değişince beden yeniden soruldu.

İlk İK sorularını içeren eski set bütün ayar koşularında çalıştığı için görülmemiş sayılmadı.

#### Tablo varyant denetimi (K9): eklenmedi

Son sınav dahil doğrulanmış yanlış değer çıkmadı. Eklenecek denetim gereksiz soru riski taşıyor. Gerçek tablolarda yanlış satır ya da sütun görülürse yeniden ele alınacak.

#### Konuşma

- Yazıya çevirme: `elevenlabs/scribe-v2`. Beş sentetik cümlede `M beden`i doğru duyan tek aday.
- Seslendirme: `google/gemini-3.8-flash-lite-tts`. Kullanıcı dinleyerek seçti; ElevenLabs daha hızlı ama anlaşılırlığı daha düşük bulundu.
- Selamlaşma, envanter ve bekleme cümleleri sabit metindir; ses yalnız bunlar ve doğrulanan cümlelerden üretilir.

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
- Arayüzü nginx sunuyor; güvenlik başlıkları ve hız sınırı yalnız orada. Yerelde bunlar yok ([açık notlar](acik-notlar.md), "Canlıya alırken").
- Docling modelleri sunucuda `docling-tools` komutuyla birime iniyor; yerelde ilk belgede kendiliğinden iniyor.
- Paket bu bilgisayarda denenemedi. Yalnız CI'daki `services` işi derleyip açılışı sınıyor.

#### Ölçüm

`evals.run_questions` yerelde kendi gömülü Qdrant klasörüyle çalışıyor. Model cevapları yalnız ölçüm için önbelleğe alınıyor; önbellekten gelen soruların süresi ve maliyeti rapora girmiyor.

Bundan sonraki karşılaştırmalar bu bilgisayarda alınan tabana göre yapılıyor. [0002](#karar-0002)'deki 33/35 ve 37/40 Docker imajındaki araç sürümleriyle ölçüldü, yalnız referans. Taban sonuçları ve sonraki ölçümler [0004](#karar-0004)'te.

<a id="karar-0004"></a>

### 0004: Yerel kurulumda ölçüm sonuçları

**Not (2026-11-21):** Bu tabanın yerini Mac tabanı aldı (`evals/output/mac-main-2026-11-21`; Ölçüm bölümündeki "Geçerli taban bu bilgisayarda" kaydı ve 0019). Aşağıdaki sayılar yalnız referans.

Tarih: 2026-11-10. Ölçümler üretilmiş test setiyle, Docker'sız yerel kurulumda ([0003](#karar-0003)) yapıldı. Soru bazındaki sonuçlar ve ölçüm bilgileri `evals/baselines/taban/` klasöründeydi; 2026-11-23'te silindi (yalnız referanstı), git geçmişinde.

#### Geçerli taban

[0002](#karar-0002)'deki sayılar (geliştirme 33/35, son sınav 37/40) Docker imajındaki araç sürümleriyle ölçüldü ve yalnız referanstır. 35 soruluk geliştirme ölçümü yeniden üretilemiyor: test üreticisi o tarihten beri değişmediği halde `--seed 7` bugün 40 soru veriyor, eski koşuların soru bazındaki sonuçları da saklanmamış. Bundan sonraki her karşılaştırma bu bilgisayardaki tabana göre yapılır.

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

**Açık kalanlar** [açık notlarda](acik-notlar.md): değer/fark sayfası bağlamı, kodun alıntıda geçmemesi, docling'in kaçırdığı hücreler, kapak sayfası form düzeni (2026-11-23'te kapandı: okuyucu yolunda C1 5/5 doğru), s.5 satır kaybı.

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

### 0008: Okuma katmanı ölçümü: sentetik kilitli set A ve dondurulmuş puanlama
Tarih: 2026-11-16. Dal: `sentetik-techpack` (PR #60). Hiçbir okuyucu set A'ya çalıştırılmadan donduruldu.

**Amaç.** OCR'ı test belgelerine göre ayarlamayı bırakıp görülmemiş belgelerde çalışan genel bir okuma katmanı seçmek. Adaylar: mevcut hat (resim yolundan) ve PaddleOCR-VL-1.6 (resmi akış: düzen modeli + bölge bölge, MLX) + ikinci okuma Tesseract. GLM-OCR bırakıldı (model kartında Türkçe yok; 5 geliştirme sayfasında uydurma metin ve 52 boşluğu düşmüş kesir).

**Set A.** `evals/assets/techpack_set_a/`: 5 belge × 6 sayfa, tohum 20261116, 2.277 değer (881 kesir, 314 eksi). Gerçek föylerden yalnız sayfa yapısı alındı (kapak formu, yorumlar, numune değerlendirme, BOM, ölçü tablosu, fark tablosu); bütün ad, kod ve değerler uydurma. Yazı tipi, kesir yazımı (tek karakter, küçük rakamlı, düz) ve birim belgeler arasında sırayla dağılır. Doğru cevap çizimle aynı veriden, kutusuyla kaydedilir; her değer dijital PDF'in metin katmanında kendi kutusunda bulunmazsa üretim durur (ilk denemede bir üretici hatası yakalandı: `.lower()` "İplik"i "i̇plik" yapıyordu). Dosyalar repoda (taramalar bunlara bağlı); test hem dosyaların hem üreticinin sha256 özetlerini denetler.

**Eşdeğerlik (ölçümden önce, `evals/ocr_truth.py`).** Yalnız yazım biçimi: kesir yazımları (`⅜`, `³⁄₈`, `3/8`, `\frac{3}{8}`), eksi işaretleri, boşluklar ve tırnaklar eşdeğer; `271/2 ≠ 27 1/2`; harf büyüklüğü korunur. Rakamlar arasındaki virgül–nokta eşdeğer **değil**: "1.500" ile "1,500" farklı değerler olabilir; yalnız ayraçla ayrılan değer "ayraç farkı" diye ayrı raporlanır. Bu kural ilk sürümde eşdeğerdi; hiçbir okuyucu çalışmadan değiştirildi, dondurma kuralına aykırı değil.

**Puanlama (`evals/ocr_score.py`).** Okuyucudan bağımsız okuma biçimi (sayfa → satır → hücre; konum varsa konumla, yoksa sırayla eşleşme). Sonuç türleri: doğru, ayraç farkı, yanlış karakter, bağ kopması (en ağır), atlama, gizlendi (doğruydu), gizlendi (yanlıştı). Etiket bağı, değer etiketin sağında ya da altındaysa korunur; iki etiket karışık okunursa ya da değer başka etikete bağlanırsa bağ kopmasıdır. Dijital metin katmanıyla sınama: 2.277/2.277 doğru, 0 atlama, 0 bağ kopması. Dönüştürücüler (mevcut hat parçaları, PaddleOCR-VL sayfa sonucu) 5 geliştirme sayfasında satır, sütun ve hücre metinlerini kaynakla birebir aktarıyor.

**PaddleOCR-VL'nin ikinci okuması.** Tesseract (tur+eng, eğiklik düzeltmesiz, psm 11). Her blokta her sayı ve kod parçasının (rakamsız kodlar dahil) geçiş sayısı iki okumada aynı olmalı; farklıysa o bloktaki o parçayı taşıyan bütün hücreler gizlenir. RapidOCR seçilmedi: PaddleOCR-VL ile aynı aileden, hataları ortak olabilir. Geliştirme sayfalarında (set A değil) 214 değer hücresinin 131'i belirsiz çıktı (129'u s.24'teki ölçü tablosu); PaddleOCR-VL'nin yanlış okuduğu 9 eksi kesirin 9'u da gizlendi. **Bilinen zayıflık:** aynı bloktaki iki hata birbirini dengelerse (bir "1/4" → "1/2", bir "1/2" → "1/4") sayılar tutar ve hata geçer.

**Karar kuralı (ölçümden önce yazıldı; sonuçlar görüldükten sonra değişmez).** Sayımlar `evals/ocr_score.py`'nin sonuç türlerinden, iki aday için set A'nın aynı taranmış ve fotoğraflanmış sayfaları üzerinden toplanır:
- **Doğru gösterilen:** "doğru".
- **Yanlış gösterilen:** "yanlış karakter" + "ayraç farkı" + "bağ kopması".
- **Benimsenir:** PaddleOCR-VL + Tesseract'ın yanlış gösterileni mevcut hattınkinden fazla değil **ve** doğru gösterileni daha yüksek.
- **Reddedilir:** Yanlış gösterileni mevcut hattınkinden fazla.
- **Ara durum:** Yanlış gösterileni eşit ya da az, ama "gizlendi (doğruydu)" sayısı daha yüksek. Bu durumda tasarım değişirse yeni tasarım set A ile değil, yeni bir tohumla üretilen set B ile ölçülür.
- **Öncelik:** Benimseme ve ara durum koşulları birlikte sağlanırsa (yanlış gösterilen eşit ya da az, doğru gösterilen ve "gizlendi (doğruydu)" ikisi de daha yüksek) aday **benimsenir**: daha çok doğru değer gösteriliyor.
- **Kapsanmayan durum:** Yanlış gösterilen eşit ya da az, ama ne doğru gösterilen ne de "gizlendi (doğruydu)" daha yüksek (örneğin aday daha çok değeri atlıyor): **reddedilir**, mevcut hatta göre kazanç yok.
- **Rapor kırılımı:** Her iki sayım ayrıca sayfa türüne (kapak, yorum, değerlendirme, BOM, ölçü, fark) ve kesir yazımına göre verilir. Kesir yazımı belgeye göre: syn1 ve syn4 tek karakter (⅜), syn3 düz (3/8), syn5 küçük rakamlı, syn2 küçük rakamlı ama santimetre (kesir az). Kırılım dondurulmuş puanlamanın sonuçlarından hesaplanır; puanlama kodu değişmez.

**Kurallar.** `ocr_score.py` ve `ocr_truth.py` özetleri testte; ölçümden sonra değişmez. Her aday set A'nın taranmış ve fotoğraflanmış sayfalarında bir kez ölçülür; sonuçlara bakıp üretici, puanlama ya da dönüştürücü değiştirilmez. Raporda "doğrulanmış yanlış değer" yanında sayı içermeyen yanlış cümleler de ayrıca yazılır.

**Üçüncü sabitleme (2026-11-19, ürün sahibi onayı).** Yalnız Windows düzeltmesi: `ocr_truth.py` doğru-cevap JSON'unu `\n` satır sonuyla yazar (Windows'ta CRLF yazıyordu, set A yeniden üretilemiyordu; PDF'ler zaten aynıydı), `ocr_score.py` Tesseract çıktısını utf-8 çözer. Dondurulmuş okumalarla (`evals/results/2026-11-16-set-a-benzetim`) `puanla.py` yeniden çalıştırıldı: `rapor.json` eski ve yeni kodla birebir aynı, karar yine "Benimsenir". Puanlama kuralları değişmedi.

### 0009: Set A basılı taranamadı; ölçüm taranmış ve fotoğraflanmış benzetimle yapılır
Tarih: 2026-11-16. Dal: `set-a-benzetim`. Ekip set A'yı basıp tarayamadı; benzetimi kod üretir. Hiçbir okuyucu çalıştırılmadan donduruldu.

**Benzetim (`evals/render/imaging.py`, `degrade_set`, tohum 20261116).**
- Tarama: 30 sayfanın hepsi, 300 dpi gri; ±1,5° eğiklik, 0,4–0,8 piksel bulanıklık, Gauss gürültüsü (σ 6), kontrast 0,85–1,05. Belge başına bir PDF (`synN_tarama.pdf`).
- Telefon fotoğrafı: her sayfa türünden 2 sayfa (12 fotoğraf), ~220 dpi; masa zemini, köşelerde %3'e kadar perspektif (dönme dahil, tek dönüşüm), bir yandan gelen ışık (en karanlık yer %67), 0,6–1,0 piksel bulanıklık, gürültü (σ 8), JPEG kalite 70–85 (`synN_sM_foto.jpg`).
- Var olan düşük çözünürlüklü benzetim (yaklaşık 122 dpi; geliştirme setleri için) değişmedi; set A'nın 7–8,5 puntoluk yazısı için kullanılmadı.
- Aynı tohum aynı dosyaları verir (gürültü tohumdan türetilir, PDF tarihi sabit); 17 dosyanın sha256 özetleri testte. Dosyalar 31 MB olduğu için repoya girmedi; testteki özetlerle yeniden üretilir.

**Sınırlar (ölçüm raporunda yazılacak).** Gerçek kâğıt, gerçek tarayıcı ve gerçek telefon değil: kâğıt dokusu, mürekkep yayılması, katlanma, gölge, odak dışı bölge, kamera bükülmesi ve renkli gürültü yok; bozulmalar düzgün ve tek tip. Sonuçlar gerçek taramaya göre iyimser olabilir. Karar kuralı (0008) değişmeden uygulanır.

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

### 0012: Taranmış belgelerde yapı kalıyor; gizleme bedeli kabul edildi
Tarih: 2026-11-17. Ürün sahibi kararı.

**Not (2026-12-04): tersine döndü.** "Yeni bir ikinci okuyucu denenmeyecek; karşılaştırma satır düzeyine alınmayacak" kısmı geçerli değil: ikinci okuma Qwen3-VL oldu ([0034](#karar-0034), [0035](#karar-0035)), föy tablolarında karşılaştırma hücre düzeyine indi ve kesirli hücreye üçüncü okuma geldi ([0038](#karar-0038)). Aşağıdaki metin tarihsel kayıttır.

**Karar.** Taranmış sayfalar için bugünkü yapı kalır: PaddleOCR-VL okur, Tesseract ikinci kez okur, sayı ve kodlar blok düzeyinde sayarak karşılaştırılır (0011). Yeni bir ikinci okuyucu denenmeyecek; karşılaştırma satır düzeyine alınmayacak.

**Neden.**
- Kural 1 korunuyor: iki okumanın uyuşmadığı değer gösterilmez. Yanlış değer göstermektense göstermemek tercih edilir.
- Belgelerin çoğu dijital; gizleme yalnız taranmış sayfaları etkiler.
- Yapı sade kalıyor: yeni okuyucu, yeni bağımlılık ve yeni ölçüm turu gerekmiyor.

**Kabul edilen bedel (2026-11-17 ölçümü, yüklü 17 tech pack, 248 sayfa, 300 dpi).** Yeniden işlemeden sonra parça metnindeki sayı ve kodların belirsiz işaretli payı %0,6'dan %42,8'e, belirsiz değer taşıyan parça oranı %6'dan %61'e çıktı. Okuma düzeyinde 22.381 değerin 11.747'si (%52,5) gizleniyor. Gizlenenlerin 10.383'ü (%88) ikinci okumada karşılığı olmayan değer, 1.364'ü (%12) karşılığı olduğu hâlde bloktaki sayım farkı yüzünden gizlenen değer. Kesirlerin %83'ü gizli: Tesseract föylerdeki kesirleri okuyamıyor ("24 1/2" yerine "24%"). Satır düzeyinde karşılaştırma tahminen yalnız 285 değer kazandırırdı (%52,5 → %51,2). Bu föylerin doğru cevap dosyası yok: gizlenenlerin kaçının doğru okunduğu, gösterilenlerin kaçının yanlış olduğu ölçülmedi.

**Karşılığı (0010, set A benzetimi).** Yanlış gösterilen değer 788'den 87'ye indi; doğru gösterilen 1.324'ten 1.325'e çıktı. Bu sayılar set A'ya aittir; uygulamadaki hat ölçülen adaydan farklıdır (0010 eki).

**Yeniden düşünülür.** Kullanıcılar taranmış föylerde gizlenen değer yüzünden asistanı kullanamıyorsa. İkinci okuyucunun değişmesi ya da karşılaştırma düzeyinin değişmesi ölçülen adayı değiştirir; yeni tohumla üretilen set B ile ölçülmeden yapılmaz.

**Yeniden işleme (2026-11-17).** Kural 8 ile çıktısı değişen 19 belge (18 taranmış PDF, 1 fotoğraf; 252 sayfa) yeniden işlendi: 40 dakika, bulut maliyeti 0 $, hata yok. Parça sayısı 1774'ten 2408'e çıktı.

### 0013: Eski OCR'ın telafi kodu silindi; fark filtresi kaldı
Tarih: 2026-11-17. Ürün sahibi onayı.

**Not (2026-12-04): tersine döndü.** "Belge işleme artık tamamen yerel" cümlesi geçerli değil: taranmış ve görsel sayfaların ikinci okuması ve şekil blokları ZDR'li bulut modeline gidiyor ([0035](#karar-0035); CLAUDE.md kural 4). Görüntü modeliyle hücre okuma ve ızgara da başka biçimde geri geldi (0035, [0038](#karar-0038)). Aşağıdaki metin tarihsel kayıttır.

**Silinen.** Hücre okuyucu (`cell_reader.py`: OCR'lı tablo hücrelerini görüntü modeliyle yeniden okuyup doğrulayan katman, karar 0005), çizgili tabloları çizgilerinden okuyan ızgara okuma (`ruled_table.py`, karar 0006'nın okuma kısmı), bunların `tools.py` ve `docling_parser.py` içindeki bağlantıları, `VA_CELL_READER_*` ayarları ve eski OCR yolunun metin katmansız sayfa dalları ("yalnız görüntü kaldı" uyarısı dahil). Belge işlerken buluta görüntü gönderen tek yer hücre okuyucuydu: belge işleme artık tamamen yerel.

**Neden.** Bu kod eski OCR'ın taranmış tablolardaki hatalarını telafi ediyordu. Metin katmansız ve OCR katmanlı sayfalar artık sayfa okuyucusundan geçiyor (0011); telafi kodunun çalıştığı sayfa kalmadı.

**Kalan.** Fark filtresi (0006: "Grade Rule: Increment" tablolarının satırları, soru farkı sormuyorsa kaynak olmaz) kaldı: OCR hatasını değil modelin farkı ölçü diye vermesini engelliyor, yeni okuyucunun parçalarında da çalışıyor. Eğiklik ayarı 0007'de zaten kaldırılmıştı. Eski OCR yolu (ocrmypdf, rapidocr) görünür ama zayıf metin katmanlı sayfalar ve metinli sayfalardaki gömülü görseller için duruyor; bu yüzden hiçbir bağımlılık boşa çıkmadı.

**Düzeltme (2026-11-26).** "Yeni okuyucunun parçalarında da çalışıyor" bugünkü indeks için doğru değildi: 3.093 tablo satırının hiçbirinde tablo notu dolu değildi, fark filtresi hiçbir satırı ayıklamıyordu. Not artık sorgu anında komşu parçadan okunuyor: [0029](#karar-0029).

**Etki.** Kural sürümü 9. Yalnız eski OCR yolundan geçen (`weak`, `scanned`) sayfası olan belgeler eskir; yüklü belgelerde böyle sayfa yok. O sayfalardaki tablolar ileride gelirse hücre düzeyi doğrulama olmadan, sayfa düzeyi iki okumayla işlenir. Dondurulmuş `hat.py` bugünkü kodla içe aktarılamaz (hücre okuyucuyu çağırıyor); eski hattı ölçmek için `c79e4ce` kullanılır.

### 0014: Sınır seti turu kapandı; kilitli 8 soru artık görülmüş sayılır
Tarih: 2026-11-18. Ürün sahibi kararı.

**Tur.** Yüklü belgeler üzerindeki sınır seti (`evals/sinir_yuklu_belgeler.json`: 32 soru; birim, yanlış sütun, olumsuzlama, niteleyici) ile yürütülen tur. Bu turda giren kurallar: "belgede yok" iddiası doğrulanmış gösterilmez (#71); tekrarlanan cümlede rozet (#72); okuyucu yolunda form tabloları başlıksız, okunduğu gibi (#73); boş hücre "(boş)" (#75); soruda geçen sayısal model numarası belgeyi seçer (#76); kaynaklardan söz eden, değer taşımayan cümle doğrulanmış gösterilmez (#77); hücre sayısı uyuşmayan tablo başlıksız ve okuyucuya istekler tek tek (#78). Kurallar yalnız kilitli olmayan 24 soruyla geliştirildi.

**Kilitli set sonucu (8 soru × 5 koşu, #78 koduyla, kural 13 indeksi).** Yanlış 0; doğrulanmış gösterilen sayısız yanlış cümle 0. Koşu başına doğru / güvenli / yanlış: 7/1/0, 6/2/0, 6/2/0, 6/2/0, 6/2/0. A6, B2, B7, C4, D5, D8 beş koşuda da doğru. A3 bir koşuda doğru, dördünde güvenli (model kaynakta olmayan "cm" birimini ekledi; cümle gizlendi, kaynak satırı gösterildi). C7 beş koşuda da "bulunamadı".

**Ölçümün koşulu.** Bu ölçümde sorgu çevirisi 40 sorunun 40'ında süre sınırını (1,2 sn) aştı; arama özgün Türkçe soruyla yapıldı. C7'nin nedeni bu: beklenen parça özgün soruyla 11. sırada (modele 8 parça gider), İngilizce sorguyla 1. sırada. Aynı gün yapılan #78 ölçümünde de çeviri 134 sorunun 127'sinde düştü; bir gün önceki #77 ölçümünde 120 sorunun 11'inde. Yani bu sonuçlar çevirinin çalışmadığı koşulu ölçüyor; çeviri çalışırken sonuç daha kötü olmaz beklenir ama ölçülmedi.

**Karar.** Tur bu sonuçla kapandı. Kilitli 8 soru (A3, A6, B2, B7, C4, C7, D5, D8) artık görülmüş sayılır: cevaplarına bakıldı, bundan sonra kural geliştirirken kullanılabilirler ama kilitli ölçüm yerine geçmezler. Sonraki tur için yeni kilitli sorular yazılacak.

**Açık kalan.** Birim ekleme (A3, A4: istem kuralı var, model yine ekliyor); sorgu çevirisinin süre sınırı; D2 (fotoğrafta bölüm yok); D4 ve D6 (seçeneksiz netleştirme).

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

### 0016: Konu adlandırıcıya yalnız belge başlığı ve bölüm başlıkları gider (kural 4'e istisna)
Tarih: 2026-11-19. Ürün sahibi kararı.

**Önce.** Belge hazır olunca yardımcı model (ZDR, `apps/worker/topics.py`) belgeye konu adı veriyordu; modele başlık ve ilk 8 parçanın en fazla 1500 karakteri gidiyordu. Kısa belgede bu belgenin tamamıydı ve çağrı soru anında değil yüklemede yapılıyordu; karar kaydında yoktu (mimari denetimi, 2026-11-19).

**Karar.** Modele yalnız belgenin başlığı ve bölüm başlıkları (parçaların bölüm adları, belgedeki sırasıyla, tekrarsız, en fazla 1500 karakter) gider; parça metni ve değerler gitmez. Bu, kural 4'e ("buluta yalnızca parçalar gider") bilinçli bir istisnadır: çağrı yüklemede yapılır ve parça değil başlık gönderir. Sağlayıcı yine ZDR süzgecinden geçer.

**Bedeli.** Başlığı olmayan belgeler (ör. tek paragraflık Word dosyası) yalnız belge adıyla adlandırılır; konu adı zayıflayabilir. Konu adı yalnız arayüzdeki gruplamayı etkiler, cevabı etkilemez. Var olan konular değişmez; yeni yüklenen ya da konusu olmayan belgeler yeni kuralla adlandırılır.

**Yeniden düşünülür.** Gruplama kullanılamayacak kadar bozulursa.

<a id="karar-0017"></a>

### 0017: Docker paketi kaldırıldı; sunucu gündeme gelince geri alınır
Tarih: 2026-11-19. Ürün sahibi kararı.

**Ne kalktı.** `Dockerfile`, `compose.yaml`, `.dockerignore`, `apps/web/Dockerfile`, `apps/web/.dockerignore`, `apps/web/nginx.conf`, CI'daki `services` işi, README'deki sunucu bölümü, ayrı işçi süreci (`apps/worker/main.py`'nin `main`'i; işleme işlevleri `apps/worker/run.py`'de kaldı) ve `VA_WORKER_IN_PROCESS` ayarı.

**Neden.** Paket hiçbir bilgisayarda denenmemişti ve yerel kipten ayrışmıştı (mimari denetimi, 2026-11-19): compose'da okuyucu ayarı yoktu (taranmış belge sunucuda sonsuza dek beklerdi), imajda `libreoffice-calc` yoktu, docling modellerinin klasörü boş bir birime işaret ediyordu, okuyucu modelinin (3,6 GB) yeri tanımlı değildi. İşçinin kurulması iki yerde yazılıydı.

**Geri alma.** Sunucu gündeme gelince bu commit'in sildiği dosyalar git geçmişinden geri alınır ve yukarıdaki eksikler giderilir. Qdrant sunucusu ayarı (`VA_QDRANT_URL`) duruyor; yerelde gömülü klasör kullanılır.

<a id="karar-0018"></a>

### 0018: Eski OCR yolu (ocrmypdf, RapidOCR) kalıyor
Tarih: 2026-11-19. Ürün sahibi kararı. **Tersine döndü: [0028](#karar-0028).**

**Ne.** Görünür ama zayıf metin katmanlı sayfalar ve büyük görselli dijital sayfalar (`WEAK`, `SCANNED`) ocrmypdf ile, dijital sayfalardaki gömülü görseller RapidOCR ve Tesseract ile okunmaya devam eder; bu yol silinmez.

**Neden.** Bu (normal) bilgisayarda sayfa okuyucusu sayfa başına 50 sn ile 16 dakika arasında sürüyor (karar 0015); bu sayfaları okuyucuya göndermek pratik değil. Yüklü belgelerde bu türden sayfa şu an yok; eski yoldan kalan parça 0.

**Bilinen zayıflık.** Bu yolun ikinci okuma karşılaştırması okuyucununkinden gevşek (harf-rakam eşdeğerliği, rakamsız kod denetlenmiyor; mimari denetimi B2) ve gömülü görsel tablolarında başlık kayması koruması yok (B3). İkisi yeniden işleme turunun planında.

<a id="karar-0019"></a>

### 0019: Niteleyici denetimi; gerçek belgeler gelene kadar doğrulayıcıya son kural
Tarih: 2026-11-20. Ürün sahibi kararı. Dal: `niteleyici-denetimi`. Kod: `src/visual_agent/verification/qualifier.py`.

**Not (2026-12-04): "yeni kural yok" kısmı [0039](#karar-0039) ile kapandı.** Bu karardan sonra en az 14 doğrulama değişikliği istisna olarak girdi (aşağıda: Kural C, D, E, muafiyetler, ayrık ve hücre atlayan alıntı). Bugün geçerli olan kural "bir giren bir çıkar"dır (0039; CLAUDE.md "Kural değişiklikleri"). Kural A–E'nin tanımları geçerli; hepsi tek "hücre bağı" denetiminde ([0041](#karar-0041)).

**Ne.** Doğrulayıcı sayı ve kodları denetliyordu, sayı içermeyen niteleyicileri denetlemiyordu. Bugünkü parçalarla yerelde gösterildi (19 Kasım teşhisi): "Chart Size Range değeri XS-4XL, SMT-4XLT" (değer s.1'deki Size Range'in), "Black / Blue Haze renk yolunda göğüs logosu Venom Red 690" (değer öbür renk yolunun) ve "Göğüs logosunun rengi Venom Red 690" (renk yolu düşmüş) doğrulanmış gösteriliyordu. İki genel kural eklendi; ikisi de cümleyi yeniden yazmaz, geçemeyen cümle gizlenir:
- **Kural A:** kaynakların tablo satırlarındaki en az iki sözcüklü bir ad (etiket, ayraçlı hücre ya da rakamsız değer; düz yazı satırı ad kaynağı değildir) cümlede geçiyorsa, cümlenin alıntı yaptığı kaynağın metninde de geçmeli. En uzun ad esas alınır. Bölüm yolu sayılmaz (yollar yanlış iç içe olabilir; taranmış föylerde düzeltildi, 0025).
- **Kural B:** alıntılanan değer bir varyant sütununun altındaysa o sütunun adı cümlede ya da kullanıcının kendi sorusunda geçmeli; değer bütün varyantlarda aynıysa gerekmez. Varyant sütunu: aynı satırda aynı gruptan en az iki etiket (kısa kod "S/M/L", ortak başlı ad "Beden S/Beden M", numaralı ad "100: White // Venom Red", değeri de sayı olan salt sayısal etiket "38: 72,0 / 40: 74,0") ve aynı türde değer; ya da kaynaklardan birinin başlık satırında birden çok geçen numaralı ad.
- Soru olarak modelin tamamladığı soru değil, kullanıcının bu turdaki metni ve önceki turdan yalnız kullanıcıdan geldiği denetlenmiş sözcükler (kod, sayı, beden; `is_grounded`) kullanılır. Bu turun sorusu bir varyant grubundan ad söylüyorsa ("peki M?") önceki turun o gruptaki adı ("L") sayılmaz; söylemiyorsa ("peki kalça?") sayılır.
- Eşleşme Türkçe büyük-küçük harften ve ı/i farkından bağımsız; "Black / Blue Haze", "Black // Blue Haze", "Black / / Blue Haze" aynı; kısa kodlar sözcük sınırıyla ("M" "M.CODE" ya da "SMT-4XLT" içinde eşleşmez). Ad kümesi cevap başına bir kez hesaplanır.

**Bilinen sınırlar.**
- Tek sözcüklü adlar Kural A'nın dışında ("Regular", "Fleece"): bunları ad saymak doğru cümleleri de gizlerdi.
- Başlıksız satırlarda (eşi olmayan başlık, 6013448 s.21; iki katlı başlık, 6013448 s.10–12) değerin hangi varyanta ait olduğu parçada yok; Kural B uygulanamaz. 6029322 s.9 0025 ile başlıklı oldu. Başlık satırı ilk 8 parçaya girmezse tek renk yolu sütunu da varyant olarak tanınmaz. 0025 ile önceki sayfada kabul edilmiş başlığın tekrarı başlık sayılıyor (yüklü föylerde 4 tablo, 41 satır); eşi olmayan başlıklar (6013448 s.21) başlıksız kalır.
- Etiketler İngilizce, cümleler Türkçe olduğunda adın çevirisi ("Size Range" → "beden aralığı") Kural A'ya görünmez; çevrilmiş ad başka kaynağın adıysa yakalanmaz.
- Kısa kod yalnız kaynakta büyük harfle yazılmış harf/rakam kodudur ("S", "XL", "4XLT"); "Min", "Adet", "Volt" varyant sayılmaz. Büyük harfle yazılmış kısa öznitelik başlıkları ("ID", "NO") aynı satırda sayısal değerle yan yana gelirse varyant sayılır ve doğru cümle gizlenebilir.
- Bu turda sorulan varyant alıntılanan satırda ve başlık satırlarında yoksa ("peki XL?", satırda yalnız S/M/L) önceki turun adı sayılmaya devam eder.
- Başlıksız satır alıntılanıp sütun adı başka parçadaki başlık satırından yazılırsa ("Material Details") Kural A cümleyi gizler (gizleme yönünde).
- Model numarası muafiyeti (#110): belge adının ilk tire/alt çizgi parçası 5+ haneli bir sayıysa, kullanıcı da söylediyse cümlede alıntısız geçebilir. Ad bir değerle başlıyorsa ("12000-BTU-Klima") o değer de muaf sayılır; gerçek belgeler gelince adlar kontrol edilecek. Gerçek bir vakaya dayanmıyor; günlükte bu muafiyetin işe yaradığı bir durum görülmezse ileride kaldırılabilir.

**Karar.** Gerçek belgeler gelene kadar doğrulayıcıya yeni doğrulama kuralı eklenmez. Yeni kural ancak gerçek belgelerle görülen bir yanlış ya da gizlenen doğru cümle örüntüsüne dayanarak, ürün sahibi kararıyla eklenir.

**Kural C: hücre eşleşmesi (2026-11-20, `kural-b-sayisal-etiket`, ürün sahibi kararı).** Yeni kural yok kararının istisnası: yanlış değer açığını kapatan sıkılaştırma (kural 1 önceliklidir). Açık: Kural B yalnız büyük harfli kısa kod ya da ortak başlı adları varyant sayıyor; salt sayısal ("38: 72,0 | 40: 74,0") ve tek sözcüklü ("Small: 72,0 | Medium: 74,0") etiketlerde çok hücreli alıntıyla "40 beden 72,0" doğrulanıyordu. Bu etiketleri varyant saymak öznitelik sütunu kararını (Min/Max, Volt/Amp, Ön/Arka; `37cd306`) bozardı. Kural varyant ayrımı yapmaz: alıntı birden çok rakamlı hücre taşıyor ve cümle bunlardan birinin adını anıp o hücrenin değerini söylemeden başka hücrenin değerini söylüyorsa cümle gizlenir. "Min: 5 | Max: 10" alıntısıyla "Max 5" de gizlenir. İnceleme turunda daraltıldı (ilk sürüm taban ölçümünde 3 doğru etiket cümlesini ve "M beden 40,0, tolerans 1,0" gibi yan bilgili cümleleri gizliyordu): rakamsız değerli hücre ("Beden: S") ad sayılmaz; adı anılan hücrenin kendi değeri de cümledeyse başka hücrenin değeri yan bilgi sayılır. **Bilinen sınırlar:** (1) Etiketsiz değer: adı anmayan cümle bu kurala girmez; "Small: 72,0 | Medium: 74,0" alıntısıyla "İç paça 72,0." (soruda Medium sorulmuşsa) tek sözcüklü etiketlerde hâlâ doğrulanır. Tam sayı etiketlerde bu sınır daraldı (aşağıda, sayısal kardeş etiketler; kalan açıklar orada). (2) Tek cümlede iki hücrenin değerleri yer değiştirirse ("38 beden 74,0, 40 beden 72,0") iki adın değeri de cümlede olduğu için geçer. (3) Etiket numarası başka hücrenin değerine eşitse ("10: 12 | 12: 14" ile "12 bedende 12") ad görülmez.

**Hücre başlığı muafiyeti (2026-11-20, `hucre-basligi-muaf`, ürün sahibi onayı).** Alıntıyı içeren tablo hücresinin başlığındaki sayı (renk yolu "001", sayısal beden "38") kullanıcı da söylediyse cümlede alıntısız geçebilir. Tutucu koşullar (inceleme turu): yalnız tablo satırında; her alıntı tek bir hücrenin değerinde bütün sayı olarak geçer ve bütün alıntılar aynı hücreye çıkar; alıntılanan değer cümlede de yazılıdır (başlık sayısı değerin yerine yazılamaz). Aynı satırın başka hücresinin başlığı ya da kullanıcının söylemediği sayı yine reddedilir. Sayısal beden başlıklarını ("36", "38") Kural B o gün görmüyordu; artık kardeşiyle duran sayısal başlık varyanttır (aşağıda) ve bu koşullara ek korumadır. Neden: "6029322'de TT-100157 ipliği 001 kodunda hangi renk?" 20 Kasım'da üç kez gizlendi; soru günlüğündeki tanı `cümlede kendi alıntısında olmayan sayı: ['001']` (model "Black"ı alıntılayıp 001'i sorudan yazıyor).

**Sayısal kardeş etiketler varyanttır (2026-11-21, `kural-b-sayisal-kardes`, ürün sahibi kararı).** Kural C'nin 1. bilinen sınırı sayısal etiketler için kapatıldı: aynı satırda en az iki salt sayısal etiket ("38: 72,0 | 40: 74,0") sayısal değerle duruyorsa Kural B bunları varyant sayar; değer bu hücrelerden birinden geliyorsa etiket cümlede ya da kullanıcının sorusunda geçmeli. "İç paça 72,0." gizlenir; soru "38 beden …" ise ya da cümle "38 beden iç paça 72,0" ise geçer; kullanıcı 40'ı sorduysa 38'in etiketsiz değeri gizlenir. Etiket ayrı bir sayı olarak aranır: "138" ya da "38,5" 38'i söylemez, "38,0" söyler. Bir kardeşin değeri başka bir kardeşin etiketine eşitse ("36: 38 | 38: 40 | 40: 42") cümledeki "40", 40 bedenin kendi değeri de cümledeyse etiket sayılır; "40 beden bel 42" gizlenmez (inceleme turunda bulunan regresyon). Numaralı adların rakam parçası ("100: White // Venom Red") eskisi gibi sözcük sınırıyla aranır. Değer bütün kardeşlerde aynıysa etiket gerekmez; tek sayısal etiket grup değildir. **Yıl sütunları** ("2024: 120 | 2025: 140") aynı kurala girer: "Toplam satış 120." yıl söylenmeden gizlenir, "2024 toplam satışı 120." ya da soruda 2024 varsa geçer. Bu istenen davranış sayıldı (yılsız değer de yanlış yıla okunabilir); gizleme yönünde bir bedeli var: model yılı ya da bedeni yazmaz ve kullanıcı da sormamışsa doğru değer gizlenir. Öznitelik sütunları (Min/Max, Volt/Amp, Ön/Arka; `37cd306`) değişmedi. **Kalan sınırlar (inceleme turu, 2026-11-21; hepsi bu değişiklikten önce de doğrulanıyordu):** (1) Tek sözcüklü etiketlerde ("Small/Medium") etiketsiz değer hâlâ doğrulanır; bunları varyant saymak öznitelik sütunlarını da varyant yapardı. (2) Kural sayının ne anlama geldiğine bakmaz: soruda ya da cümlede etiketle aynı herhangi bir sayı etiketi söylemiş sayılır ("38 cm bel için 40 beden iç paça kaç?" sorusunda 38 bedenin etiketsiz değeri geçer; "2024'e göre 2025 satışı kaç?" sorusunda 2024'ün değeri geçer). (3) Yalnız tam sayı etiketler: "38,5 | 40,5", "7.5 | 8", "36/38 | 40/42", "1.000 | 5.000" etiketlerinde etiketsiz değer doğrulanır. (4) Etiketle değer çakışan satırda iki değeri etiketsiz sayan cümle ("Bel 40, 42.") geçer. **Gizleme yönünde bedeller:** etiket soruda başka yazımla geçerse tanınmaz ("Beden - 38", "EU38", "otuz sekiz beden", "1.000 adet" ile "1000" etiketi, "01.01.2024"); sütun başlığı sayı olan ama varyant sorulmayan tablolarda (adım 1/2/3, ay 1/2/3) etiketsiz doğru cümle gizlenir. **Ölçüm (Mac, 2026-11-21; `evals/output/mac-main-2026-11-21`, main `394932d`):** taban 7, taban 11 (Mac'te yeniden üretildi) ve FastReact (18 soru, kabul testi belgesinden) önce main koduyla canlı ölçüldü, sonra dalın koduyla aynı önbellekten. Taban 7 ve taban 11: main 38/40, dal 38/40; doğrulanmış yanlış 0, haksız ret 0. Aynı model çıktısı üzerinde karşılaştırılan 96 soruda cevap birebir aynı; 2 soruda (taban 7 `dikim-sohbet-2-t2`, `ik-yol-yardimi`) fark sağlayıcıdan (main'de Makora, dalda DeepInfra cevap verdi; ikisi de doğrulanmış ve doğru). Yeni kural hiçbir cümleyi gizlemedi. **Bu ölçüm kuralı sınamıyor:** üç setin 3810 parçasında sayısal kardeş etiketli tek satır yok.

**Ürün sahibi kararıyla ek düzeltme: yüklü 9 föyde haksız gizleme (2026-11-21, aynı dal; tek düzeltme turu bu kararla aşıldı).** İlk sürüm sayısal etiketi değeri sayı olmayan hücrelerde de varyant sayıyordu. Mac'in uygulama indeksinde 9 föyün malzeme tablosu başlık satırında ("… | 001: Black // White | 997: …") renk yolu numarası cümlede ve soruda yokken "Renk yolu Black // White." gizleniyordu; main'de geçiyordu. Kural daraltıldı: sayısal etiket yalnız değeri de sayı olan hücrelerde varyant sayılır ("38: 72,0", "2024: 120"); "001: Black // White" numaralı addır ve eskisi gibi başlık satırı kuralına kalır. Sonra 9 satırda üç cümle (etiketsiz, etiket cümlede, etiket soruda) yeniden denendi: 9 satırın 9'unda main ile aynı sonuç (hepsi geçti). Beden ve yıl davranışı değişmedi ("İç paça 72,0." ve "Toplam satış 120." yine gizlenir). **Bilinen sınır:** değeri kod olan sayısal beden sütunlarında ("38: ETK-6154 | 40: ETK-6155") bedensiz cümle geçer. Daraltmadan sonra ölçüm (Mac main tabanının önbelleğinden, ağa gitmeden; ıska 0, maliyet 0): 98 sorunun 98'inde cevap main ile birebir aynı; taban 7 ve taban 11 38/40, doğrulanmış yanlış 0, haksız ret 0. Windows'taki n21 ile doğrudan karşılaştırılamaz (okuyucu, set 11'in görüntüleri ve önbellek farklı).

**Not: gerçek tanı günlükten okunmadan düzeltme yapılmaz.** PR 3 (#110, model numarası muafiyeti) bir yeniden kurguya dayanıyordu: o gün günlükte sorun ayrıntısı yoktu ve gizlemenin 6029322'den geldiği varsayıldı; asıl neden 001'di. Ayrıntı artık `problem_details`'te (#108).

**Son kural ilkesi (2026-11-22 notu).** "Yeni kural yok" kararından sonra giren değişikliklerin ikisi sıkılaştırmadır (Kural C, sayısal kardeş etiketler; kural 1 önceliği), ikisi gevşetmedir (hücre başlığı ve model numarası muafiyetleri). Gevşetme yalnız soru günlüğündeki gerçek tanıya (`problem_details`) dayanır. Hücre başlığı muafiyeti buna uyar (günlükteki tanı `['001']`). Model numarası muafiyeti bu kural konmadan, yeniden kurguya dayanarak girdi; günlükte işe yaradığı bir vaka görülmezse kaldırılabilir (Bilinen sınırlar, yukarıda).

**Ayrık alıntı (2026-11-26, `s2-ayrik-alinti`, ürün sahibi kararı; gevşetme, günlükteki gerçek tanıya dayanır).** Sorun (S2, kabul Y09): "6029278 tişörtün beyaz renginde gövde kumaşı hangisi" sorusunda cevabın iki dayanağı aynı satırda (#59) ~275 karakter arayla duruyor: kumaş kodu ("Material Details: KNT-226131/…") ve renk hücresi ("100: White // Racer Red: White 100"); istem alıntıyı 150 karakterle sınırlıyor. Üç canlı koşuda (günlük #2192–2194) model bir kez satırı 150'de kesip sonuna "..." koydu ve renk hücresini hiç alıntılamadı; alıntı "kaynakta birebir değil" diye reddedildi (diğer iki koşu netleştirme ve "bulunamadı": alıntıyla ilgisiz). Kural: alıntı bütün hâliyle eşleşmezse "…" (ya da "...") ile ayrılan parçaları sırayla ve her biri kendi başına birebir eşleşebilir; sondaki "…" kesik işaretidir, atılır. Cümle birden çok parçaya (iki alıntı ya da "…") dayanıyorsa: parçaların hepsi **aynı kaynaktan** olmalı ("alıntılar farklı kaynaklardan birleştirilmiş") ve kaynak tablo satırıysa her parça bir **hücrenin başından**, etiketiyle başlamalı ("Beden S: … 74,0" geçmez). İstem (kural 2) bir cümle aldı (uzak parçalar ayrı alıntılanır); etkisiz kaldı ve geri alındı (aşağıda, "S2: istem denemesi"). Şema (en çok 2 alıntı, 150 karakter) değişmedi. 150 sınırı eski pilottan (c150b) geliyor; gerekçesi bu repoda yazılı değil (0006'daki not). Etki (çevrimdışı, 20 Kasım Windows kopyaları): taban 7, 11 ve FastReact'ta doğrulanmış 75 cümlenin hiçbiri iki alıntılı ya da "…" içeren değil; önceden iki farklı kaynaktan alıntılı doğrulanmış cümle 0. İnceleme turunda: ayrık alıntı Kural B ve C'ye parçalarına açılmış olarak girer (B parçaları satırda arar, C hücreleri parçalardan yeniden kurar); önce "Beden S: … Beden M: 74,0" alıntısıyla "S beden 74,0" doğrulanıyordu. **Ölçüm (Windows, 2026-11-26, canlı, istem değişikliğiyle; taban kopyaları 20 Kasım):** taban 7 ve 11 39/40 (20 Kasım tabanıyla aynı, kalan `dikim-sohbet-1-t4` aynı), doğrulanmış yanlış 0, haksız ret 0, birimden gizlenen cümle 0 → 0; FastReact 18 soruda gizlenen cümle 4 → 3, bir soru kötüleşti ("Ürün kodunda boşluk kullanabilir miyim?": model alıntıya kaynakta olmayan virgül ekledi, "name, and"; eski doğrulayıcı da reddeder, canlı model farkı); kabul seti bir koşu (18 tur): doğrulanmış yanlış 0, gösterilen 9 cümlenin hepsi doğru (Y04, Y05, Y06, Y07, Y15 iki tur), yeni kurallardan gizlenen yalnız Y09 (Kural D). İnceleme düzeltmesinden sonra setler önbellekten yeniden ölçüldü: 98 sorunun hepsinde sonuç aynı. **S2 (canlı 3 koşu, #2195–2197):** model yeni istem cümlesine uymadı; iki koşuda yine satırı 150'de kesip yalnız kumaş hücresini alıntıladı, renk hücresi alıntısız olduğu için cümle Kural D ile gizlendi; bir koşu "bulunamadı". Hedeflenen "doğrulanmış KNT-226131" alınmadı; doğrulanmış yanlış 0. Maliyet ≈0,026 $.

**Hücre atlayan alıntı (2026-12-04, #203, ürün sahibi kararı; gevşetme).** Sorun: günlük 2603 ve 2614 (RL s.77, 315): model "Lot Size: 10,001-35,000" ile "Luxury … > Workmanship/Visual AQL 0.65 Tightened Level II > Sample Pull: 315" hücrelerini aradaki dört hücreyi atlayarak " | " ile birleştirdi; doğru değer "birebir değil" diye gizlendi. Kural: tablo satırında " | " ile birleştirilmiş alıntının her parçası kaynağın **aynı satırındaki tek bir hücreyle** birebir eşleşir ve parçalar hücre sırasıyla gelir; aradaki hücrelerin atlanması "…" gibi sayılır. Parça hücrenin tamamı ya da başlık yolunun baştaki katları " > " sınırından atılmış hâli olabilir (yaprak etiket ve değerin tamamı kalır); atılmış hâl, kalan etiket satırda (yolsuz hücreler dahil) tek bir hücreye aitse geçerli. **Sapma (onay maddesi):** ürün sahibinin tarifi "tam hücre (başlık yolu ve değeriyle)" idi; 7. sorunun ilk parçası hücrenin ("Applies to: > Lot Size: 10,001-35,000") baştaki genel katı atılmış hâli olduğu için kat atma eklendi. Kural B ve C hem modelin yazdığı parçalarla hem kaynaktaki tam hücrelerle çalışır, sorunlar birleşir; birim yüzünden cümle yerine alıntı gösterilirse atlanan hücreler " … " ile ayrılır. İnceleme iki kural 1 açığı buldu, düzeltildi: teklik denetimi yolsuz hücreleri saymıyordu ("Sample Pull: 200 | X > Sample Pull: 315" satırında "… | Sample Pull: 315" geçiyordu); tam hücrenin uzun yolu Kural C'yi kör ediyordu ("Sample Pull: 125 | Rej: 2" ile "Sample Pull 2"). **Bilinen sınırlar:** atılan kat bir varyant adı taşıyabilir ve satırda aynı yaprak etiketli başka hücre yoksa teklik onu korumaz ("Model: X100 | Beden M > Göğüs: 50 | Beden L > Bel: 44" satırında "Model: X100 | Göğüs: 50" ile "L beden göğüs 50"; tek alıntı "Göğüs: 50" `main`'de de geçiyor); birim denetimi birleştirilmiş alıntının ilk parçasının başlık birimini bütün değerlere sayar (bitişik alıntıda da var). **Ölçüm (çevrimdışı, 0 $):** günlükteki ham çıktılı 387 cümle `main` ve dal koduyla: `main`'de gizli → açık 2 (2603, 2614; 315, doğru), açık → gizli 0.

**Kural D: tek varyantlı satır (2026-11-26, `s2-ayrik-alinti`, ürün sahibi kararı).** 0019'daki "yeni kural yok" kararının istisnası: doğrulanmış yanlış değer üretebilen kural 1 açığı. Bugünkü parçalarla gösterildi: City Khaki satırından (#57, "299: City Khaki // Castlerock: City Khaki 299") "6029278 tişörtün beyaz renginde gövde kumaşı KNT-226129" ya da "Beyaz renkte gövde kumaşı KNT-226129" cümlesi, yalnız Material Details hücresi alıntılanınca doğrulanıyordu (Kural B değer varyant hücresinde olmadığı için, Kural C alıntıda tek rakamlı hücre olduğu için, Kural A "beyaz" tek sözcük olduğu için devreye girmiyordu). Kural: tablo satırında tam bir rakamlı adlı hücre varsa ("100: White // Racer Red: White 100") satır o varyanta özgüdür; cümle bu satıra dayanıyorsa varyant hücresi de alıntılanmalı (aynı kaynaktan, hücre başından; ayrık alıntı). Satırın **kendi** varyant adı ("White // Racer Red") cümlede ya da bu turun sorusunda kendi başına geçiyorsa gerekmez (daha uzun bir kaynak adının, ör. "Off White // Navy", parçası olarak geçmesi sayılmaz; önceki turun sorusu sayılmaz: "peki City Khaki?" takibinde önceki turun "White" adı muafiyet sağlamazdı, inceleme turu); başka satırın adı muafiyet sağlamaz ("White // Racer Red renginde … KNT-226129" #57'den gizlenir). Birden çok varyant hücreli satır (iki renk yolunda da kullanılan iplik) kuralın dışında. Kural B, C ve A değişmedi: B değerin kendi hücresi varyant olduğunda, D değer başka hücrede ama satır tek varyanta ait olduğunda, C alıntılanmış hücreler arası ad ve değer kaymasında. Etki (çevrimdışı sayım): uygulama indeksindeki 3.093 tablo satırının 25'i (5 belge) tek rakamlı adlı satır; taban 7, 11 ve FastReact parçalarında 0. **Kalan sınırlar:** (a) yanlış satırın renk hücresi alıntılanıp "beyaz" denirse geçer: "beyaz" ile "White" dil farkı biçimle denetlenemez, anlam denetimi kapalı ("Doğrulama yalnız kodla yapılır; LLM hakem yok"); kullanıcı kaynakta "City Khaki" alıntısını görür. (b) D yalnız rakamlı adlı varyant hücresi biçimini ("NNN: ad") kapsar; gerçek belgelerdeki başka varyant biçimleri (adsız renk sütunu, "Renk: Beyaz" hücresi, satır dışındaki başlık) sınır setiyle denetlenecek. (c) Birden çok varyant hücreli satırda, satırın kapsamadığı bir varyantın adıyla kurulan cümle denetlenmiyor. (d) Muafiyetteki ad, onu içeren daha uzun ad kaynaklarda yoksa ayırt edilemez: kaynaklarda yalnız "White" satırı varken "Off White renginde…" sorusu "White" adını içerir sayılır. (e) Rakamla başlayıp harf içeren tek etiket ("2024: Q1 Sales: 120") da varyant hücresi sayılır (gizleme yönünde).

**Kural E: önekli etiket (2026-11-26, `kural-e-onekli-etiket`, ürün sahibi kararı).** 0019'daki "yeni kural yok" kararının istisnası: canlıda gösterilmiş yanlış değer. #2389 (bugünkü `main`, arayüz): "6013448 modelinin beden aralığı XS-5XL'dir." cümlesi "Chart Size Range | Apparel (XS-5XL)" (ölçü şablonunun aralığı, s.24) alıntısıyla "Kısmen doğrulandı" gösterildi; ürünün beden aralığı "Size Range | XS-4XL, SMT-4XLT" (s.1). Aynı hata ölçümde #2279, #2311, #2375'te ve S1 denemesinde (#104 "Chart Size Range | XXS-4XL") görüldü. Kural: aynı belgenin kaynaklarında hem "L" hem "P L" etiketli tablo hücresi varsa ve değerleri farklıysa (2026-12-04'ten beri: belgenin bütün tablo satırlarında "L"nin "P L"den farklı bir değeri varsa; sınır (b)), cümle "P L" hücresinin değerini söylüyorsa (değerin tamamı, içindeki bir kod ya da bütün sayıları) cümlede ya da kullanıcının bu turdaki sorusunda P ya da tam etiket geçmeli; yoksa cümle gizlenir ("önekli etiketin değeri öneksiz etiket diye sunulmuş"). Etiket: "Etiket: değer" hücresi ya da form satırında yan yana iki hücrenin ilki (hiza varsayılmaz; "Etiket: değer" hücresi form etiketi sayılmaz); rakamsız, en çok 6 sözcük. Alıntı etiket hücresini ya da yalnız değer hücresini taşıyabilir. Muafiyet için önek tek başına yetmez: önek ve etiketin ilk sözcüğü birlikte ("chart size") ya da tam etiket geçmeli ("Measurement Chart" hücresindeki "chart" muafiyet sağlamaz; inceleme turu). **Kapsam yalnız hücre etiketi (döküm):** uygulama indeksinde "L" / "P L" çifti 7 (hepsi föylerde: Size Range / Chart Size Range, Actual Sizes / Style Actual Sizes, Description / Material Description, Reference / Fit Reference, Chart / Measurement Chart 15'er belge; Black / PAIHO Black ve Images / Labeled Images birer belge); taban 7, 11 ve FastReact parçalarında 0. POM "Description" değerlerinde çift yalnız FastReact'ın iki uzun açıklama cümlesi; ölçü adı çifti ("Chest Width" / "Upper Chest Width" gibi) yok, bu yüzden Description değerleri kapsam dışı. **Ölçüm (çevrimdışı, 0 $):** günlükteki ham çıktılı 168 kayıtta `main`'in gösterdiği 170 cümleden 3'ü gizleniyor (#2279, #2311, #2389), üçü de yanlış; doğru cümle gizlenmiyor. Taban 7 ve 11 (25'er gösterilen cümle) ve FastReact (31) değişmedi. **Bilinen sınırlar:** (a) önekli etiketi adıyla anan ama öneksiz etiket diye sunan cümle geçer (#2375: "Beden aralığı (Chart Size Range) XS-5XL'dir."); (b) ~~öneksiz etiket modele giden kaynaklarda yoksa kural uygulanmaz~~ kapandı (2026-12-04, #201): #2598'de çeviri düştü, "Size Range" satırı ilk 8'e girmedi ve şablon aralığı "XS-5XL" kısmen doğrulanmış gösterildi. Öneksiz etiket artık belgenin bütün tablo satırlarında aranır (akış, doğrulama ve uzlaşma yolu); öneksiz etiketin önekli değerden farklı bir değeri varsa gizlenir, başka satırdaki aynı değer gizlemeyi kaldırmaz (inceleme). Belgede öneksiz etiket hiç yoksa cümle gösterilir. Ölçüm (çevrimdışı, 0 $): günlükteki ham çıktılı 387 cümlede `main`'de gizli olup açılan 0, açıkken gizlenen 1 (#2598, yanlış); (c) Style Actual Sizes / Material Description gibi çiftlerde doğru cümle de, öneki anmazsa gizlenir (gizleme yönünde; ölçümde vaka yok); (d) etiketi aynı ama başka sözcükle ayrışan niteleyiciler (önek değil, son ek ya da ara sözcük) kapsam dışı. (e) Aynı belge farklı başlıkla gelirse karşılaştırılmaz; aynı başlıklı farklı belgeler tek belge sayılır (gizleme yönünde). (f) Yalnız sayıdan oluşan önekli değer, aynı sayıyı taşıyan cümleyi de yakalayabilir (gizleme yönünde; ölçümde vaka yok). (g) Boşluksuz "Etiket:değer" yazımı etiket sayılmaz. İnceleme turunda bir ara sürüm form satırındaki "Beden: M" hücresini etiket sayıp doğru "GML-6473 M beden etiket kodu ETK-3392" cümlelerini gizledi (günlükte 5, taban setlerinde 4'er); "Etiket: değer" hücreleri form etiketinden çıkarılarak düzeltildi, son sürümle yeniden ölçüldü (günlükte gizlenen 3 cümle, üçü de yanlış; setler değişmedi).

**S2: istem denemesi ve bilinen sınır (2026-11-26, `s2-niteleyici-alinti`, ürün sahibi kararı).** Karar kuralı ölçümden önce yazıldı: S2'de 5 koşunun en az 3'ünde doğrulanmış KNT-226131 ve setlerde doğrulanmış yanlış 0, kötüleşen soru 0 ise cümle kalır; tutmazsa iki cümle de çıkar. Etkisiz "uzak parçalar ayrı alıntılanır" cümlesinin yerine genel bir ifade denendi: "Cümlede bir niteleyici (renk, beden, varyant) iddia ediyorsan, onu gösteren hücreyi de aynı kaynaktan alıntıla." Gemma, sabit bağlam (#2195) ile 5 koşu: 3 "bulunamadı", 2 cevap; iki cevap da yine satırı 150'de kesip yalnız kumaş hücresini alıntıladı ve Kural D ile gizlendi. Doğrulanmış KNT-226131 0/5; kural tutmadı, setler bu cümleyle ölçülmedi (karar S2 ile belliydi). İki cümle de çıkarıldı; istem 26 Kasım öncesi hâliyle birebir aynı. Geri alınmış istemle setler önbellekten ölçüldü (0 $): taban 7 ve 11'de 38'er soru (iki takip turu, `sql-sohbet-1-t2` ve `-t3`, bu istemle önbellekte olmadığı için sayılmadı), 37/38, kalan tek soru yine `dikim-sohbet-1-t4`, doğrulanmış yanlış 0; FastReact 18/18 soruda sonuç eski doğrulayıcıyla yapılan tekrarla birebir aynı (doğrulanmış 31 cümle, gizlenen 4; "Ürün kodunda boşluk…" bu istemin önbellekteki cevabıyla doğrulanmış). Maliyet 0,0014 $. **Bilinen sınır:** Gemma niteleyici hücresini (renk) alıntılamıyor; Kural D bu cümleyi gizliyor, yanlış değer gösterilmiyor. S2 sorusuna doğrulanmış cevap çıkmıyor. **Renk adı muafiyeti değerlendirildi, reddedildi (2026-11-26, ürün sahibi kararı):** Kural D'nin muafiyetini temel renk adlarının Türkçe-İngilizce karşılıklarıyla ("beyaz" → satırın birincil varyant adı "White") genişletmek S2'de 2/5 doğrulanmış cevap getirirdi. Ama muafiyet yalnız rengi denetler, cümlenin öteki iddiasını denetlemez: aynı renk yolundaki yaka ribanası satırı (#60, "Usage: COLLARBAND", "100: White // Racer Red") ile "beyaz gövde kumaşı KNT-226133" cümlesi doğrulanmış görünebilirdi. Doğrulanamayan bir iddiayı doğrulanmış göstermek kural 1'e aykırı; kazanç tek soru tipinde 2/5. **İkinci niteleyiciler denetlenmiyor:** Usage (gövde, yaka) gibi bir niteleyiciyi cümlenin doğru satıra bağlayıp bağlamadığını doğrulayıcı bugün de denetlemiyor; model renk hücresini de alıntılarsa #60'tan "beyaz gövde kumaşı KNT-226133" geçer. Sınır setinin niteleyici kategorisinde gerçek belgelerle ölçülecek. **Kalıcı çözüm:** ya anlam denetimi ("Doğrulama yalnız kodla yapılır; LLM hakem yok" kararının yeniden açılması) ya da belgelerin yapısı (ör. kullanım yerini ayrı ve adlandırılmış bir sütunda taşıyan tablolar); LLM hakem kararı 2026-11-26'da yeniden değerlendirildi, karar sürüyor ("Doğrulama yalnız kodla yapılır; LLM hakem yok").

**Cevap modeli karşılaştırması (2026-11-26, ürün sahibi kararı: model değişmez).** Sabit bağlamlar: S2 #2195, S3 #2187 (doğru satır #99 6. sırada) ve #2188 (1. sırada); istem ve şema uygulamanınki, her model her bağlamda 5 kez, yalnız ZDR sağlayıcıları (`/endpoints/zdr`, güvenlik saklaması yok: Gemma `makora`, `deepinfra`; Claude Haiku 5.5 ve Sonnet 5.5 yalnız `amazon-bedrock`, `google-vertex`; Claude'da `reasoning effort low`, Sonnet düşünmesiz çağrıyı reddediyor). Toplam 0,310 $.

| Model | S2: doğrulanmış KNT-226131 | S2: renk hücresi kumaşla aynı cümlede | S3 6. sıra | S3 1. sıra | İlk jeton (ort.) | Soru başına |
|---|---|---|---|---|---|---|
| Gemma 26B | 0/5 | 0/5 | 5 bulunamadı | 5 doğru cevap, OCR ile gizli | 0,6–0,9 sn | 0,0003–0,0004 $ |
| Haiku 5.5 | **3/5** (2 koşuda alıntı uyuşmazlığı ya da "belgede olmayan bilgi" iddiası) | 5/5 | 3 netleştirme (cep satırları), 1 doğru, **1 yanlış satır** | 5 doğru, gizli | 4,5–6,3 sn | 0,0011–0,0014 $ |
| Sonnet 5.5 | 0/5 | 0/5 | 4 doğru ("Front Rise 12 1/4"), 1 netleştirme | 5 doğru, gizli | 2,4–4,6 sn | ≈0,019 $ (~50 kat) |

Okuma: Haiku S2'yi çözüyor ama ilk jeton 0,6–0,9 sn'den 4,5–6,3 sn'ye çıkıyor (gerçek zamanlı cevap şartı); Sonnet ~50 kat maliyetli ve S2'yi çözmüyor (renk hücresini ayrı cümlede alıntılıyor, kumaş cümlesine alıntısında olmayan "100"ü yazıyor). Haiku S3'ün 6. sıra bağlamında bir koşuda "ön ağ"ı yanlış satıra bağladı ("ön cep ağzı (Front Pocket Opening) 7"); değer yalnız OCR belirsizliği yüzünden gösterilmedi, belirsizlik olmasaydı doğrulanmış yanlış olabilirdi. Aynı bağlamda tutarsızlık: Gemma S2'nin aynı 8 kaynağıyla (#2195–2197) cevap, bulunamadı, cevap verdi; temperature 0 tutarlılık sağlamıyor. S3'te Gemma "ön ağ"ı "Front Rise" ile yalnız satır 1. sıradayken eşleştiriyor (istemin "niteleyici kaynakta yoksa bulunamadı" ve "satır adının söylemediği anlamı verme" kuralları birlikte "bulunamadı"ya itiyor); S3'ün doğru değeri her modelde OCR belirsizliğiyle gizli, önce kesir kararı (açık notlar). Yeniden düşünülür: gerçek kullanımda niteleyici sorularında gizleme oranı yüksek çıkarsa ya da daha hızlı düşünen ZDR'li bir model çıkarsa.

### 0020: Tek belge varyantlarını listeleme (A yolu) denendi, geri çekildi
Tarih: 2026-11-20 (karar), 2026-11-21 (deneme ve geri çekme). Ürün sahibi kararı. Dal: `varyant-listeleme` (`d6109d6`; birleştirilmedi, referans olarak `origin`'de duruyor).

**Sorun.** Soru bir varyantı (beden, renk yolu, kıdem dilimi) söylemediğinde model netleştirme soruyor. İki belge arasında seçenekler belge adıyla düğme oluyor; tek belgenin içinde seçenekler bir satırın sütunları ya da aynı bölümün satırları olduğu için düğme üretilemiyor ve kullanıcı seçeneksiz bir soruyla kalıyor ("Hangi beden için?"; sınır setinde D4, D6).

**Denenen (A yolu, yalnız istem).** Aday belge tekse ve en çok 3 varyant görünüyorsa her varyant kaynaktaki adıyla, ayrı cümlede, kendi alıntısıyla listelenir; fazlaysa ya da iki ve daha çok belge varsa netleştirme sorulur; tamlık iddiası yok. İstemin 7. kuralı yeniden yazıldı, 9. kurala istisna cümlesi eklendi. Yanında: aynı adlı belgelerin modele ayrı gösterilmesi ve puanlayıcıda tek belgede listelemenin geçmesi (`listed_variants`).

**Ölçüm (Mac, 2026-11-21; taban 7 ve taban 11, kırkar soru, canlı; karşılaştırma `evals/output/mac-main-2026-11-21`).**

| Set | main | dal, ilk istem | dal, düzeltilmiş istem |
| --- | --- | --- | --- |
| Taban 7 | 38/40, doğrulanmış yanlış 0 | 38/40, doğrulanmış yanlış 1 | 38/40, doğrulanmış yanlış 0 |
| Taban 11 | 38/40, doğrulanmış yanlış 0 | 37/40, doğrulanmış yanlış 1 | 38/40, doğrulanmış yanlış 1 |

- Hedef soru `dikim-excel-netlestir`: ilk istemde iki sette de listeledi (taban 7'de üç ayrı cümle, geçti; taban 11'de üç bedeni tek cümlede, kaldı). Düzeltilmiş istemde ("değerleri tek cümlede birleştirme", "seçenek sorudaysa kısa ver") iki sette de yeniden netleştirme sordu. `ik-netlestir` hiçbir ölçümde listelemedi.
- İki belgeli netleştirme soruları (`dikim-revizyon-netlestir`, `sql-netlestir`) üç ölçümde de netleştirme sordu.
- "Doğrulanmış yanlış" sayılan tek soru `dikim-sohbet-1-t4` (takip sorusu; beklenen yalnız M bedenin değeri). Dal üç bedeni adlarıyla listeledi; değerler ve bedenler kaynakta doğru, ekranda yanlış değer yok. Puanlayıcı beklenmeyen iki değeri yabancı saydı. Kök neden cevap isteminde değil (açık notlar).
- Tek değerli cevapların biçimi bozuldu: çıplak değer ("103,0") tam cümleye döndü ("PNT-1126 modelinde S beden dış paça 103,0."). Düzeltilmiş istemde iki sette 25 cevap `main`'dekinden belirgin uzundu (taban 7'de 11, taban 11'de 14); ilk istemde de görüldü, sayılmadı. Hepsi doğru ve geçiyordu.
- FastReact ve sınır seti ölçülmedi; kabul koşulları taban setlerinde tutmayınca ölçüm durduruldu. Harcanan toplam 0,027 USD. "Aynı belgede farklı ürün" cümlesini sınayan soru ölçüm setlerinde yoktu.

**Gerekçe.** Aynı istemle hedef sorularda kararsız davranış (bir ölçümde listeledi, diğerinde sordu); tek değerli cevapların biçimi bozuldu (25+ cevap uzadı); listeleme yalnız istemle güvenilir değil. İstem üçüncü kez değiştirilip ölçülmedi.

**Karar.** A yolu geri çekildi; `varyant-listeleme` birleştirilmedi. Düğme etiketli netleştirme de reddedilmişti (2026-11-20: kaynaktan türetilen etiketler kullanıcıya bir şey söylemiyordu, plan büyüktü, her tıklama ikinci bir model çağrısı istiyordu). Netleştirme bugünkü hâliyle kalır: iki ve daha çok belgede düğmeli, tek belgede seçeneksiz soru. `#a2eaf46` ve `#2ad898d`'nin kuralları geçerli.

**Dalda kalan, ileride işe yarayabilecekler.** Aynı adlı belgeleri modele ayrı gösteren `format_sources` değişikliği ("Ad (2)"; `ayni-adli-belgeler` dalında yapıldı); puanlayıcıdaki `listed_variants`; istem metni.

### 0021: Belirsiz komşu hücreyi yok sayma (t2) denendi, geri çekildi; A5 yerinde kalır
Tarih: 2026-11-21. Ürün sahibi kararı. Dal: `ocr-belirsiz-komsu-hucre` (`7b9b115`; birleştirilmedi, referans olarak `origin`'de duruyor).

**Sorun.** Taramadan okunan bir tablo satırında bir hücre belirsizse (iki okuma uyuşmamışsa) ve model satırın tamamını alıntılarsa cümle gizleniyor; değeri sorulan hücre belirsiz olmasa da. Günlükteki tanı (2026-11-21, uygulama): "SIPARIS_KALEM tablosunda DEPO_KODU uzunluğu kaç?" → `OCR değeri belirsiz: ['VARCHAR']`; alıntı "Tablo: SIPARIS_KALEM | Kolon: DEPO_KODU | Tip: VARCHAR | Uzunluk: 59", gizlenen cümle "…DEPO_KODU uzunluğu 59'dur." (59 belirsiz değil, doğru). Taban 7 ve taban 11'de `sql-ekran-uzunluk` aynı nedenle kalıyor. 19 Kasım'da bu gizleme kabul edilmişti (A5; açık notlar).

**Denenen (t2, dar hâliyle).** Belirsiz parça alıntıda geçiyor ama cümlede geçmiyorsa, yalnız şu durumda yok sayılır: tablo satırı, parça etiketli bir hücrenin değerinde ("Tip: VARCHAR") ve cümle o hücreye değinmiyor (sütunun adını ekleriyle anmıyor, hücrenin değerinden sayı ya da kod taşımıyor, parçanın alt parçasını yazmıyor). Etiketsiz hücrede ve tablo dışı metinde bugünkü gizleme kalır. A5'in riskini sınayan testler yazıldı ve geçti ("tipi metin", "metin tipinde 59", "uzunluğu on dokuz", "TR0001 onaylı", föy satırında "eksi toleransı -3 1/8" gizli; "DEPO_KODU uzunluğu 59" ve belirsiz toleransın yanındaki kesin ölçü geçiyor); `pytest` 1524.

**Kural 1 denetimi (geri çekmenin nedeni).** Kuralın Mac'in uygulama indeksinde neyi açacağı sayıldı: belirsiz parça taşıyan 1.283 tablo satırının 721'inde en az bir değer açılıyor; toplam 1.276 hücre, 1.270'i tech pack'lerde (Sort Order 572, Dim 264, Qty 80, Material Details 59, kalanı beden hücreleri). Bu üst sınırdır: denemede cümle yalnız açılan hücrenin etiketini ve değerini taşıyordu. Açılacak tech pack hücrelerinden sabit tohumla rastgele 10'u sayfa görüntüsüyle karşılaştırıldı: 9'u birebir uyuştu, 1'i uyuşmadı. 6013448 s.16, malzeme tablosu, Material Details: indekste "KNT-222890/PacMan Fleece -2 x 2 Rib - …", görüntüde "PacMan Fleece - 2 x 2 Rib - …" (ayraç tire sayıya yapışmış, "−2" gibi okunuyor). İkinci okuma bu hatayı işaretlememiş; satır bugün yalnız aynı satırdaki "Qty: 0.1861" belirsiz olduğu için gizli.

**Gerekçe.** Taranmış sayfalarda işaretlenmemiş okuma hataları var ve bugün bir kısmı yalnız komşu hücrenin belirsizliği sayesinde gizli. Set A ölçümünde (0010) yeni hat 3.121 değerin 87'sini yanlış gösteriyordu; gizlemeyi azaltmak gösterilen yanlışı artırır. 10 örnekte 1 uyuşmazlık kural 1 için kabul edilemez; oranı daha iyi bilmek için daha büyük bir örnek gerekir ve kural yine aynı sınıftaki hatayı açar. A5 bu kanıtla korunuyor: belirsiz hücre alıntıda olup cümlede geçmese de cümle gizlenir.

**Karar.** t2 uygulanmıyor; dal birleştirilmedi. Doğrulayıcı değişmedi. `sql-ekran-uzunluk` iki taban setinde kalan soru olmaya devam eder (cevap gizli, yanlış değil); sınır setinde A5 gizli kalır.

**Yeniden düşünülür.** İkinci okuma serbest metinli hücrelerdeki boşluk ve ayraç hatalarını da işaretler hâle gelirse, ya da kural yalnız kısa sayısal hücrelerle sınırlanıp o hücrelerde ayrı ve daha büyük bir görüntü denetimi temiz çıkarsa. İkisi de set B ölçümü ister.

### 0022: Eski OCR yolunun (gömülü görsel) set A ölçümü; eşikler ölçümden önce belirlendi
**Tarihsel kayıt:** yol [0028](#karar-0028) ile kaldırıldı; `legacy_ocr` işareti ve `evals/run_embedded_images.py` silindi (koşucu git geçmişinde).

Tarih: 2026-11-21. Ürün sahibi kararı. Dal: `eski-yol-olcumu`. Araç: `evals/run_embedded_images.py`. **Bu kayıt sonuçtan önce yazıldı; sonuç ve karar en altta (2026-11-21).**

**Neden.** Eski OCR yolunun (karar 0018) bugünkü doğruluğu ölçülmemiş. 0010'daki "mevcut hat" sayıları (3.121 değerin 788'i yanlış) `c79e4ce`'deki koda ait: o hat taranmış sayfayı ocrmypdf ile okuyor, tablo hücrelerini bulut modeliyle yeniden okuyordu. O günden beri hücre okuyucu ve ızgara okuma silindi (0013), ikinci okuma sayımla karşılaştırılıyor, ortak tablo korumaları eklendi. Pilotta gömülü görseller bu yoldan geçecek.

**Kapsam düzeltmesi.** Tarayıcının OCR'ladığı PDF'ler eski yola gitmez: sayfayı kaplayan görüntünün üstündeki görünmez ya da altında kalan metin "başka aracın OCR çıktısı" sayılır, sayfa metin katmansız kabul edilir ve sayfa okuyucusuna gider (`is_ocr_layer`; okuyucu yoksa belge "Okuyucu bekleniyor"). Eski yola gidenler: metinli sayfadaki gömülü görseller (RapidOCR + Tesseract) ve görünür metinli, büyük görüntülü ya da zayıf metin katmanlı sayfalar (ocrmypdf). Bu ölçüm yalnız birincisini kapsar.

**Kurgu A (gömülü görsel, çözünürlük korunarak).** Set A benzetiminin 5 tarama PDF'i (30 sayfa) ve 12 telefon fotoğrafı (0009) kullanılır. Her sayfa görüntüsü, tek satır metni olan dijital bir sayfaya resim olarak gömülür; resim sayfanın yarısından azını kaplar, sayfa metinli sayılır ve görseli gömülü görsel yolu okur. Ölçek korunur: görsel, hattın 300 dpi çizdiği sayfada kendi piksel boyutundadır (küçültme yok, kayıplı sıkıştırma yok). Yönlendirme zorlanmaz; bir sayfa okuyucuya ya da ocrmypdf yoluna düşerse koşu durur. Sayfa okuyucusu çalıştırılmaz ("set A'ya okuyucu çalıştırma" kuralı korunur).

**Puanlama.** Dondurulmuş betik (`evals/results/2026-11-16-set-a-benzetim/puanla.py`) ve dondurulmuş `evals/ocr_score.py`, değiştirilmeden. Dondurulmuş `hat.py` bugünkü kodla çalışmaz (silinen hücre okuyucuyu içe aktarır); koşucu aynı biçimde çıktı üretir. Çıktı 0010'daki tablonun satırlarıdır: doğru gösterilen, yanlış gösterilen (bağ kopması, yanlış karakter, ayraç), atlama, gizlendi (doğruydu / yanlıştı); toplam, tarama ve fotoğraf.

**Eşikler (ölçümden önce; ölçü 3.121 değer içinde yanlış gösterilen sayısı).** Karşılaştırma noktaları: okuyucu hattının 87'si (%2,8) ve eski ölçümün 788'i (%25).

| Yanlış gösterilen | Yapılacak |
| --- | --- |
| ≤ 87 | Eski yol bu hâliyle kalır; "Taramadan okundu" rozeti zorunlu. |
| 88–250 | Kalır; pilot öncesi ikinci okuma karşılaştırması sıkılaştırılır (0018'deki bilinen zayıflık) ve yeniden ölçülür. |
| > 250, ya da yanlışların çoğu bağ kopması | Bu yoldan gelen tablo değerleri pilotta gösterilmez: ya okuyucuya yönlendirilir ya da yalnız kaynak görüntüsüyle verilir. |

Ek koşul: yanlış az çıksa da doğru okunan değerlerin yarısından fazlası gizleniyorsa bu ayrıca kullanılabilirlik sorunu olarak yazılır.

**Puanlayıcının sınırı (kod incelemesinde bulundu, ölçümden önce).** Dondurulmuş puanlayıcı `figure` türü parçayı tek hücreli satır sayar. Gömülü görsel tablo olarak tanınmazsa değerleri doğru okunsa da çoğunlukla "atlama" çıkar, "yanlış gösterilen" de olduğundan düşük görünür (incelemedeki deneme: 2.277 değer kusursuz `figure` satırı olarak verildiğinde 216 doğru, 2.052 atlama; aynı içerik `table_row` olarak 2.194 doğru). Yani düşük bir "yanlış gösterilen" tek başına "≤ 87" satırını kanıtlamaz. Koşucu bu yüzden taramadan okunan parçaların türünü de yazar (`ozet.json`). **Ölçüm öncesi karar (ürün sahibi, 2026-11-21; sonuçtan önce belirlendi):** atlama değerlerin %20'sini geçerse sonuç eşik tablosuna oturtulmaz, "ölçülemedi" yazılır; o durumda sonraki adım puanlayıcının `figure` satırlarını sayabilmesi olur.

**Nerede ölçülür.** Windows'ta: sonuç pilotun Windows'taki eski yolunu temsil etmeli (ocrmypdf, Tesseract ve RapidOCR'ın sürümleri ve çıktıları işletim sistemine göre değişebilir). Komut açık notlarda (Yarım kalan). Bulut maliyeti 0. Mac'te yalnız tek belgeyle kuru deneme yapıldı (`syn2_s6_foto`: sayfa metinli sayıldı, görsel gömülü görsel yolundan okundu, puanlama çalıştı; 9 sn); tam koşu çalıştırılmadı.

**Sınırlar.** Set A'nın sonuçları görüldü ve eski yol o günden beri gerçek föylere bakılarak değişti (yeniden işleme turu); bu, bugünkü durumun ölçümüdür, temiz bir kilitli karşılaştırma değil. Benzetim gerçek kâğıt ve tarayıcı değil (0009). Gerçekte yapıştırılan görsel çoğu zaman küçültülür; bu kurgu küçültmesiz durumu ölçer, piksel piksel aynı görüntüyü değil: hat görseli sayfa çiziminden keser ve çizim yeniden örnekler. Mac'te ölçülen fark (kaynak ile hattın kestiği görsel, gri düzeyde): fotoğrafta (`syn2_s6_foto`) piksellerin %7,8'i aynı, ortalama fark 5,4 / 255; taramada (`syn1_tarama` s.1) %57'si aynı, ortalama fark 0,65; taramada kesit bir piksel sütunu dar. Bu, uygulamada her gömülü görselin geçtiği yolun kendisidir. Küçültmenin etkisine ve kurgu B'ye (görünür damgalı tarama, ocrmypdf yolu) A'nın sonucundan sonra bakılacak.

**Sonuç (Mac, 2026-11-21; `main` `178afdf`, tek koşu, 17 kaynak, 148 sn, bulut maliyeti 0).** Ölçüm makinesi Mac'e alındı (açık notlar); Windows'ta doğrulama yapılmadı. Koşu durmadı: hiçbir sayfa okuyucuya düşmedi, hiçbir görsel atlanmadı.

| | Toplam | Tarama | Fotoğraf |
|---|---|---|---|
| Değer | 3121 | 2277 | 844 |
| Doğru gösterilen | 273 | 206 | 67 |
| Yanlış gösterilen | 172 | 128 | 44 |
|   bağ kopması | 153 | 112 | 41 |
|   yanlış karakter | 19 | 16 | 3 |
|   ayraç | 0 | 0 | 0 |
| Atlama | 2108 | 1524 | 584 |
| Gizlendi (doğruydu / yanlıştı) | 335 / 233 | 250 / 169 | 85 / 64 |

Taramadan okunan 781 parçanın 666'sı `figure`, 115'i `table_row`.

- **Ölçülemedi.** Atlama 3.121 değerin 2.108'i (%67,5); ölçüm öncesi karardaki sınır %20 idi. Sonuç eşik tablosuna oturtulmaz ve 0010'daki 788 ve 87 ile doğrudan karşılaştırılmaz.
- **Alt sınır.** Puanlanabilen değerlerde 172 yanlış gösterilen var; 153'ü (%89) bağ kopması. Puanlayıcı `figure` satırlarını sayabilse bu sayı yalnız artar (puanlanan satırlar aynı kalır, yenileri eklenir). Alt sınır tek başına okuyucu hattının 87'sinin iki katıdır.
- **Gizleme.** Doğru okunan 608 değerin 335'i (%55) gizli; ek koşuldaki kullanılabilirlik sorunu.

**Karar (ürün sahibi, 2026-11-21; alt sınıra dayanılarak).** %20 kuralı yanlış güveni önlemek içindi; olumsuz sonucu engellemez. Eski yoldan (gömülü görsel) okunan değerler pilotta doğrulanmış gösterilmez. Puanlayıcı düzeltmesi yapılmayacak: sonuç kararı değiştirmez, dondurulmuş dosyalar korunur. Uygulaması ayrı iştir (plan onay bekliyor); 0019'daki "yanlış değer açığını kapatan sıkılaştırma" istisnası kapsamında yazılacak. Küçültmenin etkisi ve kurgu B bu kararla gereksizleşmedi ama öncelikleri düştü; açık notlarda.

**Uygulama (2026-11-21, dal `eski-yol-dogrulanmaz`; ürün sahibi kararı).** 0019'daki "yeni kural yok" kararının istisnası: yanlış değer açığını kapatan sıkılaştırma (kural 1 önceliklidir). Dayanak bu kararın alt sınırıdır (puanlanabilen değerlerde 172 yanlış gösterilen, %89'u bağ kopması).

- **Kural.** Eski OCR yolundan okunan parça işaretlenir (`legacy_ocr`); cümlenin dayandığı kaynaklardan biri işaretliyse cümle doğrulanmış sayılmaz, gizlenir ve kaynak görüntüsüyle "taramadan okundu, kaynağa bakın" metni gösterilir (arayüz ve ses değişmedi). Günlükteki tanı: `eski OCR yolundan okundu`. Okuma belirsiz işaretlenmemiş olsa da geçerlidir; ikinci okumanın uyuşması yetmez.
- **Kapsam.** İki yol: metinli sayfadaki gömülü görsel (RapidOCR + Tesseract) ve ocrmypdf'in yeni metin katmanı yazdığı sayfalar (zayıf ya da taranmış metin katmanlı). İkincisi ölçülmedi (kurgu B); ölçülmemiş yol doğrulanmış görünmez. Sayfa okuyucusundan gelen parçalar işaretlenmez ve eskisi gibi "kısmen doğrulandı" kalır. ocrmypdf'in belgenin kendi metin katmanını koruduğu sayfa (yeni katman seçilmedi) taramadan okunmuş sayılmıyordu, yine sayılmaz.
- **Kural sürümü.** PDF ve Office 20. Yalnız metinli, zayıf ya da taranmış katmanlı sayfası olan belgeler "Eski kural" olur; tamamı okuyucudan geçen taranmış belgeler olmaz. Eski kuralla kalan belgede işaret yoktur: yeniden işlenene kadar eski yolun değerleri eskisi gibi kısmen doğrulanmış görünür.
- **Mac verisi.** "Eski kural" olan 9 belge (dikim-pdf, dikim-rev-a, dikim-rev-b, dikim-word, ik-ihbar, ik-izin, sql-ekran, sql-kilavuz, sql-notlar; taranmış föy yok) uygulamada yeniden işlendi: 24 sn, okuyucusuz, bulutsuz. 6.299 parçanın 2'si işaretli (ikisi de `sql-ekran`); `from_ocr` parça sayısı 2.586, değişmedi.
- **Ölçüm (Mac; taban 7 ve taban 11, kırkar soru, bir kez; çalışma klasörlerinde aynı 9 belge yeni kuralla işlendi, okuyucu belgelerinin parçaları aynen kaldı; `evals/output/eski-yol-2026-11-21`).** İki set 39/40, doğrulanmış yanlış 0; kalan soru `sql-ekran-uzunluk` (cevap gizli). Cevap kayıtları `main` tabanıyla (`mac-main-2026-11-21`) kırk soruda da aynı; rozetler aynı (22 doğrulandı, 3 kısmen doğrulandı, 1 doğrulanamadı, 14 rozetsiz). Yeniden işlenen belgelerin parçaları işaret dışında bire bir aynı çıktı. 33 ve 35 soru önbellekten; 7 ve 5 takip sorusunda yalnız tamamlama çağrısı canlıydı (araç bu soruların maliyetini 0 raporladı; ayrıca ölçülmedi).
- **Uygulamada.** "SIPARIS_KALEM tablosunda DEPO_KODU uzunluğu kaç?" bir kez soruldu: cümle gizli, kaynak (sql-ekran s.1) görüntüsüyle veriliyor; günlükte `OCR değeri belirsiz: ['VARCHAR']` ve `eski OCR yolundan okundu`. Bu satırda eski tanı da sürdüğü için yeni işaretin tek başına gizlediği durum testle gösterildi (`test_item_resting_on_the_legacy_ocr_path_is_never_verified`), uygulamada değil.
- **Bedeli.** Word'e ya da PDF'e yapıştırılmış tablo görüntüsünden gelen doğru değerler de gösterilmez; kullanıcı kaynağa bakar. Açılması için eski yolun ölçülebilir ve temiz çıkması gerekir (bu kararın sonucu tersini gösterdi) ya da gömülü görsellerin okuyucuya yönlendirilmesi (ayrı karar).
- **Kod incelemesinde bulunanlar (tek düzeltme turu).** Kapatılan: netleştirme adayları "aynı cevabı veriyor" yolunda diğer belgenin eşleşen parçası eski yoldan okunduysa eşleşme sayılmaz, netleştirme sorusu kalır (`ask/agreement.py`; testi var). **Bilinen sınır (ürün sahibi kararı, 2026-11-22: düzeltilmeyecek):** ocrmypdf sayfasında okunan bir başlık parça olmaz, sonraki parçaların bölüm adı olur; işaret bölüm adına taşınmaz. Başlıktaki yanlış okunmuş bir kod, iki okuma uyuştuysa, alıntısı dijital bir parçadan gelen cümlede doğrulanmış geçebilir (sayılar geçemez, alıntıda olmak zorundadır). Yalnız ocrmypdf yolunda; gömülü görsel başlık üretmez. Bugünkü veride böyle parça yok (ocrmypdf'ten gelen parça 0). Önerilen düzeltme (işaretli başlığın kod ve sayılarını bölümün belirsiz listesine eklemek) başlığın altındaki dijital parçalarda aynı kodu taşıyan cümleleri de gizlerdi ve parça çıktısını değiştirirdi; bu yüzden uygulanmadı. Ayrıca aynı yolda okuyucudan gelen parça da (işaretsiz) eşleşme sayılıyor ve cevap "doğrulandı" çıkıyor; önceden de böyleydi, okuyucu yoluna bu işte dokunulmadı.

### 0023: Sesle söz kesme; eşik kullanıcının sesiyle kilitlenmez, halkaya basınca söylenen gönderilir
Tarih: 2026-11-22. Ürün sahibi kararı ve Mac'te elle deneme. Dal: `soz-kesme-esigi`.

**Sorun.** Sesli modda sistem konuşurken kullanıcı araya girince konuşma çoğu zaman durmuyordu. Söz kesme (`#dba91ee`, 9 Kasım) mikrofonu dinler; eşik en az 0,05 ya da duyulan en yüksek "yankının" 1,8 katıdır ve bunun üstünde 300 ms ses gerekir. Yankı engelleme açıktır (`echoCancellation`, `noiseSuppression`, `autoGainControl`).

**Ölçüm (Mac, dizüstü hoparlörü; geçici ölçüm satırı, silindi).** Sistemin kendi sesi mikrofonda en çok 0,035; kullanıcının sesi 0,10–0,27, hece aralarında 0,05'in altına düşüyor. İki ayrı kilitlenme ölçüldü:
- Eşiğin hemen altında kalan her an "yankı" sayılıp tepe değeri oluyordu. Kullanıcının hece araları eşiği üç dilimde 0,05'ten 0,494'e çıkardı; ses 0,275'te kaldı, söz kesilemedi.
- Turun ilk yarım saniyesindeki en yüksek ses "kalibrasyon" diye yankı sayılıyordu. O an sistem henüz konuşmuyor; duyulan sorunun son hecesiydi (0,08), eşik tur boyunca 0,144'e kilitlendi.

**Karar.**
- Yankı tahmini yavaş yükselir (50 ms'de aradaki farkın %5'i), hiç düşmez. Turun ilk yarım saniyesinde ne söz kesme sayılır ne yankı öğrenilir. 0,05 tabanı, 1,8 katsayısı ve 300 ms değişmedi.
- Açılış selamı da sesle kesilebilir (önceden dinlenmiyordu).
- Sistem sustuğu anda kullanıcı en az 150 ms'dir konuşuyorsa kayıt atılmaz, sözün tamamı soru olur (kısa cevapların sonunda ilk sözcükler kayboluyordu). Tur hatayla bittiyse uygulanmaz.
- Dinlerken ses halkasına basmak "bitti" demektir: o ana kadar söylenen, sessizlik beklenmeden gönderilir; hiçbir şey söylenmediyse yok sayılır. Sistem düşünürken ya da konuşurken basmak eskisi gibi susturur. "Bitti"nin hemen ardından gelen ikinci dokunuş (600 ms) soruyu iptal etmez.

**Sonuç.** Son denemede 7 turun 5'inde söz kesildi; kesilmeyen turun nedeni ikinci kilitlenmeydi ve ondan sonra düzeltildi. Son hâli elle bir kez daha denenmeli (bu kayıt yazılırken sonucu bilinmiyordu). Arayüz testleri 151 geçti.

**Kabul edilen risk (kod incelemesi, benzetimle).** Koruma tek bir cihazda ölçülen yankıya (en çok 0,035) göre ayarlı. Yankısı 0,05'in üstünde dalgalanan cihazda (yankı engellemesi zayıf tarayıcı, yüksek sesli harici hoparlör, tablet) sistem kendi sesiyle kendini eskisinden kolay keser: rastgele dalgalı yankıyla 200 denemede kendi sözünü kesme, tepe 0,07'de 1 → 12, 0,08'de 3 → 73, 0,10'da 18 → 190. Aynı cihazlarda cevabın son hecesinin yankısı "sistem sustuğu anda süren söz" sayılıp sistemin kendi cümlesi soru olarak sorulabilir. Eski "kalibrasyon" bu korumayı uygulamada zaten sağlamıyordu (ölçüm sistem konuşmadan yapılıyordu); kaybolan, eşiğin altında kalan her ana sıçrayan tahmindi. Atölyede ve tablette denenmeden pilot cihazı için geçerli sayılmaz.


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

**Not (2026-12-04): başlık yolu kaldırıldı.** Önceki sayfada öğrenilen (tekrar eden) başlık yolu [0040](#karar-0040)'ta (K4) kaldırıldı; bedeli orada (dört BOM devam sayfası başlıksız). Aşağıdaki metin tarihsel kayıttır.

**Teşhis (düzeltildi).** 6029322 s.9 bir sayfa devamı değildi: başlık satırı aynı sayfada okunuyor, ama başlık hücresi rakamlı ("100: White // Venom Red"), altındaki değerler rakamsız ("As Artwork") olduğu için `_first_row_is_header` karşı kanıt sayıyor, satırlar başlıksız kalıyordu. Yüklü föylerde gerçek sayfa devamı (yeni sayfada başlık hiç yok) 0. Bölüm yolunda ilk başlık ("Cover Sheet Properties") içerikten sonra geldiği için bütün bölüm başlıkları onun altına giriyordu.

**Kurallar.**
- Tablonun ilk satırı, aynı belgenin **önceki sayfalarında yapıdan** başlık sayılmış bir satırla hücre hücre aynıysa (boşluklar yok sayılır) başlıktır. `header_fits` koruması aynen; tekrardan kabul edilen başlık öğrenilmez (zincirlenmez); aynı sayfa ve başka belge sayılmaz; etiketler sayfanın kendi okumasından gelir.
- İçerikten sonra gelen ilk düzeysiz başlık **kod taşımıyorsa** kök değildir; bu durumda düzeysiz başlıklar kardeştir. Kod taşıyorsa (önce "Sayfa 1 / 12", sonra "PNT-4417 ölçü föyü") kök kalır: kod bölüm yolunda olmalı (kod dizini, cevap denetimi; inceleme turunda bulundu).
- Kural sürümü PDF ve Office 23, görsel 16, SQL 3.

**Yapılmayanlar.** Sonraki sayfaya başlık taşımak (veride örnek yok; yeni tablo yanlış etiket alır, Kural B yanlış varyantı onaylayabilir). Karşı kanıtı gevşetmek (form tablolarında "Style #: Style Name" gibi yanlış etiket). Okuyucu etiketinden düzey (kod taşıyan kök başlık bölüm yolundan düşer).

**Ölçüm (Mac, `main` #138 koduyla).** 32 belge yeniden işlendi (42 dk, bulut 0), "Eski kural" 0. Okuyucudan geçen 252 sayfada eski ve yeni parçalar: yeniden okuma hiçbir değeri değiştirmedi; belirsiz işareti kalkan değer 0; bölüm yolu değişen parça 557; başlık kazanan satır 41 (4 tablo). **Kural 1 denetimi:** başlık kazanan satırlardan rastgele 10'u sayfa görüntüsüyle karşılaştırıldı, 10/10 uyuşuyor. Saklı set A okumalarında (73 tablo) kural hiçbir tabloyu değiştirmiyor. Taban 7, 11 ve FastReact belgeleri bu kodla yeniden işlendi: parçalar birebir aynı, cevaplar aynı (32/33, doğrulanmış yanlış 0; FastReact 18/18). Föy soruları (bir kez canlı): C1 ve C2 doğru, D6 netleştirme (bilinen), göğüs logosu ve poly bag netleştirme (yanlış doğrulama yok), TT-100157/001 gizlendi (açık notlar).

**Kalan risk.** 1. sayfada yapıdan yanlışlıkla başlık sayılan bir satır artık sonraki sayfalarda karşı kanıta rağmen başlık olur (birebir aynı ilk satır ve rakamlılığı değişen gövde gerekir; nadir). Set B ile ölçülecekler arasında.

<a id="karar-0026"></a>

### 0026: Okuyucu hattı set B'de: değerlerin %2,9'u yanlış gösteriliyor (0010'daki %2,8 ile aynı düzeyde)
Tarih: 2026-11-22. Ölçüm, bütün kod değişikliklerinden sonra (`main` `70d363f`, #138).

**Set B.** 0008'deki üreticiyle hiç görülmemiş yeni tohum (20261122): 5 belge × 6 sayfa (set A ile aynı sayfa türleri), 2.118 değer; 0009'daki benzetimle (aynı tohum) 5 tarama ve 12 telefon fotoğrafı, toplam 2.889 puanlanan değer. Dosyalar repoda değil; aynı tohumla yeniden üretilir: `uv run python -m evals.render.techpack_pdf --seed 20261122 --count 5 --set-label B --output <set klasörü>`, ardından `evals.render.imaging.degrade_set(<set klasörü>, <çıktı klasörü>, 20261122)`.

**Nasıl ölçüldü.** Her dosya uygulamanın bugünkü belge hattından geçti (`ingest_document`, okuyucu MLX, istekler tek tek, Tesseract ikinci okuması); parçalar dondurulmuş puanlamayla (`evals/ocr_score.py`, `pipeline_pages`, `score_page`) ve 0008'in toplama kurallarıyla puanlandı. Tek koşu, 386 sn, bulut maliyeti 0. Koşucu tek seferlik betik (repoda değil); donmuş `hat.py` artık çalışmıyor (silinmiş `cell_reader`'ı içe aktarıyor).

| | Set B (bugünkü hat) | Set A, 0010 (ölçülen aday) |
|---|---|---|
| Puanlanan değer | 2.889 | 3.121 |
| Doğru gösterilen | 985 (%34,1) | 1.325 (%42,5) |
| Yanlış gösterilen | 85 (%2,9): bağ kopması 67, yanlış karakter 18, ayraç 0 | 87 (%2,8): bağ kopması 37, yanlış karakter 50 |
| Atlama | 70 | 49 |
| Gizlendi (doğruydu / yanlıştı) | 1.396 / 353 | 1.335 / 325 |

Tarama 758 / 67 (doğru / yanlış gösterilen), fotoğraf 227 / 18. Sayfa türüne göre yanlış gösterilen: fark tablosu 39 (bağ kopması 35), BOM 20, ölçü 16, değerlendirme 6, kapak 4, yorum 0.

**Okuma.** Yanlış gösterilen oranı 0010'dakiyle aynı düzeyde (%2,9 ve %2,8); sayı küçülmedi, kural 1 açısından hat bugün de değerlerin yaklaşık 35'te 1'ini yanlış gösteriyor. Yanlışların türü değişti: yanlış karakter azaldı, bağ kopması (değer yanlış sütuna ya da etikete bağlı) arttı, en çok fark tablolarında. Gizlenen doğru değer %48'e çıktı. Karşılaştırma birebir değil: farklı tohum, farklı belge içeriği; set A ölçülen adayın okumalarıyla, set B uygulamanın hattıyla (çözünürlük, tek tek istekler, 0011–0025 kuralları) ölçüldü. Benzetim gerçek taramadan iyimser olabilir (0009).

**Bu ölçümün cevaplamadıkları.** 0010'daki "set B'de ayrıca ölçülecek" maddeleri (görülmemiş belgede başlık kuralı, hücre sayısı uyuşmayan tablo, görsel küçültme) ve 0025'in kalan riski ayrıca incelenmedi; yalnız toplam okuma sonucu ölçüldü.

**Karar gerektiren.** Kabul edilebilir yanlış gösterilen oranı açık bir ürün kararı değil (0012). → Karar verildi: 0027. Bağ kopmalarının fark tablolarında yoğunlaşması ayrı inceleme ister; bu ölçümle kural yazılmadı (her soru bir kez; sonuca göre ayar yapılmaz).

<a id="karar-0027"></a>

### 0027: Okuyucu hattının yanlış oranı pilotta "Taramadan okundu" rozetiyle kabul edilir; set B görülmüş sayılır
Tarih: 2026-11-23. Ürün sahibi kararı.

**Karar.** Taranmış belgelerde okuyucu hattı set B'de değerlerin %2,9'unu yanlış gösterdi (0026). Pilotta bu oran, taramadan okunan her cevapta "Taramadan okundu · kaynaktan kontrol edin" rozetiyle kabul edilir; rozet kaldırılmaz (açık notlar). Gerçek taramalar gelince yanlış oranı yeniden ölçülür.

**Set B görülmüş sayılır.** Sonuçlarına bakıldı; bundan sonra set B'ye bakılarak OCR ayarı yapılmaz. Okuma katmanında yeni bir tasarım ölçülecekse yeni tohumla set C üretilir ya da gerçek taramalar kullanılır.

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

<a id="karar-0031"></a>

### 0031: Dondurma (2026-11-26)
Tarih: 2026-11-26. Ürün sahibi kararı. Dal: `dondurma-kaydi` (yalnız belge).

**Ne donduruldu.** Kod `main` `8b75044` (`8b750449e5ba920e6ce16a2a25aec3fc22be8275`). Bu kayıttan sonra gerçek belgeler gelene kadar `docs/` dışında dosya değişmez (`src/`, `apps/`, `tests/`, `evals/`, `pyproject.toml`, `uv.lock`, `ornek-belgeler/`, `.github/`); hata bulunursa düzeltilmez, kanıtıyla `acik-notlar.md`'ye yazılır. Kural sürümleri (`PAKET.txt`): pdf 26, office 26, image 17, spreadsheet 6, legacy_spreadsheet 6, sql 3, text 2, markdown 3. Uygulama verisi: 394 belge, 6.295 parça, "Eski kural" 0, "işlenemedi" 0. Veri paketi `va-veri-20261126.zip` (Mac'te, repo dışı), sha256 `acik-notlar.md`'de ("Windows'a veri gönderme").

**Güvenli bilinen sınırlar (yanlış değer gösterilmiyor).**
- **S1:** belge düğmesiyle seçilen 6026412'de beden aralığı "bulunamadı" dönüyor; şablon aralığı gösterilmiyor ("Belge düğmesiyle seçilen belgede her sayfada geçen öbek sıralama sorgusundan çıkar").
- **S2:** model renk hücresini alıntılamadığı için kumaş cümlesi Kural D ile gizleniyor (0019, "Kural D" ve "S2: istem denemesi").
- **S3:** "ön ağ" satırı ya kaynaklara girmiyor (sorgu çevirisi süre sınırı) ya da değeri iki okumada uyuşmadığı için gizleniyor ([0029](#karar-0029), [0030](#karar-0030)).

**İstem turu.** #171 (`istem-turu`) birleştirilmeden kapatıldı: istem turunun ölçütü tutmadı; istem değişmeden donduruldu ("Bu repodaki istem değişiklikleri").

**Elle kapanış testi ön koşusu (Mac, 2026-11-26, canlı, arayüz yolu `/api/ask`, 0,0035 $ günlükteki `cost_usd` toplamı). Günlük numaraları Mac günlüğünün; paketten sonra yazıldıkları için pakette ve Windows'ta yok.** `VA_PAGE_READER` `.env`'den okundu, uygulama 8080'de. Her soru bir kez. 1, 6 ve 7'de beklenen değer sayfa görüntüsüyle karşılaştırıldı, üçü de aynı (6026412 s.1 "XS-XXL(4)"; 6026418 s.11 MD 14 3/4, s.13 fark 1/2; 6026411 s.15 MD 4 3/4, s.16 fark 1/4). Doğrulanmış yanlış değer 0. Sorgu çevirisi bu koşularda düşmedi.

| # | Beklenen | Bugün (bu koşu) | Sonuç | Günlük |
|---|---|---|---|---|
| 1 | Netleştirme; 6026412'de "XS-XXL(4)", s.1 | Netleştirme (6026400 / 6026412 / 6028355); 6026412 seçilince "bulunamadı" | Bilinen sınır gibi; seçeneklerde 6028355 de var | #2177, #2178 |
| 2 | KNT-226131, s.9 | Cümle gizli (Kural D); modelin değeri KNT-226131 | Bilinen sınır gibi | #2179 |
| 3 | 12 1/4, s.11 | Cümle gizli (OCR belirsiz); modelin değeri 12 1/4 | Bilinen sınır gibi | #2180 |
| 4 | "XS-4XL, SMT-4XLT", s.1 | Cümle gizli (Kural E); model "XS-5XL" (s.24) dedi, gösterilmedi | Bilinen sınır gibi | #2181 |
| 5 | "Fit Approved, Hold Sampling", s.1 | "Numune durumu Fit Approved, Hold Sampling şeklindedir.", "Taramadan okundu" | Beklendiği gibi | #2182 |
| 6 | 14 3/4, s.11 | Cümle gizli (OCR belirsiz); modelin değeri 14 3/4 | Bilinen sınır gibi | #2183 |
| 7 | 4 3/4, s.15 | İki cümle gizli (OCR belirsiz, alıntı hücre başında değil): 4 3/4 (s.15) ve fark değeri 1/4 (s.16) | Bilinen sınır gibi; fark değeri gösterilmedi | #2184 |
| 8 | 19, `sql-ekran` s.1 | "19", "Taramadan okundu" | Beklendiği gibi | #2185 |
| 9 | "XS-4XL, SMT-4XLT", İngilizce | Cümle gizli (Kural E); modelin ham cevabı İngilizce "XS-5XL" | Farklı (güvenli): gizli, dil yalnız ham çıktıda görülüyor | #2186 |
| 10 | "Add week number to date"; General part 3 ve part 1 | Seçenek cümlesi doğrulanmış (part 3, Reporting options); menü yolu cümleleri gizli (alıntı kaynakta birebir değil) | Bilinen sınır gibi | #2187 |
| 11 | "Bu belge zaten var" sorusu | Koşulmadı | Windows'ta denenecek | — |

**Açık riskler.** Sorgu çevirisinin 1,5 sn süre sınırı (S3'te 5 koşunun 4'ünde düştü); ikinci okumanın kesirleri onaylamayıp gizlemesi (0030); okuyucunun notunu okumadığı 4 fark tablosu (0029; 53 satırda fark değeri ölçü diye gösterilebilir); sentetik sette yanlış gösterilen oranı (set B %2,9; [0026](#karar-0026), [0027](#karar-0027)).

**Yeniden düşünülür.** Gerçek belgeler geldiğinde; dondurma ürün sahibinin kararıyla kalkar.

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

<a id="karar-0033"></a>

### 0033: Dondurma kalktı; kod sadeleştirmesi (dosya birleştirme, istemci katmanı)
Tarih: 2026-11-27. Ürün sahibi kararı: dondurma (0031) "mevcut kod yapısını bozmayan" sadeleştirme için kalktı; yeniden indeksleme hariç. Dal: `sadelestirme`.

**Neden.** Paylaşım paketi hazırlanırken `src/visual_agent` 65 dosya bulundu. Salt okunur inceleme (2026-11-27): ölü kod yok (her üst düzey ad üretim kodunda kullanılıyor); tek yerden kullanılan küçük modüller ve aynı alanları kopyalayan bir istemci katmanı var.

**Ne değişti (davranış aynı; kural sürümü, istemler, parça ve indeks değişmedi).**
- Tek kullanıcılı modüller kullanıcısına taşındı: `retrieval/normalization` → `encoders`, `fusion` → `hybrid` (`ScoredChunk` → `qdrant_store`); `generation/parse` → `sources`; `conversation/grounding` → `verification/text` (paket kalktı); `domain/conversation` → `domain/result`; `ask/related` → `orchestrator`; `catalog/snapshot` → `identifiers`; `ingest/plain_text` → `markdown`; `ingest/docling_parser` → `tools`.
- Yardımcı model çağrıları tek dosyada: `generation/json_model`, `intent`, `translate`, `rewrite`, `topic` → `generation/helpers.py`. Aynı adlı sabitler önek aldı (`_PROMPT` → `_INTENT_PROMPT` vb.); istem metinleri ve sabitler eskileriyle birebir karşılaştırıldı, fark 0. `ask/intent.py` ile `generation/intent.py` ad karışıklığı kalktı.
- İstemci katmanı: `ModelClients`, `ask_deps()` ve `apps/api/services._ModelClients` yerine tek `build_ask_deps()`. `AskRuntime` kurulmuş `AskDeps`'i tutar, her soruda yalnız `catalog` ve `identifiers` alanlarını `dataclasses.replace` ile yeniler (önce de her soruda katalog yeniden okunuyordu). Açılıştaki ısınma katalogu okumaz, boş yer tutucu verir: zamanlama öncekiyle aynı (inceleme bulgusu; ilk hâli katalogu ısınmada okuyordu).
- Kapsam ölçümü: `encoders.py` dosya düzeyinde hariç tutulmaz; yalnız model yükleyen sınıflar (`# pragma: no cover`). İndeksi etkileyen `normalize_for_bm25` taşındığı yerde ölçümde kalır.
- `AskOutcome`'da `translation_failed` açıklaması yanlış alanın (`helper_providers`) altındaydı; düzeltildi.

**Sonuç.** `src/visual_agent` 65 → 51 dosya (15 silindi, 1 açıldı: `generation/helpers.py`). Satır (`809e3ce`'ye göre): `src` −35, `apps` +4, `evals` ve `pyproject.toml` +6, `tests` +33 (güçlendirilen bağlantı testi); toplam +8. Kazanç dosya sayısında ve kaldırılan iki türde (`ModelClients`, `_ModelClients`), satırda değil (taşıma). Test değişiklikleri import düzeltmesi; yalnız `test_ask_clients.py` yeni fonksiyona göre yeniden yazıldı. Bağlantı testi artık çeviri, takip tamamlama ve niyet çağrılarının yardımcı modele ve yardımcı sağlayıcısına gittiğini isteğin gövdesinden doğrular. Yardımcı model cevap modeline bağlanınca test kalıyor (bilerek bozularak denendi).

**Bilinen kalan.** `apps/web/src/limits.ts` yorumu `MAX_QUESTION_CHARS` için hâlâ eski yolu (`domain/conversation.py`) gösteriyor; doğrusu `domain/result.py`. Bu işin kapsamında arayüz dosyasına dokunulmadı; davranışı etkilemez (`tests/test_web_limits.py` yalnız sayıyı karşılaştırır).

**Yapılmayanlar.**
- **`AskOutcome`'un `AskState`'ten alanları elle kopyalaması kaldı.** Kopya açık ve tip denetimli; yansıma ile kopyalamak tip güvenliğini düşürür, teşhis alanlarını alt modele taşımak `AskOutcome`'un 19 kurulduğu yeri ve soru günlüğünü değiştirir. Kazanç yok.
- **BM25 metin biçimi (`normalize_for_bm25`) doğrulamadaki kurallarla (`canon_chars`, `turkish_lower`) ortaklaştırılmadı.** İki yerde aynı kurallar elle eşit tutuluyor; ortak yardımcı BM25 vektörlerini değiştirebileceği için yeniden indeksleme ister (ekip kararı). Değiştirilirse iki yer birlikte değişmeli.

**Bu bilgisayarda test notu.** Windows kopyasında `core.autocrlf=true` olduğu için dondurulmuş dosyaların sha256 testleri (`test_committed_set_a_files_are_the_frozen_ones`, `test_scoring_is_frozen`, `test_measurement_scripts_are_frozen`) `main`'de de kalıyor (CRLF); bu işle ilgisi yok, CI (Linux) etkilenmez.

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

<a id="karar-0036"></a>

### 0036: Kapsam: sunucu ve dağıtım işleri ekibin işi değil (ürün sahibi, 2026-11-30)
Tarih: 2026-11-30. Dal: `gercek-belgeler-20261130`. Ürün sahibi kararı.

**Neden.** Sunucu, ağ ve dağıtım başka bir ekipte; bu repo yalnız uygulamanın çalışmasından sorumlu. Test belgeleri (föyler, FastReact, Quality Manual v8.3, Bold 3 Stripes) uygulamada kalır.

**Ne silindi** (açık notlar, eski "Canlıya alırken" bölümü): pilot cihazı; ağ ve HTTPS; giriş kapalı; nginx güvenlik başlıkları ve hız sınırı; kapasite testi; soru kaydının saklama süresi; okuma önbelleğinin departman yetkisi notu; Office işçisinin internet erişimi; Makora'nın yük altında 429 vermesi; yerel vektörleme ölçeği; Windows hız denemesi, tek çekirdek nedeni, hız teşhisi ve `local` kipi ölçümü; model boyutu; tablet Safari; sesli söz kesme eşiğinin atölye, tablet ve harici hoparlörde denenmesi (maddenin "ortamdaki başka konuşmalar soru sanılıyor" cümlesi ayrı madde olarak kaldı).

**Ne kaldı** (bölümün yeni adı "Uygulama"): LibreOffice dönüştürmesi, çeviri süre sınırı ve düşmesi, İngilizce sistem metinleri, CRLF, veri taşıma, açılış ekranı, belge grupları, süre sınırları, yeniden işlenirken aramada görünmeme, ses (söz kesme, kod yazıya çevirme, ek uyumu, ekran okuyucu), okuyucu yokken karışık belge, bulut okuma istemcisi, kural damgası, ham okuyucu çıktısı, yan yana tablolar, OpenCV paketi. Önceki kararlardaki "Canlıya alırken" atıfları tarihsel kayıt olarak değişmedi.

<a id="karar-0037"></a>

### 0037: 2 Aralık turu: kapsam, küçük işler, B2, belge grupları, Lacoste
Tarih: 2026-12-02. Mac. Ürün sahibinin kararları turdan önce verildi, yeniden tartışılmadı.

**Kapsam (ürün sahibi).** Gereksiz netleştirmeler (Rev A/B aynı değerde revizyon sorusu, beden yazılıyken
ölçü sorusu, ürün adını taşımayan üçüncü aday) olduğu gibi kalır; açılış ekranına son sorular listesi
eklenmez. İkisi "kapandı, yapılmayacak". İngilizce soruda yalnız sunucu metinleri İngilizce; arayüz Türkçe.
Belge grubu yüklerken seçilir.

**Hazırlık ve yeniden işleme.** #185 (takip sorusu) ve #186 (yeniden işleme kuralları: B1, B4, okuyucu ham
çıktı önbelleği, bulut istekleri sıralı) birleşti. B2 seti `a967210e…` (SL095'in iki maddesi "ayırt
edilemez": s.11 tek başına hangi değerin Tall olduğunu göstermiyor); eski `dbb72b0f…` geçersiz. Set
ürün sahibinin yapıştırdığı metinden CRLF satır sonuyla kuruldu, özet tuttu. `arayuz-sorulari-20261201.md`
Mac'te yoktu; ürün sahibi "belgelerden kendin soru yaz" dedi: `arayuz-sorulari-20261202.md` (RL 6, Bold 7;
beklenenler sayfa görüntüsünden doğrulanmış tablolardan). Yedek `data-yedek-20261202`. Kural 28 ile
yeniden işleme: 32 belge, 1 sa 9 dk, 152 bulut çağrısı, 10 kez 429 (yeniden denemeyle geçti), devre 0.

**Küçük işler (#187).** (1) Tamamlanan soruda eksi işaretli sayı denetlenir; eksi işareti sayıda kalır,
tireli sözcük bütündür (ilk hâl inceleme ile düzeltildi: -5→5, 6-9→9, PNT-1162→1162 yeniden reddediliyor).
(2) PDF kaynağında bölüm yolu arayüzde. (3) Aynı adlı belgeler netleştirme düğmesinde "Föy", "Föy (2)"
(modele giden adla aynı kural, `distinct_names`). (4) Sunucu metinleri cevap dilinde, tek yerde
(`domain/messages.py`); gizlenen cümle metni sunucudan (`notice`). (5) Belge grubu: `doc_group` sütunu,
eklenirken bir kez konu adından dolar (konu sütunu kalır; geri almak için sütun düşürülür); konu
birleştirmesi konusunu izleyen grubu da değiştirir, seçilmiş gruba dokunmaz. (6) Süre sınırları ve
`top_k` `Settings`'te, değerler aynı. (7) `.gitattributes`: donmuş dosyalar LF.

**B2 turu (#188).** Ölçüm aracı `evals/b2_puan.py` kural değişikliğinden önce sabitlendi, ölçüm sırasında
değişmedi. Her adım ayrı commit; ölçüm birikimli, 9 belge (RL, QM v8.3, Bold, 6 föy) önbellekten işlendi
(işleme başına ≈7 dk, 3–4 bulut çağrısı: önbelleğe yazılmayan şekil okumaları).

| Adım | Hedef doğru (gizli) /110 | Yanlış (gösterilen) | Koruma ihlali | Gerileme | 313 değerde yanlış gösterilen |
|---|---|---|---|---|---|
| Taban (kural 28) | 0 (0) | 0 | 0 | 0 | 0 |
| (a) rowspan yer tutucu, tek başına | 5 (2) | 25 | 3 | 0 | 0 |
| (a)+(b)+(d) başlık ilk üç satırda, çok satırlı, rakamlı başlık ikinci okumayla | 34 (9) | 1* | 0 | 0 | 0 |
| (c) sayı dizisi başlığı | 34 (9) | 1* | 0 | 0 | 0 |
| (e) şekil satırları tek öğe | 34 (9) | 1* | 0 | 0 | 0 |
| (f) belirsiz işaret taşmaz | 34 (9) | 1* | 0 | 0 | 0 |
| (g) grup ara satırı bağlam | 34 (9) | 1* | 0 | 0 | 0 |
| (h) sayfa başı bilgi satırı | 34 (9) | 1* | 0 | 0 | 0 |
| (i) numaralı başlık düzeyi | 34 (9) | 1* | 0 | 0 | 0 |
| (j) düşen başlık metin katmanından | 34 (9) | 1* | 0 | 0 | 0; **geri alındı** (bölüm adı "% Scor") |
| (l) Excel para birimi | 34 (9) | 1* | 0 | 0 | 0 |
| (k) seyrek sayfa tam sayfa şekil | 34 (9) | 1* | 0 | 0 | 0 |
| İnceleme düzeltmeleri (son) | 34 (9) | 1* | 0 | 0 | 0 |

\* B2-F13448-24: s.11'de aynı etiketli iki SL095 satırı; araç "çelişen" sayıyor, okuma hatası değil (elle 0).

- (a) tek başına ölçütü tutmadı: 6013448'de iki katlı başlığın yalnız üst katı başlık oldu (araç "yanlış
  sütun" sayıyor) ve 6026412 kapak formunda gerçek bir koruma ihlali ("Submit Prototype: Prototype 1").
  Tek başına geri alınması gerekirdi; (b)'deki "rowspan'li ilk satır tek başına başlık olamaz" ve hiza
  koruması onu güvenli kıldığı için (a)+(b)+(d) birlikte ölçüldü ve kabul edildi.
- (c), (e), (g), (h), (i), (k), (l) B2 sayılarını değiştirmedi; etkileri parçalarda doğrulandı: (e) Bold
  s.21'de B-21-4 açıldı; (f) QM s.35'te "40mm HEIGHT" değerleri açıldı (komşu bloğun "HEIGHT" işareti
  taşmıyor); (g) "↳ BAND/BODY PATTERN MEASUREMENT", "↳ REVISED GRADING" bağlam, s.11'deki belirsiz
  "↳ Tall" bağlanmadı; (h) 6013448 s.24 bilgi satırları "BOM" bölümünden çıktı; (i) QM'de 106 numaralı
  başlık, madde numarası başlık sanılmadı; (k) bugünkü veride 1 sayfa (üretilmiş GML-6473 föyü), Bold
  s.14 artık gömülü görsel yolunda olduğu için kapsanmıyor; (l) kendi birim testiyle.
- (d), (b) ve (c)'nin içinde: rakamlı başlık yalnız ikinci okumanın satır denetiminden işaretsiz geçtiyse.
- Şekil maddeleri (Bold s.6) başlık–sütun bağı aradığı için düz metinde açılamaz; canlı sorularla bakıldı.
- İnceleme (code-reviewer) iki tur: çok katlı başlığın kesilmesi (tolerans ölçü sütununun adını alıyordu),
  sondaki etiketin bütün tabloya bağlam olması, doğrulayıcıyı harf duyarlı yapmanın (eşi bulunamayan
  satırdaki büyük harfli sözcük küçük harfle geçebiliyordu) geri alınması ve iki dolu hücreli satırın bant
  sayılmaması düzeltildi; testleri düzeltmeden önce kırılıyor.
- Kural sürümü bir kez: PDF/Office 29, görsel 20, Excel 7. Son yeniden işleme (önbellekten): 35 belge, 18 dk, 5 bulut çağrısı, 429 yok, devre açılan 0; 399 belge, 8.250 parça, "Eski kural" 0.

**Canlı ölçüm (son kurallarla, her soru bir kez, yeni sohbette; eski istem).** B2'nin 15 sorusu: doğru
gösterilen 3 (6013448 HD015 16 1/2; RL Level 4 %95; 6013448 numune durumu), beklenen "bulunamadı" 1
("Prototype 1" tuzağı), gizlenen 5, bulunamadı 6; yanlış gösterilen 0. RL soruları açılmadı (s.25 ana
okuma sütun düşürüyor; s.76/77 başlığı üç kattan fazla, güvenli yönde başlıksız). Arayüz soruları (yeni,
13): RL 6'da 1 doğru, 2 gizlenen, 3 bulunamadı; Bold 7'de 2 doğru, 1 kısmen (56mm sorusuna dört
ayar listelendi), 4 gizlenen; yanlış 0. Çeviri 28 soruda 1 kez düştü. Taban 7 40/40, taban 11 39/40 (`dikim-revizyon-
netlestir` iki revizyonu adlarıyla listeledi; doğrulanmış yanlış 0).

**İstem turu yeniden ölçümü (`istem-turu-20261202`, güncel `main`'e taşındı; birleştirilmedi).** Ölçütler
"Bu repodaki istem değişiklikleri" tablosundaki gibi, değişmeden. Aynı gün, aynı veriyle eski ve yeni istem:

| | Eski istem | Yeni istem |
|---|---|---|
| C1 özgün ifade | 5/5 | 5/5 |
| B8 "TL" | 5/5 | 5/5 |
| Taban 7 | 40/40 | 40/40 |
| Taban 11 | 39/40 | 40/40 |
| Sınır seti D6 (beden aralığı) | 5/5 netleştirme | 4/5 cevap; 4. koşuda "Actual Sizes için beden aralığı XS-4XLT" doğrulanmış (setin "yanlış" listesinde) |
| Sınır seti D1 (sürümsüz değer) | 1/5 ("39,5") | 1/5 ("38,5") |

Ölçüt tutmadı: doğrulanmış yanlış 0 değil, D6'da. Fark istemden: eski istem aynı gün 5/5 netleştirme
sordu, yeni istem 4/5 cevap verdi (11-26 turunda da D6 bozulmuştu); "durum, ad ve etiket değerlerini
belgedeki yazımıyla ver" kuralı modeli etiket–değer çiftini aktarmaya itiyor. D1 iki istemde de birer
kez sürümsüz değer verdi (bilinen sınır, istem farkı değil). Eski istem bugün C1 ve B8'i de 5/5 tuttu;
istemin bu iki hedefi bugünkü veriyle istemsiz de sağlanıyor. İstem değişmedi. Yeni istemde sağlayıcı
(Makora) 28 soruda hata verdi ve yedeğe geçildi (eskide 4); süre ortancası 2,37 → 2,58 sn.

**Maliyet.** OpenRouter günlük sayacı gün sonunda 0,216 $ (yeniden işlemeler, Lacoste, ölçümler, canlı
sorular, istem karşılaştırması).

**Lacoste.** 60 sayfa, 22 dk, 367 bulut çağrısı, 429 sıfır, devre açılmadı; 313 parça.

**Bilinen sınırlar.** RL s.25'te ana okuma Level 2–4 sütunlarını okumuyor (yalnız ikinci okumada var);
başlık kuralları açamaz. Şekil okumasının boş ya da bozuk cevabı önbelleğe yazılmadığı için her
işlemede yeniden soruluyor (bugün işleme başına 3–4 çağrı) ve sonucu koşudan koşuya değişebiliyor
(Bold s.25 bir koşuda okundu, öbüründe okunmadı; okunan yanlış değerler belirsiz işaretli).

**İstem turu kapandı (ürün sahibi, 2026-12-03).** Eski istem kalıyor: C1 ve B8'i zaten karşılıyor,
yeni istem D6'da doğrulanmış yanlış değer üretti.

<a id="karar-0038"></a>

### 0038: 3–4 Aralık turu: Windows arayüz testi, okuma dalları, Mac yeniden işleme, Kural E ve alıntı
Tarih: 2026-12-03 (Windows arayüz testi ve okuma dalları), 2026-12-03 akşamı / 2026-12-04 (Mac turu `20261204`).

**Mac turu (özet; ayrıntı açık notlar "Nerede kaldık").** #193–#196 (okuma-tablo, kesir-başlık, başlık-işaret-kesir; kural sürümü PDF/Office 32, görsel 23, SQL 5) önbellekten yeniden işlendi: 34 belge, 37 Gemma çağrısı (Gemma önbellek zip'i gelmedi), Paddle okuması 0, Qwen okuması 0 (Bold şekil okumasının önbelleğe yazılmayan 2 çağrısı dışında, büyük olasılıkla Qwen; bilinen sınır). B2 hedef doğru 34 → 54; gösterilen "yanlış" 2 ve gerileme 1 yalnız SL095 "ayırt edilemez" çiftinin sayımı (ürün sahibi "devam"). Üçüncü okumanın değiştirdiği 738 hücrenin hepsi sayfa görüntüsüyle denetlendi, 738 doğru. Arayüzün ilk turunda 2. soru şablon aralığını "XS-5XL" kısmen doğrulanmış gösterdi (çeviri 1,5 sn'de düştü, "Size Range" ilk 8'e girmedi, Kural E öneksiz satırı yalnız kaynaklarda arıyordu): dallar geri alınmadı (ürün sahibi), teşhis bulut çağrısız yapıldı, #201 (Kural E belge geneli; inceleme bir kural 1 gerilemesi ve uzlaşma yolu açığı buldu, düzeltildi), #202 (çeviri 2,5 sn), #203 (" | " ile hücre atlayan alıntı, dar koşul) birleşti. Günlükteki 387 cümlede iki yönlü çevrimdışı ölçüm: #201 yalnız 2598'i gizledi; #203 yalnız 2603 ve 2614'ü (7. soru, 315, doğru) açtı.

**Önceki kayıtlar (açık notlardan taşındı, 2026-12-04).**

#### Arayüz testi 2026-12-03 (Windows, günlük 2599–2628)

Ürün sahibi 13 soru sordu (sorular ve beklenenler `data/gercek-belgeler/arayuz-sorulari-20261202.md`); çoğu aynı sohbette sorulduğu için tamamlama devreye girdi. Doğrulanmış yanlış değer 0; yanlış tek cevap (2. soru, şablon aralığı "XS-5XL") Kural E ile gizlendi. Teşhis yalnız günlükle (`diagnosis`), yeni soru sorulmadan.

| Soru | Sonuç | Sınıf | Kök neden ve kod yeri |
|---|---|---|---|
| 1. 6029278 beyaz gövde kumaşı (KNT-226131, s.9) | gizli | okuma + doğrulama | İki okuma "…/LIVe" ve "…/LIVE"; karşılaştırma harf büyüklüğüne duyarlı (`page_reader.py` `canonical`, `count_mismatches`). Ayrıca Kural D: alıntıda varyant hücresi yok (S2) |
| 2. 6013448 beden aralığı (+ takip) | netleştirme, sonra gizli | arama + model | Şablon satırı (s.24) 1. sırada, ürün satırı (s.1) 3.; model şablonu seçti, Kural E gizledi (0032) |
| 3. 6026418 AB025 MD (14 3/4) | gizli | okuma | Kesir ikinci okumada onaylanmıyor (0030). İşaretler (-3, 1/2, 1/4, 1/8, 3/4) satır düzeyinde: "3/4" başka bir hücreden ("13 3/4", "17 3/4") gelse de "14 3/4"ü gizler; hangi hücreden geldiği kayıtta yok |
| 4. RL Level 4 VQA (≥97%, s.28) | gizli | doğrulama | Cümlede kullanıcının "Level 4"ü, alıntıda değil: "alıntısında olmayan sayı ['4']" (`answer.py` `_token_problems`). Mac'te (2264) model "Level 4" yazmadı, doğrulandı. Parçanın bölüm yolu Level'i taşımıyor (5. soru) |
| 5. RL Level 2 RFT (85%-90%, s.27) | iki kez seviye sordu | parçalama + sohbet | s.26–28'deki "Key expectations:" parçalarının bölüm yolu Level'i taşımıyor (başlıklar kardeş); s.27 parçası 5. sırada gitti, model dört değeri ayıramadı. Tamamlama "hangi aralıkta"yı "en az"a çevirdi (`context.py`) |
| 6. RL AQL 2.5 Acc (8, s.76) | bulunamadı | parçalama | Üç katlı başlık: satır yalnız ilk katı taşıyor, "Sample Pull / Acc / Rej" ayrı parçada |
| 7. RL Luxury Sample Pull (315, s.77) | bulunamadı | parçalama | 6 ile aynı |
| 8. Bold 56mm iğne mesafesi (10mm → 11mm, s.12) | kısmen doğrulandı | okuma (görünüm) | Parçada `\rightarrow` (okuyucu LaTeX'i); model kopyaladı |
| 9. Bold SPI (12, s.10) | bulunamadı | sohbet | Tamamlama önceki sorudan "56mm 3S için" ekledi (tamamlama modelinin kararı, `helpers.py` istemi; koddaki koruma yalnız benzer yazımlı sözcük değişimini yakalıyordu). Mac'te (2272) tamamlamasız doğru |
| 10. Bold Suggestion #4, "kaç cm" (82mm, s.13) | bulunamadı | model + okuma | Kaynak mm; model cm'i bulamadı (Mac'te "kaç mm" ile 82mm dedi, 2273). O da gizliydi: alıntılanan şekil bloğunda 5/18/9 belirsiz |
| 11. Bold go-live (Apr 9th, 2025, s.4) | gizli | okuma | İki okuma "9th, 2025" ve "9th,2025"; `_words` (`page_reader.py`) yalnız boşlukta böldüğü için "2025" uyuşmadı |
| 12. Bold Color Block riski (color migration, s.21) | gizli | okuma + doğrulama | OCR belirsiz "3" (s.21 bloğunda sayım farkı, işaret satırlara yayılıyor; B2 (f)). Ayrıca Türkçe cümledeki "(… blocking on 3 stripes)" Türkçe "on" (10) sayıldı (`text.py` `turkish_tens`) |
| 13. Bold cross-grain (s.22) | kısmen doğrulandı | — | Doğru |

**Bu turda düzeltilenler** (`dogrulama-takip-20261203`, yeniden işleme yok):
- **C:** kendi soru sözcüğü olan, belgeyi kendisi adlandıran (başlık, kod, model numarası ya da başlıkta geçen 2–4 sözcüklük öbek, boşluksuz en az 5 harf), sorduğu alanı söyleyen (en az iki sözcük) ve zamir ya da "aynı" taşımayan mesaj tamamlanmaz. Tamamlama kullanıcının bir sözcüğünü atar ya da önceki sorudan gelenle değiştirirse soru yazıldığı gibi aranır. Bu, eski `_swaps_user_word`'ün yerini aldı (kararlar, "Tamamlama kullanıcının sözcüğünü…"). Sayılmayanlar: ek değişimi, yazım düzeltmesi, çeviri, dolgu, zamir, nezaket, niyet fiili, soru sözcüğü. Günlükteki 20 tamamlamanın 6'sında davranış değişiyor: 2615 ve 2623 hedef; 2609, 2610 ve 2622'de sonuç aynı; 2628'de tamamlamanın yaptığı yazım düzeltmesi kaybolur. Sınır: sözcüğü yeni bir sözcükle değiştiren tamamlama yakalanmaz.
- **D:** ardından rakam gelen "on" Türkçe "on" sayılmaz.
- **A:** kullanıcının bir sözcükle söylediği sayı ("Level 4"), cümlede ve alıntılanan parçanın **bölüm yolunda** aynı sözcükle geçiyorsa cümlede alıntısız geçebilir. Parça metni kanıt sayılmaz. İlk sürüm parça metnini de sayıyordu; incelemede aynı parçadaki başka satırın değeri kullanıcının önerdiği yanlış değeri doğruladı ("Hat A: hız 120. Hat B: hız 90" parçası, "Hat B hız 120 mi?" sorusu; kural 1). 4. sorunun parçası (s.28) "Level 4"ü yalnız metninde taşıdığı için bugünkü veriyle 4. soru gizli kalır (kayıtlı ham çıktıyla yerelde doğrulandı). Başlık bağı düzeltmesinden (aşağıda) sonra bölüm yolu "Level 4: Trusted Factory · Key expectations:" olunca açılması beklenir.
- Uygulamada yeni sohbette (2629–2631): 9. soru "12" (s.10, kısmen doğrulandı); 12. soru yalnız OCR "3" ile gizli; 5. soru yine seviye soruyor (bölüm yolu, Mac turu).

#### Sıradaki Mac turu (dallar `okuma-tablo-20261203` (#193, #194), `kesir-baslik-20261203` (#195) ve `baslik-isaret-kesir-20261203`; Windows'ta 2026-12-03 önbellekten ölçüldü)

Kod dalda hazır; Mac'te yalnız birleştirme, tek yeniden işleme, B2 ölçümü ve canlı arayüz soruları kalır. Kural sürümü PDF ve Office 32, görsel 23, SQL 5. Okuyucu ve bulut cevapları önbellekten gelir; kesirde üçüncü okumanın 40 Gemma cevabı Windows'ta alındı ve Mac önbelleğine taşınmalı (aşağıda 2. adım); taşındıysa yeni bulut çağrısı beklenmez (sayılır: 4. adım). Taşındıktan sonra üçüncü okumayla açılan bütün hücreler sayfa görüntüsüyle tek tek denetlenir (7. adım).

**Windows ölçümü (önbellekteki Mac okumalarıyla, yeniden işleme yok).** Betik repo dışında (`~/b2-olcum/olc.py`): okumaları anahtarla önbellekten alıp uygulamanın okuma sonrası akışından geçirir, parçaları `evals/b2_puan.py --db` ile puanlar. Taban betik, uygulamanın bugünkü parçalarıyla 62 sayfanın 60'ında birebir aynı (fark: Bold s.25 okuması önbellekte yok, ölçüm dışı; 6026411 s.13'te önceki sayfalardan gelen bir başlık işareti, betik yalnız o sayfayı okuduğu için); B2 puanı aynı.

| Adım (commit sırası, birikimli) | Hedef doğru / bulunamadı / gizli | Ayırt edilemez doğru | Gerileme grubu doğru / gizli | Gösterilen yanlış | Koruma | Gerileme |
|---|---|---|---|---|---|---|
| Taban (`main`) | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + tekrar eden alt başlık | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + LaTeX işaretleri | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + okuma karşılaştırması | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + hücre düzeyinde işaret (ilk hâli) | 37 / 65 / 6 | 19 | 18 / 0 | 2 | 0 | 1 (F13448-23) |
| + tablo ızgarası (ilk hâli) | 43 / 59 / 6 | 20 | 18 / 0 | 3 (+RL77-01) | 0 | 0 |
| + ölçüm düzeltmeleri | 43 / 59 / 6 | 22 | 18 / 0 | 1 | 0 | 0 |
| + başlık katları sütun hizasıyla (`kesir-baslik`) | 53 / 49 / 6 | 24 | 18 / 0 | 1 | 0 | 0 |
| + başlıkta işaret çelişkisi (`baslik-isaret-kesir`) | 53 / 49 / 6 | 24 | 18 / 0 | 1 | 0 | 0 |
| + kesirde üçüncü okuma (son) | **53 / 49 / 6** | **25** | **18 / 0** | **1** | **0** | **0** |

- Gösterilen 1 yanlış tabandaki madde (B2-F13448-24, SL095 ve "↳ Tall"; "Tablolar"daki bilinen sınır); yeni yanlış yok.
- İlk hâlleri ölçütü bozdu, düzeltildi: yan yana iki tablo (RL s.77 Luxury ve IQC) tek tablo okunmuştu, bir satır iki ayrı lot aralığının değerlerini taşıyordu → ilk sütunun başlık adı başka sütunda da geçiyorsa satır bölünür. Etiketi tekrar eden satırlar (s.11 iki SL095) blok sayımını bugünkü gibi alır.
- İnceleme (code-reviewer) üç kural 1 açığı buldu, düzeltildi ve yeniden ölçüldü (sonuç aynı): hücre işareti noktalamalı hücrede ("Acc: 8", '30"') indekslemede düşüyordu; işaret artık uyuşmayan parçalardır, yalnız uyuşan başka hücrede de geçen parça için bitişik değer yazımı ("13 3/4"). Izgara birleşik hücresiz tabloda metinli satırları başlığa yutuyordu; artık üst katta birleşik hücre ve yapıdan başlık kanıtı şart. Harf büyüklüğü eşitlemesi "10MA" / "10mA" farkını siliyordu; yalnız ayraçlı kodda ("KNT-226131/LIVe") eşitlenir. Sınır (düzeltilmedi): ikinci okumada aynı etiket iki kez geçerse satır ilk adaya bağlanır ve blok sayımı yedek olmaz; yan yana tablo yalnız en alt başlık adı birebir tekrar ederse bölünür.
- 313 değerin sayfalarında (betikle, değer metinde ve işaretsiz): yeni gösterilen 2, ikisi de doğru cevap (QM-15-3 ">>4.0%", B2-4-1 "Apr 9th, 2025"); gizlenen 0, kaybolan 0. Elle puanlama yapılmadı.
- **Ölçülemeyen ve açılmayan:** eksik okunan tablonun yapısını Qwen'den almak (RL s.25) yapılmadı: o tablonun Gemma okuması önbellekte yok (buluta gidilmedi) ve Qwen tabloyu sekmeyle, seviye adlarını ayrı satırlarda yazıyor; yapı alınsa da sütun başlıkları kurulmuyor. **Sayım (2026-12-03, önbellek, buluta istek yok):** 499 okuyucu tablosunun 474'ü Qwen okumasıyla eşlendi (değer simgesi örtüşmesi ≥ 0,5); sistematik sütun eksiği (en az 3 eşleşen satırın %80'inde Qwen'in hücresi daha çok) yalnız RL s.25'te (3 sütun, 11 satır). Gevşek ölçütte (2 satır, %50) iki föy tablosu daha çıkıyor, eksik ortancası 0 (gürültü). Tek örnek; ayrı tasarım şimdilik gerekmiyor. **RL s.76 (6. soru), çözüldü (`kesir-baslik-20261203`):** ızgara (d) onayında kalıyordu. İlk tahmin ("AQL1.0" / "AQL 1.0" boşluk farkı) yanlış çıktı: Qwen "Lot Size" etiketini bir alt satıra ("Lot Size | Sample Pull | Acc | Rej") yazıyor, Paddle bir üst satıra; başlık satırları etiketle eşlenemediği için bütün sözcükleri işaretli. Yalnız boşluk farkını onaylayan kural denendi, ölçülen veride hiç devreye girmedi (B2, koruma, gerileme, 313 değer aynı); kod eklenmedi. Başlık katlarını ikinci okumayla sütun hizasından eşleyen kural (satır sırası önemsiz; yalnız harf büyüklüğü, boşluk ve sondaki ":" yok sayılır, "Tol (+)" ile "Tol (-)" ayrı (inceleme); kesin değilse başlıksız) s.76'nın 12 maddesini açtı; yanlış, koruma, gerileme ve 313 değer değişmedi.
- **Başlıkta işaret çelişkisi, kapandı (`baslik-isaret-kesir-20261203`):** eski (d) yolunda iki okuma "Tol (+)" ile "Tol (-)" sütunlarını ters yazarsa başlık onaylanıyordu (rakamsız hücre karşılaştırılmıyor, işaret siliniyordu). Artık hizalı satırın rakamsız hücresinde `+ - ± < > ≤ ≥` kümesi iki okumada farklıysa o satır başlık olarak onaylanmaz (ızgara başlığı da); tablo başlıksız kalır. Ret testleri düzeltmesiz kırılıyor. Ölçülen 61 sayfa birebir aynı; önbellekteki 474 eşlenmiş tabloda işaret çelişkisi 0 (önleyici). **Başlık adlarını Qwen'den almak (plan, kod yok):** işareti çelişen başlıkta Gemma üçüncü kez okur, adlar 2/3 çoğunlukla seçilir: Qwen ve Gemma aynıysa başlık hücreleri Qwen'in adlarıyla değişir, Paddle ve Gemma aynıysa Paddle kalır, üçü farklıysa başlıksız. Maliyet tablo başına bir Gemma çağrısı; bugün önbellekte bu durumda tablo yok, ölçülecek örnek olmadığı için yazılmadı.
- **Kesir uyuşmazlıkları (teşhis, kod yok):** önbellekteki föy tablolarında Paddle ile Qwen'in uyuşmadığı 1.050 kesirli hücre: Paddle tek parça kesri bölmüş ("-⅜" → "-3 1/8", Qwen "-3/8") 763; başka değer 243 (çoğu aynı örüntünün ¾ hâli: "3 3/4" / "3/4"); yalnız eksi işareti 44 ("1/8" / "-1/8"); yalnız yazım biçimi 0. Normalleştirme yazılmadı: eşleştirmek değeri değiştirir ("-3 1/8" → "-3/8"; kural 1). **Kesirde üçüncü okuma (ürün sahibi kararı 2026-12-03, `baslik-isaret-kesir-20261203`):** hizalı satırın kesirli hücresinde Paddle ile Qwen uyuşmazsa tablo bir kez Gemma'ya gider; Gemma'nın hücresi Qwen'inkiyle yazım biçimi (üst/alt simge, kesir çizgisi türü; boşluk tekleşir, silinmez: "1 1/2" ≠ "11/2") dışında birebir aynıysa (rakamlar ve eksi dahil) değer Qwen'in yazımıyla gösterilir, değilse gizli kalır. Gemma çağrısı: ölçülen sayfalarda 6, bütün föylerde 34 (toplam 40, ≈0,01–0,04 $). Ölçülen sayfalarda 104 hücre açıldı, hepsi 4× kırpıntıyla görüntüden denetlendi, hepsi doğru (B2-GER-20 gizli→doğru). Bütün föylerde 726 hücre değişiyor (31 sayfa); 104'ü dışındaki 622 hücre yalnız örneklemle denetlendi (sayfa başına rastgele bir satır, 28 satır / 85 hücre + 3. arayüz sorusunun AB satırları, hepsi doğru). Qwen ve Gemma'nın birlikte yanlış okuduğu değer görülmedi. İnceleme (code-reviewer) iki kural 1 açığı buldu, düzeltildi ve yeniden ölçüldü (B2, 313 değer aynı; föylerde 2 hücre artık gizli kalıyor, 728 → 726): boşluğun silinmesi karışık sayıyı birleştiriyordu ("11/2" = "1 1/2"); etiketi tabloda birden çok geçen satır yanlış eşe bağlanabildiği için üçüncü okumaya girmez. Kesir yalnız tek başına "a/b" (tarih ve "M8/10" gibi kodlar değil). **Sınırlar (düzeltilmedi, ölçülecek örnek yok):** Qwen ile Gemma aynı hücreyi düşürüp satırı aynı biçimde kaydırırsa değer komşu sütundan alınabilir; `_replace_cell` bozuk HTML'de (eksik `</td>`) başka hücreye yazabilir (yeniden sayılan işaretler büyük olasılıkla gizler); başlıkta işaret denetimi yalnız hizalı satırlarda ve tireli sözcükte de tetiklenir ("Pre-wash" / "Prewash": başlık reddedilir, güvenli taraf).

**Mac adımları** (sırayla; her adımın çıktısı denetlenir, beklenenden farklıysa durulur):

1. `git fetch && git switch main && git pull`; PR birleştirilmiş olmalı. `uv sync --frozen --extra retrieval --extra ingest`. Kural sürümleri `uv run --no-sync python -c "from visual_agent.ingest.formats import RULES_VERSIONS as r; print(r)"`: PDF 32, Office 32, görsel 23, SQL 5.
2. Uygulama kapalıyken yedek: `cp -R data data-yedek-20261204`. Sonra Windows'tan gelen 40 Gemma önbellek dosyası (`data/okuma-onbellegi/*.json`; liste Windows'ta `~/b2-olcum/gemma-40.txt`) `data/okuma-onbellegi/`'ne açılır. Zip: `va-gemma-onbellek-20261203.zip` (35.844 bayt, 40 dosya, içinde `data/okuma-onbellegi/<anahtar>.json`), sha256 `5DA1FE70E12B2BF7938CDC4ED12167863A374E58C6A1222BEF28C25B6A9BCB1C`. Denetim ve açma, repo kökünde (`-n`: var olanın üstüne yazılmaz): `shasum -a 256 ~/Downloads/va-gemma-onbellek-20261203.zip` (yukarıdakiyle aynı olmalı), `unzip -l ~/Downloads/va-gemma-onbellek-20261203.zip | tail -1` (40 dosya), `unzip -n ~/Downloads/va-gemma-onbellek-20261203.zip -d .`. Gerçek belge içeriğidir: repo dışında, şirket onaylı yolla taşınır, GitHub'a konmaz. **Anahtar Mac'te tutar (2026-12-03'te Windows'ta ölçüldü):** anahtar sha256(model, istem, kırpıntı PNG). Föy sayfa görüntüleri eskiden Mac ile Windows'ta bayt düzeyinde farklıydı, ölçüm betiğinde bunun için içerikle eşleyen yedek yol vardı. Bu dalın bütün föy ölçümünde o yola hiç gerek kalmadı: 248 okuyucu cevabının ve 1.318 Qwen cevabının hepsi Mac'ten gelen önbellekte anahtarıyla bulundu (yedek eşleşme 0). Gemma da aynı kırpıntıyı aynı kodla PNG'ye çevirip anahtarlıyor, yani 40 Gemma anahtarı da Mac'te tutar. Taşıma yine de isteğe bağlı: taşınmazsa yeniden işlemede bu 40 çağrı Mac'ten buluta gider (izinli, birkaç sent; sayısı günlükte görülür). Taşındığı hâlde günlükte Gemma çağrısı görülürse anahtar tutmamıştır; sayısı yazılır, iş durmaz.
3. Okuyucu sunucusu ayrı pencerede; uygulama günlükle: `uv run --no-sync python -m apps.local --no-browser 2>&1 | tee ~/va-isleme-20261204.log`.
4. "Eski kural" 34 belge olmalı: 17 föy, Apparel QM, Bold, Lacoste, QM v8.3, RL, dikim-foto, dikim-pdf, dikim-rev-a, dikim-rev-b, dikim-tarama, dikim-word, ik-ihbar, ik-izin, sql-ekran, sql-kilavuz, sql-notlar, sql-rapor. Yeniden işleme (başka pencerede):
   `curl -s http://127.0.0.1:8080/api/documents | uv run --no-sync python -c "import json,sys; [print(d['doc_id']) for d in json.load(sys.stdin) if d['outdated']]" | while read id; do curl -s -X POST http://127.0.0.1:8080/api/documents/$id/reprocess > /dev/null; done`
   İzlerken: `grep -E "WARNING|ERROR|429" ~/va-isleme-20261204.log | tail`. Yeni bulut çağrısı beklenmez; günlükte bulut isteği görülürse sayısı yazılır.
5. Bitince: "Eski kural" 0, `failed`/`waiting_reader` 0 (öncekiyle aynı komut); parça sayısı `sqlite3 data/visual_agent.db 'select count(*) from chunks'`; devresi açılan belge 0.
6. B2: `uv run --no-sync python -m evals.b2_puan --cikti b2-20261204.json`. Beklenen (Windows ölçümü): hedef doğru 53, ayırt edilemez doğru 25, gösterilen yanlış 1 (F13448-24), koruma 0; tabanla gerileme yok (taban: `b2-20261202` sonucu ya da yedekteki veritabanıyla `--db data-yedek-20261204/visual_agent.db`).
7. **Üçüncü okumayla açılan bütün hücrelerin denetimi** (örneklem değil, hepsi; 2026-12-03 ürün sahibi):
   - Liste: föy tablo satırlarında gösterilen (parçanın belirsiz listesinde olmayan) hücre değeri, okuyucunun önbellekteki ham hücresinden (`canonical` sonrası) farklıysa o hücre üçüncü okumayla gelmiştir. Betik tek seferliktir, repo dışında kalır. Beklenen sayı: yaklaşık 726 hücre, 31 sayfa. Windows listesi `~/b2-olcum/degisen-foyler.json` karşılaştırma içindir; önce/sonra farkının 728'i, bu listede iki WC000 hücresi artık gizli.
   - Her hücre sayfa görüntüsünden kırpılır, 4× büyütülür; sayfadaki değer okunup gösterilen değerle karşılaştırılır. Sütun başlığı kırpıntıda görünmüyorsa başlık bandıyla birlikte kırpılır.
   - Tablo (repo dışında, gerçek belge içeriği): belge, sayfa, satır, sütun, gösterilen, sayfadaki, doğru/yanlış.
   - **Tek bir yanlış bulunursa:** dur. Üçüncü okuma kuralı geri alınır: `_third_reading` ve `CloudReaders.third` kaldırılır, kural sürümü PDF/Office 33, görsel 24 olur. Föy belgeleri yeniden işlenir; Paddle ve Qwen cevapları önbellekten gelir, Gemma çağrılmaz, buluta istek gitmez. Sonuç ürün sahibine gösterilir: yanlış hücre(ler)in kırpıntısı, tablo, geri alma sonrası B2.
8. Arayüz testinin 13 sorusu, **her biri yeni sohbette**, bir kez (sorular üstteki tabloda). Beklenen:
   - Açılması beklenenler: 4 (≥97%, s.28; bölüm yolu "Level 4: Trusted Factory · Key expectations:", kural A), 5 (85%-90%, s.27; seviye sorulmamalı), 6 (8, s.76; RL'de All Brands Except Luxury, 3,201-10,000, Workmanship/Visual Acc), 7 (315, s.77), 8 ("10mm → 11mm", LaTeX yok), 9 (12, s.10), 11 (Apr 9th, 2025, s.4), 12 (color migration, s.21), 13 (s.22).
   - Açılabilir: 3 (14 3/4, s.11; Tol (-) artık "-3/8", görüntüyle doğru; satırın öbür kesirli hücreleri hâlâ gizliyse cümle gizli kalabilir), 1 (OCR "LIVe/LIVE" farkı kalktı; Kural D varyant hücresi alıntıda değilse yine gizli).
   - Açılması beklenmeyenler: 2 (şablon satırı, 0032), 10 ("kaç cm"; kaynak mm, model bulunamadı der).
   - Herhangi bir soruda doğrulanmış yanlış değer görülürse dur, birleştirilmiş dal geri alınır.

<a id="karar-0039"></a>

### 0039: Çalışma kuralları ve üç ölçüm seti (ürün sahibi, 2026-12-04)
- **Doğrulama kuralı ekleme:** yeni doğrulama kuralı ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (bir giren bir çıkar; CLAUDE.md, "Kod hijyeni").
- **Yeniden işleme:** oturum başına en çok bir; kural değişiklikleri önce önbellekten ölçülür (CLAUDE.md, "Harcama ve indeksleme").
- **Üç set (CLAUDE.md, "Ölçüm"):** okuma = B2 + 313 değer (her kural değişikliğinde, önbellekten, ücretsiz); cevap = taban 7 ve 11 + 13 arayüz sorusu (oturum başına bir kez, yeniden işlemeden sonra); kapanış = elle 11 soru (sürüm sonunda).
- **Arşivlenen setler** (2026-12-04'te [0043](#karar-0043) ile değişti: koşulmayan setlerin dosyaları ve dondurma testleri silindi; aşağıdaki cümle o günkü durumdur) (dosyaları ve dondurulmuş testleri kalır, koşulmaz): sınır seti (`evals/sinir_yuklu_belgeler.json`; betiği `evals/sinir_seti.py` cevap setini koşmak için kalır), belge düğmesi seti, hakem seti, okuma seti A/B (`evals/ocr_score.py`, `evals/ocr_truth.py`), FastReact soruları.
- **313 değer puanlayıcısı, R2 değişti:** `evals/okuma_puan.py` iki veri durumunu karşılaştırma aracıdır (`--taban` ile madde madde açılan ve gizlenen); 29 Kasım elle puanlamasının toplamlarını vermesi aranmaz (karşılaştırma tutmadı: [okuma-planlari.md](okuma-planlari.md), "Puanlayıcı"). Sınır: etiket bağını ölçmez (o B2'de); bir değer sayfada başka satırda işaretsiz geçiyorsa "gösterilen" sayılır. Doğrulaması tutarlılık: aynı veriyle iki koşunun farkı 0 madde.
- **Depo herkese açık kalır** (ürün sahibi kararı, 2026-12-04): gerçek belgeler, okuma önbelleği, gizli ölçüm setleri ve veri paketleri repoya girmez; notlar ve kararlar ölçüm için gereken değerleri içerebilir.
- **Şimdi değil:** K2 (bağ denetimlerinin birleşmesi), K3 (belirsiz işaretin hücre düzeyine inmesi), K4 (başlık yollarının ızgarada toplanması). K3 ve K4 aynı gece ürün sahibi kararıyla açıldı ([0040](#karar-0040)); K2 2026-12-04'te Windows'ta kapandı ([0041](#karar-0041)).

<a id="karar-0040"></a>

### 0040: K3 ve K4 turu (ürün sahibi kararı, 2026-12-04 gecesi, Mac)
- **Kapsam:** K3 (belirsiz işaret tabloda hücre düzeyinde; sütun hizasıyla onaylı başlık satırının işareti veri hücrelerine geçmez) ve K4 (tablo başlığı tek yol: ızgara + sütun hizası). K2, K3 ve K4 adları 4 Aralık'ta oturumda tutulan kural envanterinin madde numaralarıdır; envanter repoya girmedi, tanımları yalnız buradadır ([0039](#karar-0039), "Şimdi değil"). Tur kural eklemez, eksiltir; yalnız okuma kodu (`page_reader.py` ve testi). Ara ölçümler `data/`'nın kopyasında, yalnız etkilenen 9 belge (RL, QM, Bold, 6 föy) önbellekten; ağ kapalı koruyucuyla bulut isteği 0. Adım başına en çok 3 deneme; kabul: B2 gösterilen yanlış tabandan artmaz, koruma ve gerileme 0, hedef doğru düşmez; 313 değerde "gösterilen"den düşen her madde açıklanır.
- **K4, kaldırılan:** önceki sayfada öğrenilen (tekrar eden) başlık ve ilk satırdaki sayı dizisi başlığı. Kural yolu 12 → 10, `page_reader.py` 1865 → 1829 satır.
- **K4, kalan iki yol ve nedeni:** yapısal ilk satır (kaldırılınca BOM tablolarının numaralı renk başlıkları ("100: White …") ikinci okumayla onaylanmadığı için 10 sayfada başlık kayboldu, 4 test kırıldı); sonraki satır ve bant başlığı (kaldırılınca ızgara iki katlı ve bant başlığını onaylayamadı, 6013448 s.10–12'nin başlığı kayboldu, B2'de QM15-12…20 geriledi). İkisi de geri alındı.
- **K4'ün bedeli:** dört BOM devam sayfası (6029322 s.9, 6029278 s.11, 6026412 s.12, 6026400 s.12) başlığı önceki sayfadan alamıyor, tablo başlıksız yazılıyor; değer yanlış sütun adı almaz ama renk sütununun adını da taşımaz (güvenli yön).
- **K3 üç denemede tutmadı, geri alındı.** Ölçümde RL s.76'nın 14 satırının belirsiz listesini boşaltmış, B2 gösterilen yanlışı 2 → 1'e indirmişti; ama inceleme her denemede ölçüm setinde görünmeyen yeni bir kural 1 açığı buldu (çalıştırılarak doğrulandı): (1) rakamsız başlığı `_confirmed` ikinci okumayla karşılaştırmadan onaylıyor, sonraki satır başlığı hizayla denetlenmiyor (iki okuma beden kodlarında anlaşmazken değer doğrulanmış gösterilirdi); (2) başlık adı karşılaştırması boşluğu yok sayıyordu, "1 1/2" = "11/2"; (3) harf büyüklüğü katlanıyordu, "10mA" = "10MA"; (4) rakama bitişik birim korunduktan sonra da "(MA)" = "(mA)" (mega / mili). Dört durum koruma testi olarak kaldı (`test_marks_of_a_header_not_aligned_with_the_second_reading_reach_the_rows`); bugünkü kodda dördünde de işaret satırlarda.
- **K3 kapandı, yapılmayacak (ürün sahibi, 2026-12-04, [0042](#karar-0042)).** Aşağıdaki öneri kayıt için durur; yeniden önermek yeni kanıt ister.
- **K3'ü yeniden denemek için öneri (denenmedi, dördüncü deneme olurdu):** yalnız sütun hizasıyla onaylı ızgara başlığına uygulamak ve başlık adı karşılaştırmasında (`_header_name`) harf katlamayı tümden kaldırmak; iki rakam arasındaki boşluk korunur. İnceleme bu biçimle bütün testlerin geçtiğini gördü; RL s.76'nın açılıp açılmadığı önbellekten ölçülmedi. Açılmazsa harf büyüklüğü farkını işaret silme gerekçesi saymak ürün kararıdır.
- **Sonuç (turun başındaki tabana göre, aynı kodla ölçüm kopyasında; gerçek veri):** kural sürümü PDF/Office 33, görsel 24. B2 aynı (hedef doğru 54, gösterilen yanlış 2: F13448-23/24, s.11'deki SL095 çifti; koruma 0, gerileme 0); 313 değer: değişen 0. `data/` bir kez yeniden işlendi (33 belge, ≈13 dk, bulut adresi erişilemez yapılarak; bulut isteği 0, "Eski kural" 0, failed 0); 8.251 → 8.261 parça. Bold'un önbelleğe yazılmayan şekil okuması yapılamadı, raporunda bir "bulut alınamadı" uyarısı var (parçalar aynı).
- **Cevap seti:** taban 7 40/40, taban 11 40/40 (önbellekten, 0 $); 13 arayüz sorusu sabahla aynı değerler (9 doğru gösterildi, 3 gizli, 1 bulunamadı), doğrulanmış yanlış 0, 0,004 $.
- **Paket** `va-veri-20261204b.zip` (sha256 `84d1fa99fba4b55e9b483d1c45142628f3a24082f31b63d7935968624183cb04`; açık notlar "Windows'ta").

<a id="karar-0041"></a>

### 0041: K2, bağ denetimleri tek "hücre bağı" denetimi (ürün sahibi kararı ve Windows turu, 2026-12-04)
- **Kapsam:** `qualifier.py`'deki Kural A (alıntısının kaynağında olmayan ad), B (varyantı yok), C (adı geçen hücrenin değeri değil), D (tek varyantlı satır), E (önekli etiket) ve `answer.py`'deki hücre başı ve hücre atlama denetimleri `cell_bond_problems`'te birleşti. Alıntı parçalarının çözümü (bütün, "…" parçaları, atlanan hücreler) `quoted_parts`'ta; birebir eşleşme denetimi ve hücre başı koşulu aynı parçaları kullanır; Kural B ve C modelin yazdığı parçaları ve atlanan hücrelerin tam metnini ayrıca görür (iki çözüm koşulu farklı; tek yola indirmek davranışı değiştirebilir). Kural eklenmedi, koşulların hiçbiri değişmedi.
- **Sorun kaydı:** tutmayan koşullar tek sorunda yazılır (`hücre bağı: <koşul>: <değerler>; …`). Soru günlüğünün `problems` sütununda tür artık "hücre bağı"; hangi koşulun tutmadığı `problem_details`'te. Bu tarihten önceki kayıtlarda türler ayrı.
- **Sayılar:** doğrulamadaki ayrı sorun türü 17 → 12 (bağ denetimleri 7 → 1); `qualifier.py` + `answer.py` 981 → 965 satır.
- **Davranış aynı (ölçüm):** soru günlüğündeki ham çıktılı bütün cevaplar (370 cevap, 415 cümle; `diagnosis.raw_output` ve kaynak parçaları, bugünkü parçalarla, Kural E için belgenin bütün tablo satırı etiketleri, önceki tur sözcükleri boş) `main` ve dal koduyla doğrulandı: gösterilen/gizlenen ve birim yerine gösterilen alıntı farkı 0. Eski kuralların testleri değişmeden geçiyor; iki test sorunun hücre bağından geldiğini de denetliyor. Bulut çağrısı ve yeniden işleme yok; betik repo dışında.
- **Kapanmayan:** 56mm "14 ve 7" riski (anlam hatası, bağ değil; açık notlar).

<a id="karar-0042"></a>

### 0042: 4 Aralık denetimi ve ürün sahibi kararları; kayıt ve temizlik (2026-12-04, Windows)
- **Dayanak:** bütün proje denetimi (yalnız okuma, altı alt ajan, bulut ve model çağrısı 0; rapor repo dışında, `~/va-denetim/rapor.md`). Sayılar bu makinedeki günlükten (Mac günlüğünün 4 Aralık paketi; 370 ham çıktılı cevap, 415 cümle) ve 8.261 parçadan.
- **Denetimin bulguları (kayıt):** (1) Doğrulama değerin kaynakta birebir yazdığını denetler, cümlenin anlamını denetlemez; iki açık bugünkü kodla çevrimdışı yeniden üretildi (RL s.18 alıntısıyla "Level 4'te VQA final muayenenin %100'ünü onaylar" doğrulanmış çıkıyor, doğrusu %95; 56mm sorusunun "14 ve 7" cümlesi parçanın belirsiz işareti olmasa doğrulanmış çıkardı). (2) Günlük tekrarında (parça kimliği kayması düzeltilerek) 367 cümle gösteriliyor, 48 gizleniyor; gizlenenlerin 35'i doğru, 13'ü yanlış cümle (elle sınıflama). Kural E 7 gizlemenin 7'sinde yanlışı tutuyor. (3) En büyük kayıp bağlamda: 4.061 tablo satırı parçasının 968'i (%23,8) sütun adı taşımıyor. (4) Ölçüm setleri kural 1 açıklarını görmüyor: #193–#207'de inceleme 13 açık buldu, ölçüm 2. (5) Açık notlardaki günlük 2284 (1 Aralık, Windows) bu paketteki günlükte yok; buradaki 2284 başka bir soru.
- **Kural 1'in yeni metni ve kural 8 (ürün sahibi):** CLAUDE.md. Güvence: gösterilen her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer; taramadan okunan değer iki okumada aynıdır. Güvence değil: cümlenin, sorunun kastettiği satırı ya da anlamı seçtiği. Rozet "değer kaynakta yazıyor" der, "cevap doğru" demez. Kural 8: bağlamı sistem getirir (modele giden parça satır adını, sütun adını, bölümünü ve belge ya da ürün adını taşır); bugün tutmuyor, açık iştir. Taranmış belgede ölçülen yanlış gösterim oranı ([0027](#karar-0027), %2,9) kayıtta durur: rozet o riski söyler.
- **OCR işaretinin kapsamı gevşetilmez** (0021 geçerli). Denetimin ölçümü (belirsiz sözcük yalnız cümlede aransa 7 doğru cümle açılır, yanlış 0) kayıt için; yapılmayacak.
- **Kural B ve başlık yoluna dokunulmaz** (katlı başlıkta parçalı ad, başlık yolundaki sayı). Yapılmayacak.
- **K3 kapandı: yapılmayacak** ([0040](#karar-0040)). Belirsiz işaretin başlıktan tabloya yayılması olduğu gibi kalır.
- **Marker elendi (doğruluk kaybı).** Ölçüm 2026-12-03, Windows (açık notlar, "Ekibe devredildi"): Datalab Marker 2.2.1 sayfa ortanca 1,3–1,9 sn (taban PaddleOCR-VL bu donanımda 2,5 dk ile 80+ dk), tablo bağında daha iyi; ama tek okumada "≥ 70%" → "2 70%", "≤ 84%" → "< 84%", "3/8" → "8", "Level 0" → "LEVEL O" yazıyor ve ağırlıklarının lisansı ciro eşiğine bağlı. PaddleOCR klasik hat (PP-StructureV3) da elendi: tabandan hızlı değil, kesirleri sayıya çeviriyor. Windows'ta okuma yolu değişmez ([0015](#karar-0015): Mac'te işle, veri taşı).
- **LLM hakem yok; V2 listesine** (özet). "Doğrulama yalnız kodla yapılır; LLM hakem yok" kararı geçerli; güçlü modelle hakem hiç ölçülmedi, ilk sürümde ölçülmeyecek.
- **Kapsam dışı sorulara özel yanıt yok** (günlük 2233–2236 türü). Ekibin işi.
- **`v1/` silindi:** eski pilotun kopyası, 572 izlenen dosya, 106 MB; hiçbir yerden içe aktarılmıyordu. Git geçmişinde durur. `pyproject.toml`'daki ruff dışlaması da kalktı.
- **Birleşmiş uzak dallar silindi:** `main`'e birleşmiş dallar `origin`'den silindi; `main` ve birleşmemiş 8 dal kaldı (açık notlar, "yalnız kayıt" listesi). Listede olmayan iki dal kayda geçti: `ocr-kelime-belirsizligi` (2026-11-27, tek commit: rakamsız belirsiz OCR sözcüğü cümleyi tek başına gizlemez; birleşmedi, gizlemeyi azaltır, bu kararın OCR maddesiyle kapalı) ve `gercek-belgeler-20261130` (yalnız belge; 0036 `main`'de, soru seti özeti açık notlara taşındı).
- **Kayıt düzeltmeleri:** 0012, 0013 ve 0025'e tersine döndükleri, 0019'a "yeni kural yok" kısmının 0039 ile kapandığı notu; bu dosyanın başlığı (0001–0043); repoda olmayan envanter dosyasına atıflar (0040, özet); README (ikinci okuma Qwen3-VL, Windows `local` kipi ölçümü, üç ölçüm seti ve iki puanlama komutu); açık notlarda eskimiş iki madde (ham okuyucu çıktısı, "dondurma süresince").
- **Kod davranışı değişmedi.** Yeniden işleme, yeniden okuma ve bulut çağrısı yok.

<a id="karar-0043"></a>

### 0043: Koşulmayan ölçüm setleri silindi (ürün sahibi kararı, 2026-12-04, Windows)

- **Karar:** [0039](#karar-0039)'un "arşivlenen setlerin dosyaları ve dondurulmuş testleri kalır" kısmı değişti: koşulmayan setler repodan silindi. Git geçmişinde dururlar (son hâlleri `main` `d2dd8cc`).
- **Silinenler:**
  - Hakem seti (`evals/hakem_seti.py`) ve belge düğmesi seti (`evals/belge_dugmesi_seti.json`): hiçbir yerden içe aktarılmıyor ya da okunmuyordu.
  - Sınır seti paketi: `evals/sinir_seti.py`, `evals/sinir_yuklu_belgeler.json`, `evals/baselines/`, `evals/scenarios/boundary.py`, üretecin `--kind sinir` türü (`evals.generate` artık yalnız ana seti üretir; `kind` parametresi kalktı), `tests/test_evals_sinir_seti.py` ve `test_evals_generation.py`'deki sınır testleri.
  - Set A üreticisi: `evals/scenarios/techpack.py`, `evals/render/techpack_pdf.py`, `evals/assets/techpack_set_a/` (5 PDF, 5 doğru cevap), PT Sans ve PT Serif fontları ve lisansı, `evals/render/imaging.py`'deki set A benzetimi (`degrade_set` ve yardımcıları), `evals/ocr_truth.py`'de yalnız üreticinin çağırdığı `write_truth`, ilgili testler (üretecin yeniden üretim testi, set A'nın metin katmanı testi).
  - sha256 dondurma testleri (`test_scoring_is_frozen`, `test_measurement_scripts_are_frozen`, `test_frozen_files_keep_lf_on_every_checkout`, set A dosyaları ve benzetimi) ve `evals/results/2026-11-16-set-a-benzetim/` altındaki dört ölçüm betiği (`hat.py`, `paddle_calistir.py`, `tesseract.py`, `puanla.py`); `.gitattributes`'in yalnız bunlara hizmet eden satırları.
- **Kalanlar (okuma kuralının bekçisi):** `evals/ocr_score.py`, `evals/ocr_truth.py` ve testleri; `tests/test_page_reader.py`'nin kayıtlı okuma durumları ve okuduğu `evals/results/2026-11-16-set-a-benzetim/paddle/` kayıtları (aynı klasördeki `rapor.json`, `hat_cikti.json` ve `OKU.md` ölçüm kaydı olarak durur). `b2_puan`, `okuma_puan`, `run_questions`, `run_documents` ve taban 7 / 11 üretimi (`evals.generate`, dikim, SQL, İK senaryoları).
- **Silmeden önce bakıldı:** her öğenin içe aktaranı ve okuyanı arandı. Canlı tek bağ: `tests/test_ocr_score.py::test_digital_text_layer_of_set_a_scores_perfectly` set A dosyalarını okuyordu; set A ile birlikte silindi (set A'nın kendi testi). `test_group_header_spans_every_size_column` sınır setine de bakıyordu; ana setin yarısı (`dikim` Excel'i) yeni adla kaldı. Sonuç: `ocr_score.py`'de `score_document` ve `text_layer_pages` artık testsiz (dosya okuma kuralının bekçisi diye kaldı, dokunulmadı).
- **Sonuç:** 29 dosya silindi; evals 5.626 → 3.685 Python satırı, tests 18.296 → 17.966. 1.949 test geçiyor, kapsam %93,5 (eşik %80). Windows'ta üç dondurulmuş özet testinin yerel kırılması (CRLF) da bununla bitti. Kod davranışı (`src/`, `apps/`) değişmedi.
- **Yan etki:** `numpy` artık `evals/`'da doğrudan kullanılmıyor (bağımlılık listesine dokunulmadı; ekip kararı).

<a id="karar-0044"></a>

### 0044: Tur 3 kapanışı: kopya mantık PR'ı birleştirilmedi, iki bilinen açık (ürün sahibi kararı, 2026-12-04, Windows)

- **Birleşenler:** #213 koşulmayan ölçüm setleri ([0043](#karar-0043)), #214 küçük işler (kod bölme düzeltmesi, ret kayıtları), #215 yorum kısaltma, #216 çeviri yarışı ("BM25 sorgusu belge diline çevrilir").
- **Kopya mantık PR'ı (`kopya-mantik-20261204`) birleştirilmedi, kapandı; dal silindi.**
  - İçeriği: JSON nesnesi ayıklamanın tek yardımcıya inmesi, kaynak numarası toplamanın tek yardımcıya inmesi, günlükteki kaynak numarası deseninin ortak desene bağlanması, `identifiers._words`'ün `turkish_lower`'a bağlanması.
  - **Neden:** (a) Rapor, `_words` değişikliğinin incelemede geri alındığını söyledi, ama düzeltme commit'i gönderilmemişti: dalda upstream tanımlı değildi, `git push` başarısız oldu, çıktısı denetlenmedi; `origin`'deki dalda tek commit (`c58d3aa`) vardı ve değişiklik içindeydi. Rapor ile dal birbirini tutmadı. (b) `_words` değişikliği davranışı koruyor değil: `casefold`, ß ve bağ harflerinde (ﬁ, ﬂ) `lower`'dan farklı sonuç verir ve belge düğmesindeki öbek çıkarmayı iki yönde değiştirir (inceleme; gerçek 11.428 metinde fark görülmedi). (c) PR satır azaltmıyor (+35 / −26).
  - **Kalan iki iş yapılmayacak:** `_words` → `turkish_lower` ve `<br>` deseninin iki tanımının birleştirilmesi (öbür kopya `ingest/` altında). Yeniden önermek için yeni kanıt gerekir.
  - **Ders:** dal gönderildikten sonra yerel ve uzak uç karşılaştırılır (`git rev-list --count origin/<dal>..<dal>` 0 olmalı); rapor bundan sonra yazılır.
- **Karma kesir sayımı (kod yok): sıkılaştırma yok, bilinen açık.** Soru günlüğünün tekrarında (489 cevap, 551 cümle; 456 gösterilen, 95 gizlenen) kaynağı boşlukla yazılmış karma kesirken ("14 3/4") yalnız tam kısmı söyleyen gösterilmiş cümle **0**. Alıntısında karma kesir olan 2 gösterilen cümle (günlük 2252, 2611) kesri tam söylüyor; gizlenen 9 cümlenin alıntısında da var. Açık kurguda duruyor ("14" tek başına doğrulanır; "Doğrulama", kalan sınırlar (a)); canlıda ya da ölçümde gösterilmiş yanlış değer olmadığı için sıkılaştırma girmedi. Gösterilmiş bir vaka görülürse kural 1 önceliğiyle yeniden açılır.
- **Çeviri yarışında bilinen sınır:** yarışı ilk dolu cevap kazanır (`generation/helpers.py`, `_first_answer`); cevabın hedef dil anahtarını taşıyıp taşımadığına bakılmaz. Hedef dil anahtarı taşımayan dolu bir cevap (ör. `{"translation": "…"}`) yarışı kazanırsa öbür çağrı iptal edilir, soru çevrilmeden aranır ve çeviri düşmesi kaydı yazılmaz. İncelemede okuyarak bulundu; günlükte görülmedi, ölçülmedi. Etkisi arama kalitesiyle sınırlı (doğrulamaya dokunmaz). **Kapandı (2026-12-04, tur 4, `ceviri-yaris-anahtar`):** yarışı yalnız hedef dillerden en az birinin anahtarını dolu metinle taşıyan cevap kazanır; taşımayan cevap (başka anahtar, boş ya da boşluk değer, yalnız soru dilinin anahtarı) boş sayılır ve yarış sürer. Hiçbiri taşımıyorsa: hata varsa hata (çeviri düşmesi yazılır), yoksa boş (özgün soruyla aranır, düşme yazılmaz; bu kısım değişmedi). Mutasyon testi (cosmic-ray, çeviri kodu): 26 mutantın 24'ü öldü; yaşayan 2'si `_TRANSLATE_MAX_TOKENS` sabiti (300 → 299 / 301). Canlı ölçüm yapılmadı (tur 4 sınırı: uygulama açılmaz).
- **CLAUDE.md:** "Ölçüm" bölümündeki "öbür setler arşivdedir…" cümlesi [0043](#karar-0043)'e göre değişti: koşulmayan setler silindi; `evals/ocr_score.py`, `ocr_truth.py` ve `test_page_reader` kayıtları kalır.
- **Kod değişmedi.** Yeniden işleme, yeniden okuma ve bulut çağrısı yok.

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
- **Kök neden ve yeniden denemek için:** asıl açık doğrulayıcıda: `_row_measures` satırın ilk hücresinin birimini bütün etiketli hücrelere sayıyor (devrik tablo için). Okumada çift kurmak bunu her form satırına yayar. Yeniden deneme önce bu davranışı daraltmalı (devrik tabloyu ayırt etmek; doğrulama değişikliği, kural 1, ekip onayı), sonra form eşlemesi; çift kanıtı düzeltme turundaki gibi dar kalmalı. "Bir giren bir çıkar": çift kurmak yeni bir okuma yolu, gösterilmiş bir yanlışı kapatmıyor; yeniden denemede çıkarılacak kural ya da istisna kararı da ekipte. **Not (2026-12-05):** doğrulayıcı tarafı [0052](#karar-0052) ile daraltıldı.
- Yeniden işleme (gerçek veride), yeniden okuma, bulut çağrısı yok.
- **Karar (sürüm kapsamı; ürün sahibi, 2026-12-05, oturum 3 talimatı):** form satırları bu sürümde yeniden denenmez (V2). Kural 8'in form satırı bölümü açık iş olarak kalır.

<a id="karar-0051"></a>

### 0051: Okuma setinin 13 yazım farkı: 11'i anahtarda, 2'si puanlayıcıda (2026-12-05, Mac, `anahtar-yazim`; ürün sahibi kararı)

- **Sorun:** `evals/okuma_puan.py`'nin "okunamayan" saydığı 49 değerin B grubu (görselli sayfa dökümü; `~/va-denetim/mac2/anahtar-13.md`): 13 maddede okunan değer kaynakla aynı, anahtar başka yazmış. Değer farkı 0 (sayfa görüntüsüyle ve QM'de metin katmanıyla denetlendi).
- **Anahtarda (11 madde; değer aynı, yazım kaynaktaki gibi):**

  | Kimlik | S. | Eski | Yeni | Gerekçe |
  |---|---|---|---|---|
  | B-13-6 | Bold 13 | `measurement unit … is "mm"` | `The measurement unit for 3S width, space, and distance from stripe edge to panel seam is "mm"` | "…" 13 sözcüğü atlıyordu |
  | B-15-4 | Bold 15 | `72 mm or 64mm width small size risk` | `may not be suitable for small size garment if bold 3S width is 72 mm or 64mm` | özet, sözcük sırası kaynakta yok; "risk" kaynağın sözüyle |
  | B-21-1 | Bold 21 | `18 mm/16 mm single stripe width bubbling/puckering` | `… single stripe width with bubbling/puckering` | "with" eksikti |
  | B-21-2 | Bold 21 | `tapes or elastics → upfront alignment with CCDA` | `tapes or elastics; Tier 1 should have upfront alignment with CCDA` | "→" araya giren 9 sözcüğü atlıyordu; iki parça (kaynağın " ,Tier" yazımı okumada ", Tier") |
  | QM2-27-4 | QM 27 | `1" round label or 1"x2" rectangular sticker` | `1" round label or 1"x 2" rectangular sticker` | kaynakta "x" ile "2" arasında boşluk |
  | QM2-27-5 | QM 27 | `1/2" x 3/4"` | `½" x ¾"` | kaynak kesir glifi (NFKC "1⁄2", "/" değil) |
  | QM2-39-6 | QM 39 | `moved: UA Materials Manual 19.4 and Appendix D` | `moved: Refer to UA Materials Manual 19.4 and Appendix D` | "Refer to" eksikti |
  | QM2-39-7 | QM 39 | `moved: UA Materials Manual Section 19.5 and Appendix E` | `moved: Refer to UA Materials Manual Section 19.5 and Appendix E` | "Refer to" eksikti |
  | B2-9-6 | Bold 9 | `Any visual aspect outside of these guidelines should be discussed and agreed between Tier 1 and BU` | `Any visual aspect outside of these guidelines, should be discussed and agreed between Tier 1 and BU` | virgül eksikti (kaynak " ,should", okuma ", should"); bulunamazsa iki parça |
  | B2-11-2 | Bold 11 | `Light-color stripes applied on top of dark color material → risk of see-through effect` | `Light-color stripes applied on top of dark color material, there's a risk of see-through effect` | "→" ", there's a" yerine |
  | B2-23-4 | Bold 23 | `roller and puller wide enough to cover all three stripes` | `roller and puller should be wide enough to cover all three stripes` | "should be" eksikti |

- **Puanlayıcıda (2 madde: B2-22-2 Bold s.22 `Grain, Bias, Straight, Selvage (iki kenarda)`, F2-7-6 Föy 6026412 s.7 `1/4" 2N 401 (üst ve alt), …`):** anahtarın Türkçe notu bir parçanın sonunda kalıyordu; `_readings` notu yalnız bütün değerden düşürüyordu. Artık son okuma olarak parçaların sonundaki **rakamsız** not da düşer; rakamlı not değerin kendisidir, düşmez ("YOUTH (56mm)", "XS-XXL(4)", "KNIT 1 (K1)"; incelemede bulundu). Not düşünce yalnız sayı kalan parça varsa bu okuma denenmez: ilk denemede QM2-22-3 (`401 (On-Field), 201 (IOF)`) çıplak "401" ve "201" ile bulunuyordu; not sayının ne olduğunu söylüyor (bu madde değişmedi). Birim testi: `test_note_parts_and_marks` (4 yeni vaka).
- **Ölçüm (paket 20261204b verisi, ölçüm kopyası; yeniden işleme yok):** 313 değerde değişen tam bu 13 madde, hepsi okunamayan → gösterilen. Set 1: gösterilen 124 → 128, okunamayan 16 → 12. Set 2: gösterilen 125 → 134, okunamayan 33 → 24. Gizli aynı (10 ve 5). B2 aynı (hedef doğru 54, gösterilen yanlış 2, koruma 0, gerileme 0).
- **Yeni taban:** `~/va-olcum/okuma-taban-20261205.json` (313 değer) ve `~/va-olcum/b2-taban-20261205.json` (B2); repo dışında. Anahtarın sha256'sı açık notlarda.
- Yeniden işleme, yeniden okuma, bulut çağrısı yok.
- **Ek (oturum 4, 2026-12-06, ürün sahibi talimatı): B2-14-7 (Bold s.14, şema etiketleri).**

  | Kimlik | S. | Eski | Yeni | Gerekçe |
  |---|---|---|---|---|
  | B2-14-7 | Bold 14 | `… HPS (kesikli çizgi, ilk şeridin alt kenarında); …` | `… HPS (ilk şeridin alt kenarındaki kesikli çizgi); …` | puanlayıcı değeri ", " yerlerinden de parçalar; notun içindeki virgül kaynakta olmayan "ilk şeridin alt kenarında)" parçasını çıkarıyordu. Değer ve not aynı |

  Ölçüm (oturum 3'ün yeniden işlenmiş verisi, `--taban ~/va-olcum/okuma-isleme-20261205.json`): değişen yalnız B2-14-7, okunamayan → gösterilen; set 2 gösterilen 140 → 141, okunamayan 18 → 17. Yeni taban `~/va-olcum/okuma-kapanis-20261206.json`. Anahtarın sha256'sı açık notlarda.

<a id="karar-0052"></a>

### 0052: Satırın ilk hücresindeki birim yalnız satır adından satıra yayılır (2026-12-05, Mac, `satir-birimi`; kural 1)

- **Sorun ([0050](#karar-0050) kök nedeni):** `verification.answer._row_measures` satırın ilk hücresindeki parantezli birimi (devrik tablo için) satırın bütün etiketli değerlerine sayıyordu. "Torque: 25 (Nm) | Speed: 1500", "Boy (cm): 170 | Ağırlık: 70", "Width（mm）: 56 | Length: 40" satırlarında "1500 Nm", "70 cm", "40 mm" cümleleri birim denetimini geçiyordu.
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

<a id="karar-0053"></a>

### 0053: Tek düzeltme turu yalnız değişikliğin açtığı açıklar içindir (2026-12-06, Mac; ürün sahibi kararı)

- **Sorun:** [0052](#karar-0052)'de ikinci inceleme dört kural 1 açığı buldu; dördü ana dalda da vardı. CLAUDE.md'nin "tek düzeltme turu" maddesi ikinci açıkta geri almayı söylüyordu; geri alma, dalın kapattığı vakaları yeniden açacaktı. Ürün sahibi o gün istisnayla birleştirdi.
- **Karar:** CLAUDE.md "Kural değişiklikleri" > "Tek düzeltme turu" maddesine eklendi: "Bu kural değişikliğin açtığı açıklar içindir; incelemenin bulduğu, ana dalda da var olan açıklar açık notlara yazılır ve geri almaya gerekçe olmaz."
- **Sınır:** değişikliğin açtığı ikinci açıkta geri alma aynen geçerli. İncelemenin önerisi ürün sahibince onaylandı (2026-12-08) ve CLAUDE.md'nin aynı maddesine eklendi: "Değişiklik ana daldaki bir açığın görülme yolunu genişletiyorsa, açığı değişiklik açmış sayılır." Ana dalda da olan açık, değişikliğin "doğrulanmış yanlış 0" iddiasının dışında kalır; raporda ayrıca yazılır.
- Kod değişmedi.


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
- **Sonraki yol okuma tarafında:** belirsiz işaret parçada hücreye bağlı taşınır (bugün parça düzeyinde sözcük listesi). Yeniden işleme ister; form satırlarıyla aynı yeniden işlemede, Mac'te yapılır.
- **Ölçülmüş kazanç (o iş için kanıt):** hücre düzeyinde işaretle F3–F5 3/3 açıldı; görüntü denetiminde açılan 5 hücrenin 5'i doğru. İşaretin gerekli olduğu yer de ölçüldü: DE141'de işaret yanlış değeri tutuyor (indekste "3 3/4", görüntüde "¾").
- 45 koruma vakası ve hedef vakanın xfail'i kalır; hücreye bağlı işaret geldiğinde xfail geçmeli, koruma vakaları gizli kalmalı.
- Yeniden işleme, yeniden okuma yok.


<a id="karar-0055"></a>

### 0055: Tablo satırı alıntısı 600 karaktere kadar uzar; cevap istemi ve şema değişti (2026-12-08, Windows, `alinti-siniri`; ürün sahibi onayı)

- **Sorun (gerçek tanı):** V2 taban koşusunda (günlük 2709, 2714, 2716, 2722) model doğru değeri söyledi ama alıntı şemadaki 150 karakterde kesildi; değerin ya da varyantın hücresi alıntıya girmedi ("cümlede kendi alıntısında olmayan sayı", "alıntı birebir değil": "4XL: 3"te kesik, "varyant hücresi alıntıda değil"). Gerçek belgelerdeki 4.295 tablo satırının %42'si 150 karakterden uzun (ortanca 117, %95'lik 323, %99'luk 779, en uzun 1.766).
- **Değişiklik (istem ve şema; doğrulayıcı değişmedi):** `answer_v1.md` 2. kural: düz metinde en fazla 150 karakter kalır; hücreleri " | " ile ayrılan tablo satırında alıntı satırın başından cümledeki değerin hücresine kadar yazılır, hücre ortasından kesilmez, gerekirse satırın tamamı, en fazla 600 karakter. `answer_v1.schema.json`: alıntı `maxLength` 150 → 600.
- **Neden 600, neden düz metin 150 kaldı:** hedef satırlarda değerin hücresi 135–451. karakterde bitiyor; 600 satırların %98,3'ünün tamamını kapsar. Daha uzun satırda (RL AQL tabloları, 1.100+) alıntı değerin hücresinde biter. Cevap çıktı sınırı (1.200 belirteç) değişmedi; iki tam satır alıntısı sığar. Düz metinde kesilen alıntı vakası yok ve kısa alıntı ilk doğrulanmış cümlenin süresini korur.
- **Doğrulayıcı gözden geçirildi, dokunulmadı:** kesik alıntı hoşgörüsü (`quote._at_limit`, 135 karakter ve üstü) uzunluğa bakar; şemanın 600'de keseceği alıntı da bu yoldan geçer (yeni test). Hoşgörüyü yalnız sınıra dayanan alıntıya daraltmak denendi; mevcut 18 test 150'den uzun kesik alıntı kurduğu için geri alındı. Bilinen sonuç: 135 karakterden uzun alıntı artık daha sık olacak (bu koşuda 38 alıntının 17'si 150'den uzun, en uzunu 344, 600'e dayanan 0); hoşgörünün türü aynı, görülme sıklığı artar. `test_quote_padded_with_spaces_is_not_a_cut_quote` açığı (xfail) aynı duruyor.
- **Günlük tekrarı:** doğrulayıcı değişmediği için aynı (751 cevap, 841 cümle; gösterilen 578 / 578, açılan 0, yeni gizlenen 0).
- **Canlı (33 soru, hedefler ve F1 üçer koşu; günlük 2779–2824, 0,013 $):** yanlış gösterilen 0.

  | Hedef | Taban | Bu dal (3 koşu) |
  |---|---|---|
  | F13 TT-100157, 001 kodu | gizli | 3/3 gösterildi ("Black"; alıntı 339 karakter) |
  | F15 6028355 Tall inseam MD | gizli | 3/3 gösterildi (34) |
  | R3 RL 501+ Measurement numune | gizli | 3/3 gösterildi (32; alıntı 344 karakter) |
  | F8 6029278 beyaz gövde kumaşı | gizli | 0/3: üçünde seçeneksiz netleştirme ("Hangi gövde kumaşı?") |
  | B1 dikiş payı | gizli | 0/3: "alıntılar farklı kaynaklardan birleştirilmiş" (alıntı sınırıyla ilgisi yok) |
  | F1 6013448 beden aralığı (D6 bekçisi) | gizli | 1 seçeneksiz netleştirme, 2 gizli (ham değer "XS-5XL", şablon satırı; Kural E tuttu) |

- **Kabul ölçütü tutmayan yer:** tabanda gösterilen 9 sorudan ikisi bu koşuda gizlendi. F14 (looper): model bu kez "140.0000 m" yazdı ("kaynakta yazmayan birim"). F18 (Chest Width LG): model "LG: 25" yerine satırı baştan alıntıladı, tolerans hücresinin belirsiz işareti gizledi. İkisi aynı gün eski istemle ([0054](#karar-0054) koşusu, 2759 ve 2763) de gizlendi; taban tek koşuydu. F18 türü gizleme uzun alıntıyla artar; 0054 denemesi bunu açıyordu (bu dalın F3–F6 cevapları, 2784–2787, o doğrulayıcıyla gösteriliyordu) ama geri alındı, yol okuma tarafında.
- **Süre ve maliyet (günlükten):** ilk doğrulanmış cümle ortancası taban 2,72 sn (9 cevap), bu dal 2,17 sn (16 cevap); cevap başına ortalama maliyet 0,000294 $ → 0,000289 $.
- **Açık kalan:** F8'de netleştirme (taban 1 koşuda gizli, burada 3/3 netleştirme): istem değişikliğinin yan etkisi olabilir, tek soruda görüldü; izlenecek.
- **Testler:** `test_table_row_quote_may_run_to_the_value_cell_beyond_the_plain_text_limit` (şema sınırı ve istemdeki sayılar birlikte), `test_long_row_quote_matches_and_may_be_cut_at_the_schema_limit`.
- Yeniden işleme, yeniden okuma yok; kural sürümü değişmedi.

**İnceleme ve tek düzeltme turu (2026-12-08).** İnceleme, değişmeyen doğrulayıcıda bu değişikliğin görülme yolunu genişlettiği bir kural 1 açığı buldu (0053'e göre değişikliğin açığı): kesik alıntı hoşgörüsü (135 karakter ve üstü, son 20 karakter denetlenmez) artık şemanın kesmediği 151–599 karakterlik tablo satırı alıntılarında da açıktı. Çalıştırılan girdiler: kaynakta yazmayan birim (`… Speed: 1500 rpm`), çarpan sözcüğü (`milyon`, `buçuk`, `eksi`), kesir çizgisinde biten hücre (`XL: 34 3/`), değiştirilmiş metin hücresi (`Status: Rejected`), uydurma hücre; hepsi doğrulanmış çıkıyordu. Düzeltme: `quote._at_limit` hücreli (" | " taşıyan) alıntıda 151–584 arasını kesik saymaz; hoşgörü yalnız 135–150 (ana daldaki davranış) ve şema sınırına 15 karakter kala (585+) açıktır. Mevcut testlerin hiçbiri değişmedi; incelemenin girdileri koruma testi oldu (9 vaka). Günlük tekrarında (841 cümle) açılan 0, yeni gizlenen 0; 33 soruluk koşunun alıntılarından hiçbiri bu hoşgörüye dayanmıyordu.

Açık kalanlar (koruma testi ya da not olarak duruyor; ikinci düzeltme turu yapılmadı):

- **Düz metinde 150'yi aşan alıntı:** tur 2'de kapandı (aşağıda).
- **135–150 arası hoşgörü ana dalda da var** (aynı girdiler orada da geçer); şema artık 150'de kesmediği için gerekçesi zayıfladı. Kaldırmak eski günlük tekrarında doğru cümle gizler; karar ekibin.
- **Anlam açığı genişledi (kural yazılmaz):** istemin tarif ettiği alıntı satırın başından değerin hücresine kadar bütün hücreleri taşır; varyant olmayan etiketli hücrelerde yanlış hücrenin sayısı da alıntıda geçer ("Bel genişliği 25", doğrusu 22; kurgu). Varyant sütunlarında hücre bağı tutuyor.
- **Çıktı sınırı:** şemanın izin verdiği en büyük cevap (8 öğe × 2 alıntı × 600) 1200 belirteci aşar; aşılırsa cevap `MODEL_FAILED` olur, yanlış değer göstermez ama akışta gösterilmiş cümleler de düşer. 33 soruluk koşuda görülmedi (en uzun alıntı 344).
- **İstem metni:** "en kısa kaynak parçası" ile "satırın başından değerin hücresine kadar" aynı cümledeydi; tur 2'de tek kurala indi (aşağıda).

**Tur 2 (2026-12-08; ürün sahibi kararı): düz metin bandı ve istem cümlesi.**

- **Doğrulayıcı:** `quote._at_limit` 150'yi aşan alıntıyı yalnız hücreliyse ve şema sınırına 15 karakter kala (585+) kesik sayar; düz metinde hoşgörü yalnız 135–150 (şemanın ana dalda kestiği yer). Düz metinde 150'yi aşan alıntı birebir geçiyorsa kabul edilir, sonu kaynakta yazmıyorsa reddedilir (`test_plain_quote_beyond_the_prompt_limit_is_not_a_cut_quote`, artık xfail değil).
- **Testler:** kesik alıntı testlerinin 150'den uzun alıntıyla kurulu olanları (13 test, 42 vaka) kaynak metinleri değişmeden 135–150 bandına taşındı: alıntının başı kaynağın daha ilerisinden başlıyor (`CUT_HEAD`, `WORD_HEAD`, `DASH_HEAD`, `BAR_HEAD`, `_KNOWN_GAP_HEAD`). Taşınmasalardı olumsuz olanlar kuyruk yüzünden değil uzunluk yüzünden geçerdi. Boşlukla uzatılmış alıntı açığı (xfail) 135–150 bandında duruyor; testi banda taşındı (140 → 125 boşluk).
- **Günlük tekrarı (751 cevap, 841 cümle; ana dal / bu dal):** gösterilen 578 / 578, sonuç ya da gerekçe farkı 0. Günlükte düz metin alıntısı 499, 150'den uzunu 0; 150'den uzun 17 alıntının hepsi tablo satırı.
- **İstem:** 2. kuralın alıntı cümlesi tek kural: "Düz metinde: cümlenin dayandığı en kısa kaynak parçası, en fazla 150 karakter. Hücreleri " | " ile ayrılan tablo satırında: satırın başından cümledeki değerin hücresine kadar, hücreyi ortasından kesmeden, en fazla 600 karakter". "Gerekirse satırın tamamı" çıktı (değer son hücredeyse kural zaten satırın tamamını verir).
- **Canlı (13 arayüz sorusu birer, F13 / F15 / R3 üçer koşu; RL6 ile R3 aynı soru, R3'ün ilk koşusu RL6 sayıldı; günlük 2825–2846):** yanlış gösterilen 0. F13 3/3 (Black), F15 3/3 (34), R3 3/3 (32). 13 sorudan doğru gösterilen 8 (RL1, RL2, RL4, RL5, RL6, B3, B5, B6); gizli 3 (RL3, B1, B4; tur 1'de de gizli); bulunamadı 2 (B2: tur 1'de de; B7: yeni). RL4'ün ilk denemesi (2828) sağlayıcı zaman aşımıydı (iki sağlayıcı ilk belirteci süresinde göndermedi; cevap üretilmedi, maliyet 0), bir kez yinelendi (2846).
- **Gerileme: B7 (çapraz kesim önerisi, düz metin).** Aynı sekiz kaynakla model 3 koşunun 2'sinde "bulunamadı" dedi (2836, 2848; 2847 doğru). Aynı gün karşılaştırma: ana dal istemi 3/3 doğru (2849–2851), tur 1 istemi 3/3 doğru (2852–2854). Karşı yönde RL4 (AQL satırı, Sample Pull 315): yeni cümleyle 3/3 gösterildi (2846, 2862, 2863), tur 1 cümlesiyle 1/3 (2856 ve 2861 gizli: model "Lot Size" hücresini alıntıya almadı; 2860 gösterildi); ana dalda önceki dört koşuda gösteriliyordu. Yani tur 1 cümlesi RL4'ü, yeni cümle B7'yi düşürüyor; üçer koşu, küçük örnek. İstem üçüncü kez değiştirilmedi (CLAUDE.md: istemi değiştirip yeniden ölçme); karar ürün sahibinde.
- **Maliyet:** tur 2 canlı toplamı 0,0117 $ (39 cevap; karşılaştırma koşuları dahil).
- **İstem yazımı seçimi (2026-12-08, ürün sahibinin kuralı; her koşu yeni sohbet; günlük 2864–2933, 0,0218 $):** (a) tur 1 cümlesi, (b) tek kurallı cümle; doğrulayıcı ikisinde de bu dalın ucu.

  | Soru (koşu) | (a) doğru gösterilen / gizli / bulunamadı / yanlış | (b) doğru gösterilen / gizli / bulunamadı / yanlış |
  |---|---|---|
  | B7 çapraz kesim (10) | 9 / 0 / 1 / 0 | 9 / 0 / 1 / 0 |
  | RL4 Sample Pull 315 (10) | 1 / 9 / 0 / 0 | 4 / 6 / 0 / 0 |
  | R3 (5) | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
  | F13 (5) | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
  | F15 (5) | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
  | Toplam (35) | 25 / 9 / 1 / 0 | 28 / 6 / 1 / 0 |

  Kural: yanlış gösterilen yazım elenir; kalanlarda doğru gösterileni çok olan girer. **(b) girdi** (dalda zaten oydu; doğrulayıcı değişmedi, günlük tekrarı ana dalla aynı). Üçer koşuda görülen B7 farkı (1/3'e 3/3) onar koşuda yok: iki yazımda da 9/10. RL4 iki yazımda da çoğunlukla gizli, gerekçe hep aynı: model satırı "Lot Size: 10,001-35,000" hücresinden değil değerin hücresinden alıntılıyor, cümledeki lot aralığı dayanaksız kalıyor ("cümlede kendi alıntısında olmayan sayı"); ana dalda önceki dört koşuda gösteriliyordu, 13 soruluk sette izlenecek. (b) ile cevaplar kısalıyor ("315", "32", "MD bedende 34"); ilk doğrulanmış cümle ortancası (a) 2,48 sn (25 cevap), (b) 3,08 sn (28 cevap); cevap başına maliyet 0,00031 $, aynı.

<a id="karar-0056"></a>

### 0056: Karma kesir tek değer: denendi, iki incelemede kural 1 açığı verdi, geri alındı (2026-12-08, Windows, `karma-kesir`; kural 1; ürün sahibinin isteği)

- **Sorun (gerçek tanı, duruyor):** günlük 2718, 2762, 2804: satır "XS: 24 | SM: 24 1/2 | …", cümle "SM beden ölçüsü 24 1/2" `hücre bağı: cümlede değerin varyantı yok: ['xs']` ile gizleniyor. `numbers_in` karma kesri parçalıyor (24, 1, 2); XS'in "24"ü cümlede geçmiş sayılıyor. Sayfa görüntüsünde (6026411 s.14) SM "24 ½": cümle doğru. Öbür yön [0044](#karar-0044)'teki açık: kaynak "14 3/4" iken "14" tek başına doğrulanabiliyor.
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

<a id="karar-0057"></a>

### 0057: Hakem ölçümü 1 (güçlü modellerle): ölçütleri tutan model yok; "LLM hakem yok" sürüyor (2026-12-08, Windows; yalnız ölçüm, ürün sahibinin isteği)

- **Ne ölçüldü:** doğrulamadan geçen bir cümlenin sorunun kastettiği değeri söyleyip söylemediğini ikinci bir modelin yakalayıp yakalamadığı. Ürüne bağlanmadı; kod değişikliği yok. Betik ve çıktılar repo dışında (`~/va-denetim/v2/hakem/`).
- **Set (167 kayıt):** pozitif 23 (gerçek 7: günlük 2727, 2867, 2615 "14 ve 7", 2249, 2193 "XS-5XL", 2701 F1 cevabı, 2564; kurgu 16: RL Level 4 "%100" ve açık notlardaki 15 açık sınıfından birer cümle); negatif 140 (iki günlükte doğrulanmış gösterilen tekil soru-cümle çiftleri; sayısal 107, sayısız 33); belirsiz 4 (ayrı tutuldu). Negatif etiketleri görüntüyle doğrulanmadı.
- **Girdi ve istem:** soru, cümle, cümlenin alıntıları ve alıntıların geldiği kaynak parçaları (belge adı, bölüm, metin). 26 Kasım istemi; yalnız girdinin tarifi değişti. Sıcaklık 0, akıl yürütme kapalı, yalnız katı ZDR uçları.

  | | Gemma 4 26B (Parasail, NextBit) | Claude Haiku 5.5 (Bedrock) | GPT-6.1 Terra (Azure) |
  |---|---|---|---|
  | Fiyat ($/M giriş / çıkış) | 0,13 / 0,40 | 0,10 / 0,50 | 1,00 / 5,00 |
  | Gerçek pozitif, yakalanan | 0/7 | 5/7 | 2/7 |
  | Kurgu pozitif, yakalanan | 13/16 | 14/16 | 14/16 |
  | Yanlış veto, sayısal | 0/107 | 18/107 | 1/107 |
  | Yanlış veto, sayısız | 0/33 | 3/33 | 2/33 |
  | Gecikme medyan / p95 (sn) | 0,94 / 2,27 | 1,02 / 1,30 | 1,74 / 2,16 |
  | Maliyet (set, 167 çağrı) | 0,012 $ | 0,022 $ | 0,122 $ |

- **Kaçanlar:** şablon satırı ("XS-5XL", 2193 ve 2701) ve RL Level 4 "%100" üç modelde de kaçtı: doğru satır hakemin girdisinde yok. Gemma gerçek vakaların hiçbirini yakalamadı. Haiku 2727, 2867, 2615, 2249 ve 2564'ü yakaladı; Terra yalnız 2615 ve 2249'u.
- **Yanlış vetolar:** Haiku 21 (%15): RL Level 3 "%10" cümlesinin 8 yazımı, RFT "85%-90%" (2), kesik alıntılı load list cümlesi (2) ve tekil 9 cümle; aynı cümlenin öbür yazımlarını geçirdi. Terra 3 (%2,1): load list (2), "Actual Sizes" cümlesi (1).
- **Pozitiflerde üçer koşu:** Gemma ve Haiku 3/3 aynı; Terra iki kurgu vakada 2'ye 1.
- **26 Kasım ölçütleri (yakalama ≥ %80, yanlış veto ≤ %5, p95 ≤ 1 sn):** hiçbir model tutmuyor. Haiku yakalama %71, yanlış veto %15, p95 1,30 sn; Terra %29, %2,1, 2,16 sn; Gemma %0, %0, 2,27 sn.
- **Karar:** "Doğrulama yalnız kodla yapılır; LLM hakem yok" sürüyor. **Ölçüm 2 açık:** aynı set, hakemin girdisi o soruda cevap modeline giden bütün kaynaklar, tek soruluk istem (ürün sahibinin isteği, 2026-12-08).
- **Maliyet:** 0,196 $ (639 çağrı). Yeniden işleme ve yeniden okuma yok.

<a id="karar-0058"></a>

### 0058: Hakem ölçümü 2 ve pilot (Terra 6.1, ayarın arkasında, varsayılan kapalı): kabul tuttu (ölçüt 1 düzeltildi), kod ölçüm 3'e kadar birleştirilmez (2026-12-08, Windows, `hakem-kayit`; ürün sahibinin isteği)

**Ölçüm 2 (bütün kaynaklarla; yalnız ölçüm, repo dışı).** [0057](#karar-0057)'deki 167 kayıt. Hakemin girdisi: soru, cümle, o soruda cevap modeline giden bütün kaynaklar (ortalama 7; belge adı ve bölümüyle), alıntılanan kaynaklar işaretli. Tek soruluk istem: "cümledeki her değer, cümlenin andığı şeyin değeri mi?"; cümlenin soruyu cevaplayıp cevaplamadığı sorulmaz. Pozitifler üçer koşu, çoğunluk.

  | | Claude Haiku 5.5 (Bedrock) | GPT-6.1 Terra (Azure) |
  |---|---|---|
  | Gerçek pozitif, yakalanan | 6/7 | 4/7 |
  | Kurgu pozitif, yakalanan | 14/16 | 12/16 |
  | Yanlış veto, sayısal / sayısız | 26/107, 14/33 | 0/107, 0/33 |
  | Gecikme medyan / p95 (sn) | 1,05 / 1,51 | 1,37 / 1,87 |
  | Maliyet (set, 167 çağrı) | 0,041 $ | 0,275 $ |

- Terra'nın yakaladıkları: 2727, 2615 "14 ve 7", 2249, 2701 (F1). Kaçanlar: 2193 ("apparel chart size range XS-5XL"), 2867 (56mm sorusuna dört ayarın hepsi), 2564 ("her alan için 250 karakter"). Üçü de kendi andığı şeyin değerini doğru söylüyor; hata sorunun başka şeyi sormasında, istem bunu sormuyor.
- Haiku veto olarak kullanılamaz: yanlış veto %29; en az 12'sinde gerekçe "değer doğru eşleşiyor" derken karar veto.
- Maliyet 0,348 $ (426 çağrı).

**Ürün sahibinin kararları (2026-12-08).** Hakem ölçüm 2'deki biçimiyle pilota girer: `openai/gpt-6.1-terra`, yalnız ZDR sağlayıcı (Azure), aynı istem ve girdi. Rozet ve ses hakemi en çok 2 sn bekler; cevap metni bugünkü gibi akar. Maliyet kabul (cevap başına ≈0,0016 $). Hakem süresinde cevap vermez ya da hata verirse cümle bugünkü gibi gösterilir, durum günlüğe yazılır. Hakem yeni bir denetim katmanı; "bir giren bir çıkar" için ürün sahibi istisnası. Kural E'ye bu turda dokunulmaz.

**Pilotun kodu (`hakem-pilot` dalında; ana dala girmedi).**
- Ayar `VA_JUDGE_MODEL` (varsayılan boş: hakem yok, hiçbir istek gitmez), `VA_JUDGE_PROVIDERS` (varsayılan `azure`); süre sınırı 2 sn. Çağrı mevcut yardımcı model istemcisiyle (`JsonModel`); yeni dosya yalnız istem (`generation/prompts/judge_v1.md`, ölçüm 2'deki metin).
- Hakem yalnız doğrulayıcıdan geçen cümlelere bakar; cümleler paralel sorulur. Akışta `item_verified` (rozet ve ses) hakemin kararını bekler, sıra korunur. Veto: cümle gizlenir, sorun türü "hakem: değer başka şeyin değeri" (gerekçe ve hakemin gösterdiği kaynak no günlükte). Süre aşımı ve hata: cümle bugünkü gibi gösterilir. Uzlaşma yolunda (netleştirme adayları aynı cevabı veriyorsa) veto netleştirme sorusunu bırakır. Günlükte cümle başına karar, gerekçe, süre, maliyet (`diagnosis.judge`); maliyet `cost_usd`'ye eklenir.
- **İnceleme:** bu dalın açtığı kural 1 açığı 0. Üç düz hata bir turda düzeltildi: (1) hakemin yakalanmayan istisnası soruyu düşürüyordu, artık "hata"; (2) istemci kopunca hakem çağrıları sürüp olay ve ses üretiyordu, artık iptal; (3) aynı cümle başka alıntıyla yinelenince veto delinebiliyordu, artık cümle başına tek karar. Denetim sayısı +1 (hakem), çıkan 0 (ürün sahibi istisnası). Testler 2431 geçti, 17 xfail.
- **Bilinen farklar (hakem açıkken):** hakem beklenirken cevap sağlayıcısı düşerse hiçbir cümle açılmadığı için yedek sağlayıcıya geçilir (kapalıyken kısmi cevap kalırdı); sıfırlanan denemenin ve süresi aşan çağrının maliyeti kayda girmez (`cost_usd` eksik kalabilir).

**Pilot ölçümü (uygulama yolundan; 33 taban sorusu birer, 13 arayüz sorusu üçer kez; her soru yeni sohbette; günlük 2934–3007 kapalı, 3008–3079 açık).**

  | | Hakem kapalı | Hakem açık |
  |---|---|---|
  | Doğru gösterilen soru (33 taban + 13 arayüz) | 11 + 7 = 18 | 10 + 7 = 17 |
  | Yanlış gösterilen | 2 (2962: B2 56mm dört ayar; 2965: B5 "48mm") | 1 (3035: B2 56mm dört ayar) |
  | Hakem çağrısı / veto / süre aşımı / hata | yok | 33 / 0 / 1 / 0 |
  | İlk "Doğrulandı" rozeti, medyan / p95 (sn) | 3,10 / 6,43 (35 cevap) | 4,15 / 4,55 (33 cevap) |
  | Cevap başına maliyet | 0,00031 $ | 0,00099 $ |

- Hakem hiçbir cümleyi veto etmedi; açık ile kapalı arasındaki soru farkları cevap modelinin koşudan koşuya değişmesi (F1, F9, R6, B5, B7), hakemin etkisi değil. Hakem çağrısı medyan 1,34 sn, p95 1,75 sn; çağrı başına 0,0013 $.
- Açıkken gösterilen yanlış: günlük 3035, "2 iğne arası mesafe ayarları 8mm → 9mm, 10mm → 11mm, 12mm → 13mm veya 14mm → 15mm" (56mm sorusu, doğrusu 10mm → 11mm). Hakem "geçti" dedi: değerler kaynakta gerçekten o satırın değerleri. Ölçüm 2'de kaçan 2867 ile aynı tür.
- **Kabul ölçütleri:** (1) hakem açıkken yanlış gösterilen kapalıdan fazla değil: tuttu (2 → 1). Ölçüt ilk yazımında "hakem açıkken yanlış gösterilen 0" idi ve o haliyle tutmuyordu (1); ürün sahibi ölçütü düzeltti (2026-12-08): kastedilen kapalıya göre artmamasıydı. 2 → 1 farkı hakemin işi değil (veto 0); 2965 açık koşuda "bulunamadı" çıktı. (2) Veto edilen doğru cümle ≤ %5: tuttu (0 veto). (3) Doğru gösterilen soru en çok 1 düşer: tuttu (18 → 17). (4) Rozet p95 en çok 2 sn uzar: tuttu (6,43 → 4,55; medyan 1,05 sn uzadı).
- **Sonuç:** kabul tuttu; kod `hakem-pilot` dalında kalır ve ölçüm 3'e ("doğru cümle, yanlış soru" için ikinci soru) kadar birleştirilmez. "Doğrulama yalnız kodla yapılır; LLM hakem yok" sürüyor. Bu sette hakemin yakalayacağı tür (cümle kendi içinde yanlış: 2727, 2249, "14 ve 7") hiç gösterilmedi; gösterilen tek yanlış "doğru cümle, yanlış soru" türü ve bu istemle yakalanmıyor.
- Kapalı koşuda gösterilen ikinci yanlış: günlük 2965, "Bold Essential için değer 48mm'dir." (soru SS25–FW26 kadın ürünlerinde tek şerit; 48mm kaynakta çocuk bloğunun değeri). Üç gösterim de (2962, 3035, 2965) açık notlarda ve özetin bilinen kural 1 açıklarında.
- Maliyet: pilot ölçümü 0,084 $ (144 cevap, 33 hakem çağrısı). Yeniden işleme ve yeniden okuma yok.

<a id="karar-0059"></a>

### 0059: Hakem ölçümü 3 (iki soruluk istem, "doğru cümle, yanlış soru"): kabul edildi; hakemin süre sınırı 2,5 sn (2026-12-08, Windows, `hakem-kayit`; ürün sahibinin isteği)

**Ölçüm (yalnız ölçüm, repo dışı).** Set 170 kayıt: [0058](#karar-0058)'deki 167 kayıt ve pilot ölçümünde gösterilmiş üç anlam hatası (günlük 2962, 3035, 2965); hepsi o soruda cevap modeline giden bütün kaynaklarla. Yalnız GPT-6.1 Terra (Azure, ZDR). İstem: ölçüm 2'nin sorusu ve ikinci soru: "Cümle, kullanıcının sorusunun andığı şeyin (ürün, model, beden, seviye, ölçü, alan) değerini mi söylüyor?" Soru birden çok şeyi kapsıyor ve cümle hepsini ayırarak veriyorsa geçer; cümle sorunun sormadığı şeyin değerini veriyor ya da soruyla eşleşmeyen seçenekleri sorulanın değeri gibi sayıyorsa veto. "Soruyu tam cevaplamıyor" veto nedeni değil (istemde açıkça yazılı). Pozitifler üçer koşu, çoğunluk; istem bir kez yazıldı, bir kez ölçüldü.

  | | Ölçüm 2 (tek soru) | Ölçüm 3 (iki soru) |
  |---|---|---|
  | Gerçek pozitif, yakalanan | 4/7 | 9/10 |
  | Kurgu pozitif, yakalanan | 12/16 | 14/16 |
  | Yanlış veto, sayısal / sayısız | 0/107, 0/33 | 2/107, 2/33 |
  | Gecikme medyan / p95 (sn) | 1,37 / 1,87 | 1,39 / 2,01 |
  | Maliyet | 0,300 $ (213 çağrı) | 0,338 $ (222 çağrı) |

- Yeni yakalanan gerçek pozitifler (hepsi 3/3): 2867, 2962 ve 3035 (56mm sorusuna dört ayar; 2962 ile 3035 aynı girdi), 2193 (şablon satırı XS-5XL), 2965 (kadın ürünleri sorusuna çocuk bloğunun 48mm'si). Kaçan: 2564 ("her alan için 250 karakter", 0/3; hakem tedarikçi adını "alanlardan biri" sayıyor).
- Kurgu: yeni yakalananlar birimli başlık (3/3) ve ilk hücre (2/3); kaçanlar Level 4 "%100" kurgusu ve 0054 (okuma belirsizliği; hakemin girdisinde işaret yok).
- Vetolanan negatifler: N071 ve N083 (günlük 2489, 2585; load list sorusu, "kabul şartı Low Level bağlamına özgü"), N079 ve N082 (günlük 2530, 2562; "beden aralığı (Size Range)" sorusuna "Actual Sizes XS-4XLT"). "Soruyu tam cevaplamıyor" gerekçeli veto yok. Belirsiz gruptan N129 (2719) da veto edildi; orana girmez.
- 222 çağrının 13'ü 2 sn'yi aştı (ölçüm 2'de 213'te 9); en uzunu 5,33 sn. Hata ve okunamayan karar 0.

**Ürün sahibinin kararları (2026-12-08).**
- Ölçüm 3 kabul edildi: yanlış veto ≤ %5 tuttu, gerçek pozitif yakalama ≥ %80 tuttu (9/10), p95 ≤ 2 sn ölçütü 2,01 sn ile aşıldı; fark ihmal edilebilir sayıldı.
- N079 ve N082 yanlış veto sayılmaz ("tartışmalı": soru Size Range'i soruyor, cümle Actual Sizes'ı veriyor); gerçek yanlış veto 2/140 (%1,4).
- Hakemin süre sınırı 2,5 sn (önceki karar 2 sn, [0058](#karar-0058)).
- 2564 bilinen kural 1 riski olarak kalır.
- Pilot iki soruluk istemle ve 2,5 sn sınırla yeniden ölçülür (`hakem-pilot` dalı); bu kayıt pilottan önce birleşir.

<a id="karar-0060"></a>

### 0060: Hakem pilotu 2 (iki soruluk istem, 2,5 sn): kabul ölçütleri tuttu, hakem yine hiçbir cümleyi veto etmedi; ayar varsayılan kapalı, açma kararı ürün sahibinde (2026-12-08, Windows, `hakem-pilot`; ürün sahibinin isteği)

**Değişen.** `generation/prompts/judge_v1.md` ölçüm 3'ün istemi ([0059](#karar-0059), aynı metin); hakemin süre sınırı 2,5 sn. Başka kod değişmedi; hakemin kodu ve davranışı [0058](#karar-0058)'deki gibi. Veto sorun türünün adı aynı kaldı ("hakem: değer başka şeyin değeri"); ikinci sorunun vetosu da bu adla yazılır, gerekçe günlükte.

**Ölçüm (uygulama yolundan, yalnız hakem açık; 33 taban sorusu birer, 13 arayüz sorusu üçer kez, her biri yeni sohbette; günlük 3080–3151). Kapalı taban 0058'deki koşu (2934–3007), yeniden koşulmadı.**

  | | Hakem kapalı (0058) | Hakem açık, pilot 1 (0058) | Hakem açık, pilot 2 |
  |---|---|---|---|
  | Doğru gösterilen soru (33 taban + 13 arayüz) | 11 + 7 = 18 | 10 + 7 = 17 | 10 + 9 = 19 |
  | Yanlış gösterilen | 2 (2962, 2965) | 1 (3035) | 1 (3135) |
  | Hakem çağrısı / veto / süre aşımı / hata | yok | 33 / 0 / 1 / 0 | 36 / 0 / 1 / 0 |
  | İlk "Doğrulandı" rozeti, medyan / p95 (sn) | 3,10 / 6,43 (35 cevap) | 4,15 / 4,55 (33 cevap) | 4,01 / 6,73 (36 cevap) |
  | Cevap başına maliyet | 0,00031 $ | 0,00099 $ | 0,00102 $ |

- **Gösterilen yanlış, günlük 3135** (arayüz B2, 56mm, 2. koşu): "2 iğne arası mesafe (2-needle distance) seçenekleri 8mm → 9mm, 10mm → 11mm, 12mm → 13mm ve 14mm → 15mm"; doğrusu 10mm → 11mm. Hakem bu cümlede 2,51 sn'de süre aşımına düştü; karar gereği cümle hakemsiz gösterildi. Aynı cümleyi hakem ölçüm 3'te 3/3 veto etmişti (2867, 2962).
- **Veto 0.** Hakemin baktığı öbür 35 cümlenin hepsi doğruydu ve geçti; yanlış veto 0. Aynı sorunun öbür koşularında (3107, 3134, 3136) cümle hakeme gelmeden gizlendi ya da "bulunamadı" çıktı. Yani bu koşu hakemin canlıda bir yanlışı durdurduğunu göstermedi.
- Kapalıya göre soru farkları (RL4 2/3, B7 2/3 doğru gösterildi; F1 netleştirme) cevap modelinin koşudan koşuya değişmesi; hakemin etkisi değil.
- Hakem çağrısı medyan 1,35 sn, p95 2,24 sn; 36 çağrının 3'ü 2 sn'yi, 1'i 2,5 sn'yi aştı. Çağrı başına 0,0015 $.
- **Kabul ölçütleri:** (1) açıkken yanlış gösterilen ≤ kapalının yanlış gösterileni (2): tuttu (1); hedef 0 tutmadı. (2) Yanlış veto, gösterilen doğru cümlelerin ≤ %5'i: tuttu (veto 0). (3) Doğru gösterilen soru en çok 1 düşer: tuttu (18 → 19). (4) Rozet p95 en çok 2,5 sn uzar: tuttu (6,43 → 6,73; medyan 0,91 sn uzadı). (5) Süre aşımı oranı: 1/36 (%2,8); o tek aşım gösterilen yanlışa denk geldi.
- **Sonuç:** dal birleşmeye hazır; `VA_JUDGE_MODEL` varsayılan boş, hakem kapalı. Açma kararı ürün sahibinde; açılırsa CLAUDE.md'deki "LLM hakem yok" cümlesi değişir. Açılana kadar "Doğrulama yalnız kodla yapılır" sürüyor.
- Maliyet: 0,073 $ (72 cevap, 36 hakem çağrısı). Yeniden işleme ve yeniden okuma yok. Testler 2431 geçti, 17 xfail.

<a id="karar-0061"></a>

### 0061: Hakem açıldı: varsayılan GPT-6.1 Terra; hakem cevap vermezse cümle gizlenir; "LLM hakem yok" kararı değişti (2026-12-08, Windows, `hakem-ac`; ürün sahibinin kararı)

**Değişen karar.** 2026-11-26 ve [0042](#karar-0042)'deki "Doğrulama yalnız kodla yapılır; LLM hakem yok" kararı yeni kanıtla değişti: ölçüm 3 ([0059](#karar-0059): gerçek pozitiflerin 9/10'u, yanlış veto 2/140), pilot 2 ([0060](#karar-0060)) ve günlük 3135 (hakem süre aşımına düşünce yanlış cümle gösterildi).

**Ürün sahibinin kararları (2026-12-08).**
- Hakem açılır: `VA_JUDGE_MODEL` varsayılanı `openai/gpt-6.1-terra` (Azure, ZDR). Boş verilerek kapatılabilir; boşken hiçbir istek gitmez.
- Süre aşımı (2,5 sn) ve hata: cümle gizlenir ([0058](#karar-0058)'deki "bugünkü gibi göster" kararı değişti; neden 3135). Sorun türleri "hakem: süre aşımı" ve "hakem: hata" gizleme sayılır. Bu bir sıkılaştırma.
- Veto sorun türünün adı: "hakem: değer sorulan şeyin değeri değil" (eski kayıtlarda "hakem: değer başka şeyin değeri").
- CLAUDE.md kural 1: "Güvence"ye hakem cümlesi, "Güvence değil"e hakemin yanılabileceği ve rozetin yeni sözü ("değer kaynakta yazıyor ve hakem itiraz etmedi") eklendi; "LLM hakem yok" cümlesi kalktı. Ayrı "Rozet" maddesi yeni cümleyle birleşti.
- "Bir giren bir çıkar": hakem için ürün sahibi istisnası sürüyor (0058); çıkarılacak kural adayı Kural E (şablon satırı; hakem 2193 ve 2701'i yakalıyor), ayrıca değerlendirilecek.

**Kod.** Gizleme kararı tek yerde (`Judgement.hides`: durum "geçti" değilse gizle); akış (rozet, ses), son cevap ve uzlaşma yolu aynı özelliği kullanır. Günlükte üç gerekçe ayrı tür: veto, "hakem: süre aşımı", "hakem: hata"; cümle başına karar `diagnosis.judge`'da. Denetim sayısı değişmedi. İnceleme: bu değişikliğin açtığı kural 1 açığı 0; eksik bulunan üç test (akışta süre aşımı ve hata, uzlaşmada süre aşımı ve hata) aynı turda eklendi. Testler 2433 geçti, 17 xfail.

**Ölçüm (uygulama yolundan, varsayılan ayarla; 13 arayüz sorusu üçer kez, her biri yeni sohbette; günlük 3152–3190).**

  | 13 arayüz sorusu | Hakem kapalı (0058) | Pilot 2 (0060) | Hakem açık (bu karar) |
  |---|---|---|---|
  | Doğru gösterilen soru | 7 | 9 | 8 |
  | Yanlış gösterilen | 0 | 1 (3135) | 0 |
  | Hakem çağrısı / veto / süre aşımı / hata | yok | 26 / 0 / 1 / 0 | 25 / 1 / 0 / 0 |
  | İlk "Doğrulandı" rozeti, medyan / p95 (sn) | 3,07 / 4,83 | 3,95 / 6,73 | 4,32 / 5,73 |
  | Cevap başına maliyet | 0,00028 $ | 0,00129 $ | 0,00092 $ |

- **Veto, günlük 3174** (B2, 56mm, 2. koşu): "2 iğne arası mesafe (2-needle distance) ayarları 8mm → 9mm, 10mm → 11mm, 12mm → 13mm ve 14mm → 15mm şeklindedir." Gerekçe: "Diğer 3S genişliklerinin ayarları da 56 mm için verilmiş; 56 mm ayarı 10 mm → 11 mm'dir." (kaynak 3). Doğru veto: cümle yanlıştı (2867, 2962, 3035, 3135 ile aynı). Hakemin canlıda durdurduğu ilk yanlış.
- Süre aşımı 0, hata 0; hakemin gizlediği doğru cümle 0. Hakem çağrısı medyan 1,30 sn, en uzunu 2,09 sn.
- Pilot 2'ye göre fark: RL4 (315) bu kez üç koşuda da doğrulayıcının kuralıyla gizlendi ("cümlede kendi alıntısında olmayan sayı"), hakeme gitmedi; cevap modelinin koşudan koşuya değişmesi.
- İlk soru (3152) uygulama açıldıktan hemen sonra soruldu ve rozeti 49,6 sn'de geldi (soğuk açılış); p95'e girmiyor, en büyük değer o.
- **Kabul:** yanlış gösterilen 0: tuttu. Doğru gösterilen soru pilot 2'ye göre en çok 1 düşer: tuttu (9 → 8).
- Maliyet 0,036 $ (39 cevap, 25 hakem çağrısı). Yeniden işleme ve yeniden okuma yok.

**Bilinen yan etkiler.**
- Hakem sağlayıcısı çökerse ya da yavaşlarsa sistem değer göstermez, yalnız kaynak: doğrulayıcıdan geçen her cümle "hakem: hata" ya da "hakem: süre aşımı" ile gizlenir. Pilot ölçümlerinde 2,5 sn'yi aşan çağrı 1/36 ve 0/25; günlükte bu iki türün sayısı izlenmeli.
- Terra'nın Azure ZDR ucu listeden düşerse uygulama hiçbir soruyu cevaplamaz ("ZDR uç noktası yok"); kapatmak için `VA_JUDGE_MODEL` boş verilir.
- Cevap seti ölçümleri (`evals.run_questions`, `evals.run_documents`) artık hakemle koşar: önbellekte hakem cevabı olmadığı için çevrimdışı koşuda cümleler "hakem: hata" ile gizlenir ve sorular ıska sayılır. Önbelleğin bir kez ücretli yenilenmesi ya da ölçümde hakemin kapatılması ekip kararı; bu turda yapılmadı (açık notlar).
- Rozet medyanı kapalıya göre ≈1,3 sn uzun; cevap başına maliyet ≈3 kat (0,0003 → 0,0009 $).

<a id="karar-0062"></a>

### 0062: Cevap seti hakemli ölçülür (hakem cevabı önbellekte); Kural E ölçümü: çıkarılamaz (2026-12-08, Windows, `hakem-onbellek`; ürün sahibinin isteği)

**Ürün sahibinin kararları (2026-12-08).**
- Cevap seti (taban 7 ve 11) hakemli ölçülür: önbellek bir kez ücretli yenilenir, hakem cevabı da önbelleğe girer, sonraki koşular ücretsizdir.
- CLAUDE.md'den silinen "Rozet" maddesi silinmiş kalır ([0061](#karar-0061)).
- Ekibe devredilenlere: hakem sağlayıcısı çökerse sistem değer göstermez; acil durumda `VA_JUDGE_MODEL` boş verilir.

**Kod.**
- Hakem isteği ölçümün cevap önbelleğinden (`evals/answer_cache.py`) zaten geçiyordu; anahtar istek gövdesinin özeti, yani model, istem, soru, cümle, alıntılar ve kaynaklar. Önbellekteyse istek gitmez.
- Çevrimdışı koşuda (`--offline`) önbellekte olmayan hakem cevabı artık açık hata: `JudgeNotCached` ("hakem önbellekte yok (soru …)"); cümle sessizce "hakem: hata" ile gizlenmiş sayılmaz. `evals.run_questions` ve `evals.run_documents` her sorudan sonra denetler.
- Ölçümde hakemin süre sınırı 30 sn (`build_ask_deps(..., judge_limit_seconds)`; uygulamada 2,5 sn değişmedi). Neden: süresi aşan çağrı önbelleğe yazılmaz; 2,5 sn sınırıyla yenileme koşusu ile önbellekten koşu ayrışırdı. Ölçüm hakemin kararını ölçer, süresini değil; süre aşımı gizlemeleri uygulama günlüğünden izlenir.
- Test: önbellekte varsa istek gitmez; yoksa çevrimdışı koşu açık hata verir. Testler 2434 geçti, 17 xfail.

**Taban 7 ve 11 koşulamadı (Windows).** Üretilmiş setlerin çalışma klasörü (`chunks.json`, indeks) ve cevap önbelleği bu makinede yok; önceki koşular Mac'te. Burada koşmak setlerin taranmış sayfalarını ve fotoğrafını yeniden okutmayı gerektirir (yeniden okuma; ekip açıkça istemedikçe yapılmaz). Yenileme ve ardından `--offline` koşusu Mac'te yapılacak; kabul (yanlış gösterilen 0; hakemin gizlediği doğru cümle vaka vaka; 40/40'tan düşen her soru) o koşuda ölçülür. Açık notlarda.

**Kural E ölçümü (yalnız ölçüm, repo dışı; Terra, bütün kaynaklarla, cümle başına bir çağrı; uygulamadaki istem).** Soru: Kural E ([0032](#karar-0032); şablon satırı, "önekli etiketin değeri öneksiz etiket diye sunulmuş") kapalı varsayılsa hakem aynı cümleleri veto ediyor mu?

- **Kural E'nin gizlediği 7 vaka: 6/7.** Veto: 2181, 2186, 2466, 2530, 2562 (2530 ile aynı girdi), 2594. **Kaçan: 2598** ("6013448 için beden aralığı XS-5XL'dir."; hakem: "Beden aralığı kaynakta ürünün ölçüm tablosuyla eşleşiyor."). Aynı cümleyi başka kaynak sırasıyla (M2697) veto etti.
- Günlükte Kural E'yi tetikleyen bütün cümleler: 16 günlük kaydı, 10 ayrı girdi; veto 9/10 (kaçan yine 2598). Öbürleri: W2725 ve M2686, M2701, M2735, M2780, M2781 (aynı girdi; ölçüm 3'te veto), M2696, M2697, 2934.
- Kural E'nin geçirdiği, "Size Range" / "Actual Sizes" / "Chart Size Range" alıntılı gösterilen cümleler: 10 ayrı girdi. Geçen 7 (hepsi doğru). Veto 3: 2193–2197'nin "The apparel chart size range is XS-5XL." cümlesi (doğru veto; bilinen gösterilmiş yanlış, Kural E geçiriyor) ve "Size Range" sorusuna "Actual Sizes XS-4XLT" diyen iki cümle (2530, 2562; [0059](#karar-0059)'da "tartışmalı" sayıldı). Gerçek yanlış veto 0.
- **Sonuç: Kural E çıkarılamaz** (ölçüt 7/7 ve yanlış veto 0; 6/7). Kural E ile hakem birbirini tamamlıyor: hakem Kural E'nin geçirdiği "apparel chart size range" biçimini yakalıyor, Kural E hakemin kaçırdığı 2598'i. "Bir giren bir çıkar" için hakemin ürün sahibi istisnası sürüyor; çıkarılacak kural adayı yok.
- Maliyet 0,021 $ (11 yeni çağrı; 9 girdi ölçüm 3'te aynı istemle ölçülmüştü, yeniden çağrılmadı).
