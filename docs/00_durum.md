# Durum

Son güncelleme: 2026-12-10 / `main` `252d089` üstünde `elle-kapanis-v2` (elle kapanış, V2 kapandı; Windows'a 5 Aralık paketi kuruldu).

Durumun tek yeri burası. Her satır kaynağına bağlı; ayrıntı kaynağında. Aktif görev: [01_aktif_gorev.md](01_aktif_gorev.md).

## Sürüm

- V1 2026-12-06'da kapandı ([V1 özeti](_archive/v1-ozet.md)); **V2 2026-12-10'da kapandı** (ürün sahibi onayı; özet aşağıda, "V2 kapanış özeti").
- Veri: 399 belge, 8.576 parça; kural sürümü PDF/Office 35; Windows paketi `va-veri-20261205.zip` (Mac oturumunda yeniden işleme olmadı, paket geçerli; [0065](kararlar/olcum.md#karar-0065); [V1 özeti](_archive/v1-ozet.md), "Uygulama ne yapıyor").
- Kurulu paket, bilgisayara göre: Windows'ta (ürün sahibinin bilgisayarı) 2026-12-10'dan beri `va-veri-20261205.zip` (o güne kadar 2 Aralık paketi, kural sürümü 29, kuruluydu; eski veri `data-20261202` klasöründe duruyor).
- Hakem açık: GPT-6.1 Terra (Azure, ZDR), süre sınırı 2,5 sn; cevap vermezse cümle gizlenir ([0061](kararlar/hakem.md#karar-0061)). Acil durumda `VA_JUDGE_MODEL` boş verilir ([açık notlar](acik-notlar.md), "Ekibe devredildi").
- Neyi güvence ediyor, neyi etmiyor: [02](02_calisma_kurallari.md), kural 1.
- Ekibe devredilenler: [açık notlar](acik-notlar.md), "Ekibe devredildi" ([0036](kararlar/altyapi.md#karar-0036)).

## Son ölçüm

- **Son ölçüm (2026-12-09, Mac, hakem açık, uygulama yolundan):** 33 V2 sorusu birer kez: doğru gösterilen 11 (8 Aralık tabanı 9; F14 ve F18 düştü, F13, F15, R3, B1 geldi), yanlış gösterilen 0. 13 arayüz sorusu üçer kez: doğru gösterilen 8 soru (önce 8), yanlış gösterilen 0, veto 1 (2737), süre aşımı 2 (2738, 2754; ikisi de doğru cümle gizledi). Taban 7 ve 11 hakemli: 40/40 ve 40/40. Testler 2471 geçti, 17 xfail ([0065](kararlar/olcum.md#karar-0065)).
- Önce/sonra tabanları:
  - 33 V2 sorusu: 8 Aralık tabanı (doğru gösterilen 9, yanlış 0) ve 9 Aralık ölçümü (yukarıda). Dosya repo dışı: `~/va-denetim/v2/taban-20261208.json` ve `taban-20261208.duzeltme.md` (Mac ve Windows'ta aynı yol).
  - 13 arayüz sorusu: yukarıdaki satır.
  - Okuma: 313 değerde gösterilen 273; B2 hedefte doğru 54, gösterilen yanlış 2, koruma ihlali 0, gerileme 0 ([V1 özeti](_archive/v1-ozet.md), "Son ölçümler"; taban dosyaları `~/va-olcum/` altında, Mac'te). 2026-12-09'da aynı.
  - Taban 7 ve 11: 40/40 ve 40/40, hakemli (2026-12-09, Mac; önbellek `evals/output/hakem-20261209/`, repo dışı) ([0065](kararlar/olcum.md#karar-0065)).

## V2 kapanış özeti

V2 (8–10 Aralık 2026), ürün sahibinin onayıyla 2026-12-10'da kapandı.

- **Yapılan:** hakem ölçüldü ve açıldı (GPT-6.1 Terra, 2,5 sn sınır; cevap vermezse cümle gizlenir; [0057](kararlar/hakem.md#karar-0057)–[0061](kararlar/hakem.md#karar-0061)); alıntı sınırı tablo satırında 150 → 600 karakter (0055); hakemli taban 7 ve 11 kuruldu; iki okuma denemesi kural 1 açığıyla geri alındı ([0063](kararlar/dogrulama.md#karar-0063), [0064](kararlar/parcalama-ve-donusturme.md#karar-0064)); doğrulamada kaybolan 10 vakanın tanısı ve kararları ([0065](kararlar/olcum.md#karar-0065)); kural 8 sütun adı yolu ölçüldü, seçilmedi ([0066](kararlar/parcalama-ve-donusturme.md#karar-0066)); "Bu belge zaten var" içeriğe bakıyor.
- **Ölçümler:** 33 V2 sorusu doğru gösterilen 9 → 11, yanlış 0; 13 arayüz sorusu 8, yanlış 0; taban 7 ve 11 40/40. Elle kapanış (2026-12-10, Windows, `va-veri-20261205`, 8 soru): doğru 2, kararsız 1, gizli 3, bulunamadı 2, **yanlış gösterilen 0**, hakem süre aşımı 0. 5, 8 ve 10 yalnız eski veriyle (2 Aralık paketi) doğru, yeni veride sorulmadı; 11 doğrulanamadı ([açık notlar](acik-notlar.md), "Elle kapanış testi").
- **Kural 1:** ölçülen sorularda gösterilen yanlış 0; güvencenin sınırı ve bilinen açıklar aşağıda ("Açık kural 1 riskleri") ve [02](02_calisma_kurallari.md), kural 1.
- **Bilinen sınırlar (elle kapanıştan):** form satırları ürün adını taşımıyor (1, 12; kural 8); seçeneksiz netleştirme (4, 7); tolerans hücresinin belirsiz işareti doğru değeri gizliyor (3; 0065 küme 5); model alıntıyı koşudan koşuya farklı kesiyor (2, kararsız); çelişki notu İngilizce cevapta Türkçe (9) ([açık notlar](acik-notlar.md)).
- **V2 dışı:** kural 8 form satırları, başlık onayı (B2), küme 2 ve 3, hakem yeniden denemesi ([açık notlar](acik-notlar.md), "V2 dışı").

## V2 sırası

V2 şu maddeler bitince kapanır (ürün sahibi, 2026-12-08; başlık onayı 2026-12-09'da ayrı madde oldu, aynı gün V2 dışına çıktı). Dördü de bitti:

1. **Mac oturumu, bitti (2026-12-09):** hakemli taban 7 ve 11 kuruldu (40/40, 40/40); iki okuma denemesi iki incelemede kural 1 açığı verdi, geri alındı ([0063](kararlar/dogrulama.md#karar-0063), [0064](kararlar/parcalama-ve-donusturme.md#karar-0064)); yeniden işleme ve yeni Windows paketi yok; değerlendirmede yanlış gösterilen 0 ([0065](kararlar/olcum.md#karar-0065)).
2. **33 V2 sorusunun hakemli yeniden ölçümü, bitti (2026-12-09):** doğru gösterilen 9 → 11, yanlış gösterilen 0 ([0065](kararlar/olcum.md#karar-0065)).
3. **Başlık onayı (tek soru B2): V2 dışı** (ürün sahibi, 2026-12-09; [0065](kararlar/olcum.md#karar-0065), "Başlık onayı"). Yalnız B2 / Bold s.12'yi kapsar; 0042'nin okumadaki başlık yolunu kastedip kastetmediği açık.
4. **Elle kapanış seti, bitti (2026-12-10, Windows):** yeni veriyle 8 soru soruldu: doğru 2, kararsız 1, gizli 3, bulunamadı 2, yanlış gösterilen 0, hakem süre aşımı 0; 5, 8, 10 ve 11 yeni veride ölçülmedi, ürün sahibi bu hâliyle kapattı; aynı günün ilk koşusu eski veriyle yapıldı, geçersiz ([açık notlar](acik-notlar.md), "Elle kapanış testi").

- **Mac oturumundan sonraki ilk iş, bitti (2026-12-09):** doğrulamada kaybolan 10 vakanın tanısı; en büyük küme (alıntı şema sınırında kesik, 4 vaka) 0055 ile kapanmıştı; açık kalan altı kümenin beşi için ürün sahibi 2026-12-09'da karar verdi ("Karar bekleyenler", Kapanan). W'de alıntı metni yok, "iki koşu yan yana" ölçütü tutmadı ([0065](kararlar/olcum.md#karar-0065), "Tanı").
- V2 listesinin kalanı (2–14) V2 dışı: [açık notlar](acik-notlar.md), "V2 dışı". Silinmedi.
- Listenin 1. maddesi (anlam denetimi ve hakem) kapandı: hakem ölçüldü ve açıldı ([0057](kararlar/hakem.md#karar-0057)–[0061](kararlar/hakem.md#karar-0061), [0062](kararlar/olcum.md#karar-0062)); kalanı aşağıda izleme.

## İzleme

- Hakem: günlükte "hakem: süre aşımı" ve "hakem: hata" sayısı (gizlenen doğru cümle; yeniden deneme yok, [0065](kararlar/olcum.md#karar-0065)); Azure ZDR ucu listeden düşerse uygulama soru cevaplamaz ([açık notlar](acik-notlar.md), "Gerçek belgelerde izlenecekler").
- Hakemin kaçırdığı iki tür: günlük 2564, "250 karakter" ([0059](kararlar/hakem.md#karar-0059)) ve günlük 2598, şablon satırı XS-5XL ([0062](kararlar/olcum.md#karar-0062)).
- RL4, çeviri düşmesi, gizlenen ölçü oranı, WARNING satırları: [açık notlar](acik-notlar.md), "Gerçek belgelerde izlenecekler".

## Karar bekleyenler

0. Aktif görev yok; V2 kapandı (2026-12-10). Sıradaki işi ürün sahibi seçer ([01](01_aktif_gorev.md) şablonda).
1. Qwen3-VL'in tek ZDR sağlayıcısı var; devre yeniden açılırsa seçenekler ([açık notlar](acik-notlar.md), "Okuma ve taranmış sayfalar").
2. Koruma testi olmayan geri alınmış kararlar: 0020, 0030, 0032, 0034 ([açık notlar](acik-notlar.md), "Cevap ve doğrulama").

Kapanan (2026-12-09, ürün sahibi): kural 8 sütun adı yolu seçilmedi ([0066](kararlar/parcalama-ve-donusturme.md#karar-0066)); tolerans denetimi kalır ([doğrulama](kararlar/dogrulama.md)); ses yüklemesi yalnız bellekte okunur ([ses](kararlar/ses.md), `kucuk-duzeltmeler`); "Bu belge zaten var" içeriğe (SHA-256) bakar ([arayüz](kararlar/arayuz.md)); başlık onayı V2 dışı (B; [0065](kararlar/olcum.md#karar-0065), "Başlık onayı"); tanının ekip kararları. Küme 2 (B3) ve 3 (B1) V2 dışı; küme 4 ve 5 (F14, F18) bilinen sınır, cevap istemine dokunulmaz; küme 7 hakem süre aşımına yeniden deneme yok, izlemede; Windows günlük dökümü getirilmeyecek ([0065](kararlar/olcum.md#karar-0065)).

Kapanan (2026-12-08): karar dosyaları daha da bölünsün mü (okuma-ocr, dogrulama, surec-ve-turlar, olcum, parcalama-ve-donusturme, dogrulama-niteleyici ve cevap-modeli ~10 bin token hedefini tutmuyor): şimdilik hayır (ürün sahibi, 2026-12-08). Ölçümde hakemin süre sınırı: 30 sn kalır ([0062](kararlar/olcum.md#karar-0062)).

## Açık kural 1 riskleri

Kaynak: [V1 özeti](_archive/v1-ozet.md), "Bilinen kural 1 açıkları" (tam metin orada) ve sonraki kararlar.

*Anlam (doğrulamanın güvencesi dışında; hakem bir kısmını durduruyor):*
- Şablon satırı: "Beden aralığı (Chart Size Range) XS-5XL'dir." biçimi; Kural E ve hakem birlikte kapatıyor, 2598 biçimi hakemden kaçıyor ([0032](kararlar/dogrulama.md#karar-0032), [0062](kararlar/olcum.md#karar-0062)).
- Notu okunmayan 4 fark tablosu: fark değeri ölçü diye gösterilebilir ([0029](kararlar/parcalama-ve-donusturme.md#karar-0029)).
- RL Level 4 "%100" (doğrusu %95; xfail) ve "en az %95" (günlük 2727; doğrusu ≥97%).
- FastReact "250 karakter" (günlük 2564; doğrusu 15): hakem de kaçırıyor ([0059](kararlar/hakem.md#karar-0059)).
- Bold 56mm: "14 ve 7" cümlesini yalnız OCR işareti gizliyor (xfail); başka satırın dört ayarını hakem veto etti (günlük 3174, [0061](kararlar/hakem.md#karar-0061)).
- Bold "48mm" (günlük 2965): kadın sorusuna çocuk bloğunun değeri.

*Doğrulayıcı (değer kaynakta var, bağı ya da birimi yanlış geçebilir; günlükte gösterilmiş cümle 0):*
- "…" ile birleştirilmiş alıntı tek hücre okunuyor; 0052'nin öbür üç açığı ([0052](kararlar/dogrulama.md#karar-0052)).
- Düz metin satırında etiketin birimi bütün sayılara gidiyor; harfle başlayan kod satır adı sanılıyor.
- Beden açığı 3, "Bel 40 ve 42" ([0046](kararlar/dogrulama.md#karar-0046), xfail).
- Bitişik kesir ("1¼" yazarken "11"; xfail) ve boşluklu karma kesirde tam kısım ([0056](kararlar/dogrulama.md#karar-0056)).
- Kesik alıntı: ham uzunluk kapısı boşlukla aşılabiliyor; listede olmayan sayı sözcükleri denetlenmiyor ([0045](kararlar/dogrulama.md#karar-0045)).

*Sayısız ya da biçim:*
- "$" okuyucu parçasında siliniyor, sayı doğru ([0048](kararlar/parcalama-ve-donusturme.md#karar-0048)).
- Bold s.11'de birincil okuma sözcükleri "düzeltiyor"; Lacoste s.5 "Hosiety".
- Seste boşlukla gruplanmış binlik ("1 500") yanlış okunuyor; aralık tiresi parçada boşluksuz "-".
- Kural 8: tablo satırlarının %23,8'i sütun adı taşımıyor, 2026-12-04 denetimi; 2026-12-09'da yakın tanımla 1.044/4.295, %24,3; "ad taşıyor" sayılan 178 satır aslında sayfa üst bandı: tarih ve marka yazısı sütun adı olmuş ([02](02_calisma_kurallari.md), kural 8). Açık iş, V2 dışı. Asıl engel form satırları (≈705 satır); iki deneme kural 1 açığıyla geri alındı (0050, 0064). Sütun adı yolu (ii: iki okumada aynı başlık, iii: sayfa devamı) ölçüldü: 109 satır, 5 belge; F1, S1/F2, F16, Q1'e etkisi yok; seçilmedi (ürün sahibi, 2026-12-09; [0066](kararlar/parcalama-ve-donusturme.md#karar-0066)).

*Hakemden gelen:*
- Hakem sağlayıcısı çökerse ya da 2,5 sn'de cevap vermezse değer gösterilmez (yanlış değil, gizleme; [0061](kararlar/hakem.md#karar-0061)).
