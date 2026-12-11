# Kararlar: Cevap modeli ve istem

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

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
    Yanlış ret 6'dan 10'a çıktı; bu bedel kabul edildi. **2026-12-11'de istemden çıkarıldı**
    (madde 1'in niteleyici cümlesi, madde 6'nın ilk cümlesi ve girişteki "'Bulunamadı' demek
    her zaman yanlış cevap vermekten iyidir"); yerine sorudaki kod kaynakta yoksa cümle uyarıyla
    gösterilir ([0076](dogrulama-niteleyici.md#karar-0076)).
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
| `istem-turu` (birleştirilmedi) | Üç değişiklik: durum, ad ve etiket değerleri belgedeki yazımıyla (C1); birim değerin kendi sütun başlığındaysa yazılır (B8, örnek "Ücret (EUR): 37,25"); `parça="şekil"` tanımlandı. Ölçütler ölçümden önce sabit: C1 5/5 özgün ifade, B8 5/5 "TL", taban setlerinde kötüleşen yok, doğrulanmış yanlış 0 | Windows, 2026-11-26, canlı, ≈0,053 $: C1 5/5 ve B8 5/5 tuttu; taban 7 38/40 (20 Kasım 39/40; `dikim-revizyon-netlestir` netleştirmeyi atladı, iki revizyonu listeledi), taban 11 39/40 (aynı); yüklü sınır seti 5 koşuda D6 iki kez şablon aralığını ("Apparel (XS-5XL)") doğrulanmış gösterdi, D1 bir kez sürümsüz değer. Ölçüt tutmadı; istem yeniden denenmedi, birleştirilmedi. D6'nın yeni istemden mi kaynaklandığı ayrılmadı (eski istemle aynı sette karşılaştırma koşusu yapılmadı); taban karşılaştırması 20 Kasım Windows çıktısıyla, aynı gün eski istemle koşu yok. **#171 (istem turu; eski açık notlarda "S4 işi", dil sorusu S4'ten ayrı):** birleştirilmeden kapatıldı; ölçüt tutmadı (taban 7'de `dikim-revizyon-netlestir`, D6). D6 artık Kural E ile korunuyor (#172). İstem değişmeden dondurma (ürün sahibi kararı, 2026-11-26; [0031](surec-ve-turlar.md#karar-0031)). 2026-12-02'de güncel `main`'e taşınıp aynı gün eski istemle karşılaştırmalı yeniden ölçüldü (`istem-turu-20261202`): C1 ve B8 5/5 ama D6'da doğrulanmış yanlış, yine birleştirilmedi ([0037](surec-ve-turlar.md#karar-0037)) |
| `v3-niteleyici-sade` (PR #275) | Giriş: "emin olmadığın hiçbir şeyi söyleme … 'Bulunamadı' demek her zaman … iyidir" yerine "kaynakta yazmayan hiçbir değeri söyleme. Kaynak soruyu cevaplıyorsa cevap ver; kaynakta cevap yoksa 'bulunamadı' de". Madde 1'in niteleyici cümlesi ("ayırt edici niteleyici kaynakta yoksa bulunamadı") ve madde 6'nın ilk cümlesi ("ürün, model, sürüm uyuşmuyorsa o kaynağı kullanma") çıkarıldı | Mac, 2026-12-11, 110 koşu, aynı gün main'e karşı: cevaba ulaşan 78 → 78, QM 26/28 → 28/28, uyarısız yanlış 0, uydurma 0; Under Armour A 0/3 → 3/3 ([0076](dogrulama-niteleyici.md#karar-0076)) |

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

## Karar belgeleri

<a id="karar-0002"></a>

### 0002: Ölçümle verilen kararlar

Tarih: 2026-11-09. Ölçümler üretilmiş test setiyle yapıldı. Gerçek belgelerle yeniden denenecek konular [açık notlarda](../acik-notlar.md).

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

<a id="karar-0016"></a>

### 0016: Konu adlandırıcıya yalnız belge başlığı ve bölüm başlıkları gider (kural 4'e istisna)
Tarih: 2026-11-19. Ürün sahibi kararı.

**Önce.** Belge hazır olunca yardımcı model (ZDR, `apps/worker/topics.py`) belgeye konu adı veriyordu; modele başlık ve ilk 8 parçanın en fazla 1500 karakteri gidiyordu. Kısa belgede bu belgenin tamamıydı ve çağrı soru anında değil yüklemede yapılıyordu; karar kaydında yoktu (mimari denetimi, 2026-11-19).

**Karar.** Modele yalnız belgenin başlığı ve bölüm başlıkları (parçaların bölüm adları, belgedeki sırasıyla, tekrarsız, en fazla 1500 karakter) gider; parça metni ve değerler gitmez. Bu, kural 4'e ("buluta yalnızca parçalar gider") bilinçli bir istisnadır: çağrı yüklemede yapılır ve parça değil başlık gönderir. Sağlayıcı yine ZDR süzgecinden geçer.

**Bedeli.** Başlığı olmayan belgeler (ör. tek paragraflık Word dosyası) yalnız belge adıyla adlandırılır; konu adı zayıflayabilir. Konu adı yalnız arayüzdeki gruplamayı etkiler, cevabı etkilemez. Var olan konular değişmez; yeni yüklenen ya da konusu olmayan belgeler yeni kuralla adlandırılır.

**Yeniden düşünülür.** Gruplama kullanılamayacak kadar bozulursa.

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

- **Kabul ölçütü tutmayan yer:** tabanda gösterilen 9 sorudan ikisi bu koşuda gizlendi. F14 (looper): model bu kez "140.0000 m" yazdı ("kaynakta yazmayan birim"). F18 (Chest Width LG): model "LG: 25" yerine satırı baştan alıntıladı, tolerans hücresinin belirsiz işareti gizledi. İkisi aynı gün eski istemle ([0054](dogrulama.md#karar-0054) koşusu, 2759 ve 2763) de gizlendi; taban tek koşuydu. F18 türü gizleme uzun alıntıyla artar; 0054 denemesi bunu açıyordu (bu dalın F3–F6 cevapları, 2784–2787, o doğrulayıcıyla gösteriliyordu) ama geri alındı, yol okuma tarafında.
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

<a id="karar-0072"></a>

### 0072: Kaynak etiketine sayfa numarası ve sayfa bandı eklendi, ölçüm birleştirme şartını tutmadı; kod geri alındı (2026-12-10, Windows, `v3-kaynak-etiketi`, ürün sahibi kararı; V3 adım 6, ikinci parça; kural 8)

- **Soru:** [0071](arama.md#karar-0071)'in bıraktığı yol: 18 B ve V2 elle kapanış 1 ve 12'de doğru parça modele gidiyor, model parçanın sayfasını ve ürününü bilmiyor. Cevap modeline ve hakeme giden kaynak etiketine sayfa numarası ve ürün adı eklemek bunları açar mı?
- **Denenen (dalda `bec864f`, geri alındı `git revert` ile; ana dal değişmedi):** etiketin ek alanları tek işlevde üretildi, cevap modeli ve hakem aynısını gördü: `<kaynak no="1" belge="…" bölüm="…" sayfa_bandı="…" sayfa="15">` ve `[1] Belge: … | Bölüm: … | Sayfa bandı: … | Sayfa: 15`. Sayfa bandı: belgenin sayfalarının en az %60'ında (en az 3 sayfa) aynen yinelenen, harf içeren tablo hücresi; belgenin kendi metninden, sorgu anında, belge başına bir kez; bulunamazsa hiçbir şey eklenmez. Parça kaydı, indeks, vektörler, istem metinleri ve şema değişmedi; yeniden işleme ve yeniden vektörleme yok.
- **Niteliğin adı neden "ürün" değil:** yöntem yinelenen hücreyi buluyor, ürünü değil; başka bir belgede "Gizli" gibi bir hücre ürün diye gitmesin (ürün sahibi, 2026-12-10).
- **Bant çıkan belgeler:** 399 belgenin 17'si (17 föy, hepsinde ürün adı; altısında ikinci hücre olarak "Under Armour App/Accys Prod: <model>"); öbür 382 belgede hiçbir şey. Kural 2 açısından kanıt dar: 17 föy tek şablon.
- **Doğrulayıcı:** etiket alıntı metnine ve doğrulayıcının kaynağına (`to_prompt_sources`) girmedi. Günlük tekrarı (867 cevap, 885 cümle; 256 cevabın kaynağı bantlı belgeden; deponun kendi `to_prompt_sources` yolundan): gösterilen 673 → 673, gizlenen 212 → 212, çıktı ana dalla bayt bayt aynı.
- **Ölçüm (uygulama yolundan, hakem açık, günlük 3047–3162, bulut 0,271 $; önce = adım 5, [0070](netlestirme-ve-sohbet.md#karar-0070)):** V3 seti 110 koşu ve V2 elle kapanış 1 ve 12 ikişer kez.

  | | önce | sonra | şart |
  |---|---|---|---|
  | cevaba ulaşan (doğru ya da uyarılı) | 72 | 66 | 72'den geri gitmez: **tutmadı** |
  | uyarısız yanlış | 0 | 0 | 0: tuttu |
  | gösterilen uydurma | 0 | 0 | 0: tuttu |
  | QM gösterilen | 27/28 | 28/28 | en az 27/28: tuttu |
  | bir cümlesi gösterilen koşu | 76 | 71 | |
  | hakem: geçti / veto / süre aşımı | 99 / 9 / 2 | 91 / 18 / 6 | |
  | hakem süresi, ortalama | 1,57 sn | 1,65 sn | |

  - *Kaybedilen 10 koşu:* 8 A1 (ikinci çağrı cevap çıkaramadı, yönlendirme), 8 B2 (AQL 2.5 cümlesi hakem süre aşımıyla gizli; 1.0 ve 0.65 cümleleri gösterildi), 9 B1 ve 23 A1 (hakem süre aşımı), 10 A1, 10 A2 ve 10 B2 (model yalnız s.74 cümlesini verdi, o da gizlendi; önce s.90 cümlesi gösteriliyordu), 17 A1 (alıntı birebir değil), 17 B1 (hakem süre aşımı), 19 A1 (alıntı birebir değil). *Kazanılan 4:* 5 B1, 11 A2, 12 A1, 24 A1. Sayım elle, adım 5'in koşularıyla cümle cümle karşılaştırılarak yapıldı.
  - *11 A2 (günlük 3122), doğru sayıldı:* "501 -1200 lot büyüklüğü için numune boyutu 32'dir." gösterildi, hakem geçirdi; kaynak kartı Quality Manual s.29. Test setinin puanlama notu (soru 11, ürün sahibi, 2026-12-10): soru belge adı vermiyor; kaynak kartında belge adı görünüyorsa ve değer o belgede doğruysa "doğru". İndeksteki sayfa metni (QM s.29, 6.1.1 AQL Level I Single Plan Sampling Plans; taramadan, belirsiz işaretsiz): "Lot Size: 501 -1200 | Sample Size: 32". İlk sayımda bu not gözden kaçtı ve koşu uyarısız yanlış yazıldı; düzeltildi. Ret sayısını veren ikinci cümle hücre bağıyla gizli.
  - *Hedef sorular:*

    | Soru | önce | sonra |
    |---|---|---|
    | 18 A (iki koşu) | bulunamadı, bulunamadı | bulunamadı, bulunamadı |
    | 18 B (iki koşu) | bulunamadı, bulunamadı | bulunamadı, bulunamadı (`:41` ve `:42` yine modele gitti, 6. ve 3. sıra) |
    | V2 1, 6026412 seçili | bulunamadı (2026-12-10 elle kapanış) | gizli, iki koşu: model ürün adını etiketten alıp cümleye yazdı ama "Chart Size Range \| XXS-4XL" satırını seçti (beklenen "XS-XXL(4)", s.1); hücre bağıyla gizlendi, gösterilmedi (3158, 3161) |
    | V2 12 | bulunamadı, üç koşu (2710–2712) | bulunamadı, iki koşu (3159, 3162) |

  - *Etiketin görülen etkisi:* 24 A'da ve V2 1'de model cümleye model numarasını ya da ürün adını yazmaya başladı; 24'te s.15 ve s.16'yı ayrı ayrı kaynak gösterdi. Hedef dört sorunun hiçbirini açmadı.
- **Ölçümün sınırı:** her koşu bir kez; kayıpların dördü hakem süre aşımı; öbürleri model değişkenliğiyle de açıklanabilir (4, 12, 13 gibi etiketin ilgisiz olduğu sorularda da cümleler koşudan koşuya değişti). Etiketin payı bu ölçümden ayrılamıyor; şart ölçüme bağlı olduğu için ayrım aranmadı.
- **Karar (ürün sahibinin kuralı, 2026-12-10):** şart tutmadı, kod geri alındı; ikinci tur yok. `src/`, testler ve kural sürümleri ana dalla aynı.
- **Yeniden açmak için:** reddedilen, kaynak etiketine sayfa numarası ve sayfa bandı eklemektir; yeniden önerilmesi yeni kanıt ister ([02](../02_calisma_kurallari.md), "Kapanan karar"), ör. aynı kaynaklarla, model değişkenliğini ayıran çok koşulu bir karşılaştırma. V2 1'in yeni hali (doğru ürün, yanlış satır) ve 18 B kural 8'in form satırı ve şekil okuması tarafındadır; etiket onları açmıyor.
