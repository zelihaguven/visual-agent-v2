# Kararlar: Hakem

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Karar belgeleri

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

**Değişen karar.** 2026-11-26 ve [0042](surec-ve-turlar.md#karar-0042)'deki "Doğrulama yalnız kodla yapılır; LLM hakem yok" kararı yeni kanıtla değişti: ölçüm 3 ([0059](#karar-0059): gerçek pozitiflerin 9/10'u, yanlış veto 2/140), pilot 2 ([0060](#karar-0060)) ve günlük 3135 (hakem süre aşımına düşünce yanlış cümle gösterildi).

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

<a id="karar-0067"></a>

### 0067: V3 C1: yalnız "OCR değeri belirsiz" ile gizlenen cümlede hakem onaylı tablo kırpıntısı ve satır yazısı (2026-12-10, Windows, `v3-c1`; ürün sahibinin kararı)

**Karar (ürün sahibi, 2026-12-10).** Cümle gizli kalır; değeri sistem göstermez. Gizleme gerekçesi yalnız "OCR değeri belirsiz" ise ve hakem cümleyi geçirirse, cümlenin yerine kaynak tablonun 130 dpi kırpıntısı ve satır yazısı gösterilir; değeri kullanıcı görüntüden okur. Veto, süre aşımı, hata ya da hakem kapalı: kırpıntı yok, bugünkü gizli gösterim. Hücre bağı, birim ve öbür gerekçelerde davranış aynı. Yeniden işleme, yeniden okuma, yeni bağımlılık, cevap istemi değişikliği yok. Kapsam istisnası: [netleştirme ve sohbet](netlestirme-ve-sohbet.md), "Kapsam: ilk sürüm yalnız yazılı cevap verir".

**Aday koşulu (`steps.source_crop`).** Cümlenin bütün sorunları "OCR değeri belirsiz"; belirsiz değer cümlenin dayandığı tek bir kaynakta; o kaynak sayfada kutusu olan bir tablo satırı. Satırın kendi kutusu yok (satır bandı C2, yeniden işleme ister): kırpıntı tablonun tamamıdır. Aday hakeme gider (aynı süre sınırı); öbür gizli cümlelere istek gitmez. Adayın çağrısı gösterilen cümlelerinkinden ayrıdır ve kendi alıntılarıyla yapılır (`JudgeRun.start(candidate=True)`): aynı metinli gösterilen cümlenin kararı adayın alıntısıyla, adayın kırpıntısı başka alıntının kararıyla verilmez.

**Satır yazısı (`qualifier.identifying_cells`).** Satırı tanıtan hücreler, parçadaki yazımı ve sırasıyla. Girmeyenler: (a) herhangi bir yerinde rakam (kesir, üst simge dahil) ya da yazıyla sayı olan hücre, etiketi dahil ("Tol (-): -3/8", "Sort Order: 2155", "Vida: M8x1,25", "Tork:25Nm", "Adet: iki", "XS-4XL"); (b) belirsiz işaretli bir değerin harf düzeyinde (alt dize) geçtiği hücre. Tek istisna: değerinin tamamı en az iki harfle başlayıp en az iki rakam taşıyan tek bir kod olan, etiketi rakamsız hücre ("Dim: LG040"). Hücre kalmazsa yalnız kırpıntı. Neden: F7'de indeksteki değer yanlış okuma ("3 3/4"; görüntüde "¾"), hakem bunu göremez; satır yazısı değer taşısaydı yanlış değer gösterilirdi.

**Gösterim.** Uyarı (cevabın dilinde; metin ürün sahibinin, 2026-12-10): "Bu değeri doğrulayamadım. Aşağıdaki görüntü kaynak tablodan kesildi; değeri tablodan siz okuyun." Görüntü yüklenemezse uyarının yerine "Görüntü yüklenemedi; kaynak sayfasını açın." gelir (arayüz metni). Cümle doğrulanmamış sayılır: rozet "Doğrulanamadı" ya da "Kısmen doğrulandı · n cümle gizlendi"; "Doğrulandı" çıkmaz, sesle okunmaz. Uç: `/api/chunks/{id}/preview.png?crop=true` (mevcut uç; `preview.render_cropped_box`).

**Günlük.** Sorun türleri değişmez (kırpıntılı cümlenin sorunu yine "OCR değeri belirsiz"; hakemin adaya verdiği veto ya da süre aşımı `problems`a girmez, izleme sayımları aynı kalır). `diagnosis.judge` adayın kararını, `diagnosis.crops` gösterilen kırpıntıyı (cümle, parça, satır yazısı) taşır.

**Ölçüm (kod; bulut yok).** Günlük tekrarı (kayma düzeltmeli; 5 Aralık paketiyle özeti tutan kayıtlar: 68 cümle, 464 kayıt kayma yüzünden dışarıda): gösterilen 39 → 39, gizlenen 29 → 29, gerekçesi değişen 0. Yalnız "OCR değeri belirsiz" ile gizli 6 cümlenin 3'ü aday (2685, 2701, 2702; F3, satır yazısı "Dim: RS005 | Description: Front Rise from Top Edge - Straight"); öbür 3'ünün belirsiz değeri düz metin parçasında (2652, 2654, 2680; Bold). Başka gerekçeli cümlede aday 0. Testler 2514 geçti, 17 xfail. Canlı ölçüm ayrı oturumda (aşağıda, "Hedef").

**İnceleme (code-reviewer, tek düzeltme turu).** Bu değişikliğin açtığı kural 1 açığı 3, üçü de aynı turda kapandı, koruma testleri eklendi: (i) hakem çağrısı cümle metnine göre tekilleştiği için aday, aynı metinli gösterilen cümlenin kararını devralabiliyor ya da ona kararını verebiliyordu; (ii) satır yazısının ilk hâli harfle başlayan ölçüleri ("M8x1,25", "Ø12", "t=180°C"), boşluksuz "Tork:25Nm"yi ve yazıyla sayıyı gösterebiliyordu; (iii) belirsiz işaret tire ya da virgül komşuluğunda hücreyi ayıklamıyordu ("Top Edge - Straight"). İkinci açıkta değişiklik geri alınır ([02](../02_calisma_kurallari.md), "Tek düzeltme turu").

**Bilinen sınırlar.** (1) Kod istisnası harf-rakam biçimine bakar: "Fiyat: TL500" gibi bir değer de kod sayılır ve yazıya girer (iki okumada aynı okunmuş, parçadan birebir); rakamlı açıklama ("Thigh 1'' from Crotch Point") ve tireli iki parçalı kod ("BG-CV0007") yazıya girmez. Yarıda kalan akışta gösterilmiş kırpıntı son cevapta ve kayıtta kalır. (2) Belirsiz değer iki kaynakta ya da düz metin parçasındaysa kırpıntı yok. (3) Hakem değerin doğru okunduğunu değil, cümlenin doğru satırı andığını denetler; hakem yanılırsa yanlış tablonun kırpıntısı gösterilebilir, değer yine gösterilmez. (4) Aday cümleler hakeme gittiği için hakem çağrısı sayısı artar; akışta aday cümle hakemi bekler (en çok 2,5 sn).

**Hedef (ürün sahibi, 2026-12-10; ölçümden önce, tasarım gereği).** C1 hedefi 6 soru: F3, F4, F5, F6, F7, F18. Kabul: en az 5/6, yanlış satır görüntüsü 0, 33 soruda doğru gösterilen 11'den geri gitmez. **C1 dışı:** R1, R2 (hücre bağı) ve B3 (alıntıda olmayan sayı): gizleme nedenleri kırpıntının kapısından geçmiyor; C2 (satır bandı) da bunları açmaz. İlk hedef (9 soru, ≥7/9) bunun yerine geçti. **C2 koşulu:** yalnız 6 sorudan 5'in altı çıkarsa ve düşen soru satırı bulamama yüzündense.

**Öbür kararlar (ürün sahibi, 2026-12-10).** Satır yazısındaki kod istisnası kalır. [02](../02_calisma_kurallari.md) kural 1 "Güvence değil"e kırpıntı cümlesi eklendi.
