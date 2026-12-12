# Durum

Son güncelleme: 2026-12-12 / `belge-20261212-taban` (bugünkü main tabanı 84, QM 28/28; tek sınıflama; 11A teşhisi; başlık yayılımı durdu).

Durumun tek yeri burası. Her satır kaynağına bağlı; ayrıntı kaynağında. Aktif görev: [01_aktif_gorev.md](01_aktif_gorev.md).

## Sürüm

- V1 2026-12-06'da kapandı ([V1 özeti](_archive/v1-ozet.md)); **V2 2026-12-10'da kapandı** (ürün sahibi onayı; özet aşağıda, "V2 kapanış özeti").
- Veri: 399 belge, 8.572 parça; kural sürümü PDF/Office 36, görsel 25 (Mac paketi, 2026-12-12; 33 belge Mac'te yeniden işlendi). Bağlam başlığı beş belgede (Bold, Föy A, Föy B, QM, RL). **Windows paketi `va-veri-20261212.zip`** (commit `4ac9b0c`); `va-veri-20261205.zip` ve öncekiler geçersiz. Kurulum ve sha256: [açık notlar](acik-notlar.md), "Windows'a veri gönderme". Kaynaklar: [0065](kararlar/olcum.md#karar-0065); [V1 özeti](_archive/v1-ozet.md), "Uygulama ne yapıyor".
- Kurulu paket, bilgisayara göre: Windows'ta (ürün sahibinin bilgisayarı) 2026-12-10'dan beri `va-veri-20261205.zip` (o güne kadar 2 Aralık paketi, kural sürümü 29, kuruluydu; eski veri `data-20261202` klasöründe duruyor).
- Hakem açık: GPT-6.1 Terra (Azure, ZDR), süre sınırı 4 sn (2026-12-10'a kadar 2,5 sn; [0075](kararlar/hakem.md#karar-0075)); cevap vermezse cümle gizlenir ([0061](kararlar/hakem.md#karar-0061)). Acil durumda `VA_JUDGE_MODEL` boş verilir ([açık notlar](acik-notlar.md), "Ekibe devredildi").
- Neyi güvence ediyor, neyi etmiyor: [0068](kararlar/dogrulama.md#karar-0068).
- Ekibe devredilenler: [açık notlar](acik-notlar.md), "Ekibe devredildi" ([0036](kararlar/altyapi.md#karar-0036)).

## Son ölçüm

- **Son ölçüm (2026-12-09, Mac, hakem açık, uygulama yolundan):** 33 V2 sorusu birer kez: doğru gösterilen 11 (8 Aralık tabanı 9; F14 ve F18 düştü, F13, F15, R3, B1 geldi), yanlış gösterilen 0. 13 arayüz sorusu üçer kez: doğru gösterilen 8 soru (önce 8), yanlış gösterilen 0, veto 1 (2737), süre aşımı 2 (2738, 2754; ikisi de doğru cümle gizledi). Taban 7 ve 11 hakemli: 40/40 ve 40/40. Testler 2471 geçti, 17 xfail (o günün kaydı; bugün kodda 15 xfail) ([0065](kararlar/olcum.md#karar-0065)).
- Önce/sonra tabanları:
  - 33 V2 sorusu: 8 Aralık tabanı (doğru gösterilen 9, yanlış 0) ve 9 Aralık ölçümü (yukarıda). Dosya repo dışı: `~/va-denetim/v2/taban-20261208.json` ve `taban-20261208.duzeltme.md` (Mac ve Windows'ta aynı yol).
  - 13 arayüz sorusu: yukarıdaki satır.
  - Okuma: 313 değerde gösterilen 273; B2 hedefte doğru 54, gösterilen yanlış 2, koruma ihlali 0, gerileme 0 ([V1 özeti](_archive/v1-ozet.md), "Son ölçümler"; taban dosyaları `~/va-olcum/` altında, Mac'te). 2026-12-09'da aynı.
  - Taban 7 ve 11: 40/40 ve 40/40, hakemli (2026-12-09, Mac; önbellek `evals/output/hakem-20261209/`, repo dışı) ([0065](kararlar/olcum.md#karar-0065)).

## V2 kapanış özeti

V2 (8–10 Aralık 2026), ürün sahibinin onayıyla 2026-12-10'da kapandı.

- **Yapılan:** hakem ölçüldü ve açıldı (GPT-6.1 Terra, 2,5 sn sınır, bugün 4 sn ([0075](kararlar/hakem.md#karar-0075)); cevap vermezse cümle gizlenir; [0057](kararlar/hakem.md#karar-0057)–[0061](kararlar/hakem.md#karar-0061)); alıntı sınırı tablo satırında 150 → 600 karakter (0055); hakemli taban 7 ve 11 kuruldu; iki okuma denemesi kural 1 açığıyla geri alındı ([0063](kararlar/dogrulama.md#karar-0063), [0064](kararlar/parcalama-ve-donusturme.md#karar-0064)); doğrulamada kaybolan 10 vakanın tanısı ve kararları ([0065](kararlar/olcum.md#karar-0065)); kural 8 sütun adı yolu ölçüldü, seçilmedi ([0066](kararlar/parcalama-ve-donusturme.md#karar-0066)); "Bu belge zaten var" içeriğe bakıyor.
- **Ölçümler:** 33 V2 sorusu doğru gösterilen 9 → 11, yanlış 0; 13 arayüz sorusu 8, yanlış 0; taban 7 ve 11 40/40. Elle kapanış (2026-12-10, Windows, `va-veri-20261205`, 8 soru): doğru 2, kararsız 1, gizli 3, bulunamadı 2, **yanlış gösterilen 0**, hakem süre aşımı 0. 5, 8 ve 10 yalnız eski veriyle (2 Aralık paketi) doğru, yeni veride sorulmadı; 11 doğrulanamadı ([açık notlar](acik-notlar.md), "Elle kapanış testi").
- **Kural 1:** ölçülen sorularda gösterilen yanlış 0; güvencenin sınırı ve bilinen açıklar aşağıda ("Açık kural 1 riskleri") ve [0068](kararlar/dogrulama.md#karar-0068).
- **Bilinen sınırlar (elle kapanıştan):** form satırları ürün adını taşımıyor (1, 12; kural 8); seçeneksiz netleştirme (4, 7); tolerans hücresinin belirsiz işareti doğru değeri gizliyor (3; 0065 küme 5); model alıntıyı koşudan koşuya farklı kesiyor (2, kararsız); çelişki notu İngilizce cevapta Türkçe (9) ([açık notlar](acik-notlar.md)).
- **V2 dışı:** kural 8 form satırları, başlık onayı (B2), küme 2 ve 3, hakem yeniden denemesi ([açık notlar](acik-notlar.md), "V2 dışı").

V3: C1 (tablo kırpıntısı) denendi, ürün sahibi ekranda uygun bulmadı, birleştirilmedi; kod v3-c1 dalında kayıt olarak durur. Okuma (`v3-okuma`, 2026-12-10): veri satırında üçüncü okuma (Opus 5.5) iki incelemede kural 1 açığı verdi, geri alındı; başlık işareti ve şekilde varlık adımları düştü; kod ve kural sürümleri değişmedi, on koruma testi kaldı ([0067](kararlar/okuma-ocr.md#karar-0067)).

Kural 1 uygulandı (V3 adım 4, `v3-kural1-uygulama`, 2026-12-10): tek sorunu belirsiz okuma olan cümle hakemden geçerse "Doğrulanamadı, kaynaktan kontrol edin." uyarısıyla gösterilir, seslendirilmez; başka sorunu olan ya da hakemin geçirmediği cümle gizli kalır. V3 seti 110 koşu: uyarıyla gösterilen 0 → 16 (değerlerin hepsi sayfada doğru, 0/21 yanlış), gizli 27 → 12, doğru 55 → 53, gösterilen uydurma 0, QM 28/28 ([0068](kararlar/dogrulama.md#karar-0068)). Düzeltme turu: hakem çevrimdışı ölçümünde (84 koruma girdisi) hakemin geçirdiği yanlış cümleler doğrulayıcıda kapandı; kesrin parçası ve kaynakta olmayan ± eşleşme sayılmaz; günlük tekrarında gösterilen 568 → 568 ([0069](kararlar/dogrulama.md#karar-0069)).

Seçeneksiz netleştirme (V3 adım 5, `v3-netlestirme`, 2026-12-10): seçenekleri tek belgeye düşen netleştirme gösterilmez; netleştirme türü olmayan şemayla bir kez cevap istenir, gelmezse "bulunamadı". V3 seti 110 koşu: netleştirme 10 → 0, cevaba ulaşan 69 → 72, uyarısız yanlış 0, gösterilen uydurma 0; **QM 27/28** (5 B1, hakem süre aşımı; yeni yoldan geçmeyen koşu). Eski on koşunun 3'ü cevap, 2'si gizli, 5'inde ikinci çağrı cevap çıkaramadı; bu durumda sonuç "bulunamadı" değil yönlendirmedir (günlükte `redirect`: "net bir cevap çıkaramadım, soruyu daraltın" ve en yakın başlıklar). Bu bilgisayarda taban 7 ve 11: 38/40 ve 38/40, doğrulanmış yanlış 0 (üç sorunun beklentisi yönlendirme oldu) ([0070](kararlar/netlestirme-ve-sohbet.md#karar-0070)).

Parçaya bağlam (V3 adım 6, ilk parça, `v3-parca-baglam`, 2026-12-10): arama metni belge adını ve bölüm yolunu zaten taşıyor; eksik olan ürün adı (sayfa bandı, 17 föy) eklenip altı koşuda (14, 18, 25; A ve B) yerelde ölçüldü, hedef parçanın sırası değişmedi; kod yazılmadı, yeniden vektörleme ve yeniden işleme yok. 14 şekil okuması, 25 B form satırı bölünmesi, 18 B modelin gördüğü bağlam (kaynak etiketinde sayfa yok). Yan bulgu: sorudaki sezon kodu (SS27, FW26) föylerin metniyle eşleşip kapsamı genişletiyor ([0071](kararlar/arama.md#karar-0071)).

Kaynak etiketi (V3 adım 6, ikinci parça, `v3-kaynak-etiketi`, 2026-12-10): cevap modeline ve hakeme giden etikete sayfa numarası ve sayfa bandı (17 föyde ürün adı) eklendi; günlük tekrarı ana dalla bayt bayt aynı (gösterilen 673, gizlenen 212). Ölçüm (110 koşu ve V2 1, 12 ikişer kez; 0,271 $) birleştirme şartını tutmadı: cevaba ulaşan 72 → 66, uyarısız yanlış 0, gösterilen uydurma 0, QM 28/28; 18 A, 18 B ve V2 12 yine bulunamadı, V2 1 gizli (doğru ürün, yanlış satır). Kod geri alındı, ikinci tur yok; `src/` ana dalla aynı ([0072](kararlar/cevap-modeli.md#karar-0072)).

Uyarı özeti (V3, `v3-uyari-ozeti`, 2026-12-10): belge listesinde "Sayfa N: görsel okunmadı" uyarıları belge başına tek satırda toplanır ("{sayfa} sayfada {görsel} küçük görsel okunmadı", tıklanınca ayrıntı); öbür uyarılar ayrı kalır, hiçbiri saklanmaz; yalnız web, arka uç ve veri değişmedi. Okunmayan yazılı küçük görseller kural 3 açığı ([açık notlar](acik-notlar.md), "Okuma ve taranmış sayfalar").

Hücre bağı hakeme (V3 6h, `v3-hucre-bagi-hakem`, 2026-12-10, Mac): gerekçeleri yalnız belirsiz okuma ve hücre bağı olan cümlenin de hakeme gitmesi önerildi. Çevrimdışı denetimde (132 koruma girdisi, 0,10 $) hakem 47'sini geçirdi; aralarında bilinen yanlışlar var (şablon aralığı 9, komşu bedenin değeri 2, varyantı söylenmemiş değer ≈34). Şart gereği kod yazılmadı, 110 koşu yapılmadı; hücre bağı gizli kalır ([0073](kararlar/dogrulama.md#karar-0073)).

İkinci çağrı talimatı (V3 6i, `v3-ikinci-cagri`, 2026-12-10, Mac): netleştirme sonrası ikinci çağrıya "sorma, değeri koşuluyla ayrı cümlede yaz" notu eklendi. 110 koşu (0,256 $): hedef 5 koşunun beşi cevap, cevaba ulaşan 72 → 74, uyarısız yanlış 0, uydurma 0; **QM 26/28** (4 B1 ve 5 A1 hakem süre aşımı, ikinci çağrıya girmeyen koşular), şart tutmadı; hakem süre aşımı 2 → 9. Kod geri alındı, ikinci tur yok; `src/` ana dalla aynı ([0074](kararlar/netlestirme-ve-sohbet.md#karar-0074)). Yeniden ölçüm (aynı gün, `v3-ikinci-cagri-olcum`, 0,216 $): cevaba ulaşan 63, QM 22/28, uyarısız yanlış 0, uydurma 0; hakem süre aşımı 22, QM'deki 6 kaybın hepsi süre aşımı ve ilk çağrıdan; kod yine geri alındı.

Hakemin süre sınırı (V3, `v3-hakem-sure`, 2026-12-10, Mac): 2,5 → 4 sn, süre aşımı ve hata yine gizler. 110 koşu (0,20 $), aynı gün Mac'te 2,5 sn'ye göre: cevaba ulaşan 63 → 74, QM 22/28 → 26/28, uyarısız yanlış 0, uydurma 0; hakem süre aşımı 22 → 4. Bedel: ilk doğrulanmış cümle p95 7,05 → 9,87 sn. QM'nin iki kaybı: 5B2 alıntı birebir değil (hakemle ilgisiz), 7A2 hakem 4 sn'yi aştı. Sonraki ölçümlerin tabanı bu ölçüm ([0075](kararlar/hakem.md#karar-0075)).

İkinci çağrı talimatı birleşti (V3, `v3-ikinci-cagri-4sn`, 2026-12-10, Mac): 6i'de geri alınan not hakem 4 sn ile yeniden ölçüldü. 110 koşu (0,21 $), taban 4 sn ölçümü: cevaba ulaşan 74 → 75, QM 26/28 → 26/28 (gösterilen 27), uyarısız yanlış 0, uydurma 0; ikinci çağrıya giden 10 koşunun 9'u cevap (8A, 9A, 13B açıldı); kayıpların hiçbiri ikinci çağrıdan değil ([0074](kararlar/netlestirme-ve-sohbet.md#karar-0074)).

Arayüzde İngilizce (`arayuz-ingilizce`, 2026-12-11, Windows): üst çubukta "Belgeler"in yanında EN / TR düğmesi; arayüzün sabit yazıları, sesli modun selamı ve bekleme cümleleri ile konuşma tanımanın dili değişir, seçim tarayıcıda saklanır. Cevabın dili sorunun dilini izler (ürün sahibi); sunucudan gelen metinler çevrilmez. Yalnız web ve ses ucu; doğrulama, arama ve istem değişmedi; soru sorulmadı. Ekran denetimi ürün sahibinde ([arayüz](kararlar/arayuz.md), "Arayüzde İngilizce seçeneği").

Niteleyici sadeleşti (V3, `v3-niteleyici-sade`, PR #275, 2026-12-11, Mac):
- **İstem:** üç ifade çıkarıldı: "niteleyici kaynakta yoksa bulunamadı", "ürün/model/sürüm uyuşmuyorsa o kaynağı kullanma" ve "'bulunamadı' her zaman iyidir".
- **Doğrulama:** tek denetim kaldı. Sorudaki kod cümlenin kaynağında yoksa cevabın üstüne not basılır ve cümle rozetsiz, uyarıyla gösterilir; hakemin gizlediği gizli kalır.
- **Ölçüm** (aynı gün Mac, 110 koşu, main'e karşı; 0,45 $):
  - cevaba ulaşan 78 → 78, QM 26/28 → 28/28, uyarısız yanlış 0, uydurma 0;
  - Under Armour A 0/3 → 3/3 (main'de "bulunamadı").
- **Bedeller:**
  - 14B'de "14 ve 7" main'de 2/2 uyarılı görünüyordu, dalda 1/4;
  - kod denetimi 118 koşuda bir kez çalıştı;
  - 18B'de model doğru cevabı 6/6 yazdı, hakem 6/6 gizledi.
- **Taban:** sonraki ölçümlerin tabanı bu ölçümün dal turu ([0076](kararlar/dogrulama-niteleyici.md#karar-0076)).

Cevabın dayanağı daha okunur (`arayuz-kaynak-okunur`, 2026-12-12, Mac): kaynak etiketi 15 px ve çerçeveli; doğrulanmış cümle yeşil şeritli, uyarılı cümle sarı zeminde ve notu uyarı işaretli, gizlenen cümle eskisi gibi. Yalnız web görünümü; metin, alan ve kural değişmedi ([arayüz](kararlar/arayuz.md), "Cevabın dayanağı daha okunur").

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
- Hakem sağlayıcısı çökerse ya da 4 sn'de cevap vermezse değer gösterilmez (yanlış değil, gizleme; [0061](kararlar/hakem.md#karar-0061)).

12 Aralık Mac turu (2026-12-12, Mac; her iş dondurulmuş tam sette 110 koşu; sayılar tek sınıf dosyasıyla, dondurulmuş puanlamaya göre):
- **Taban, bugünkü main** (`4ac9b0c`, QM/RL başlıklı veri): cevaba ulaşan **84**, QM **28/28**, uydurma 0, uyarısız yanlış 0, uyarılı yanlış 0.
- **Birleştirme şartı düzeltildi:** hakem süre aşımından ya da sağlayıcı hatasından gelen kayıp gerileme sayılmaz; ölçüm bir kez tekrarlanır, tekrarda da düşerse gerileme sayılır.
- **Birleşti:**
  - 3a, koşul bildiren olumsuz biçimler (#285): cevaba ulaşan 80 → 82, QM 28/28.
  - Mac paketi (#287; kural sürümü 36): 82 → 83, QM 28/28.
  - 3b yer değiştirme (#286; tekrar turu): 83 → 84, QM 28/28.
- **Veride kaldı:** QM ve RL bağlam başlıkları (iki tur +3 ve 0, gürültü içinde; ölçülebilir kazanç yok). Kazanç Bold'a özgü; föylere ve sayfasız belgelere yayılım şimdilik yapılmayacak.
- İlk turlardaki iki QM kaybı (4B1, 7B1) hakem süre aşımıydı.
- **Ölçülmedi:** 3a'nın yeni koşul biçimleri sette geçmiyor; Mac paketinin hedef tabloları sette sorulmuyor. İkisinde yalnız "geri gitmedi" bilgisi var.
- **Teşhis, 11A:** RL'nin farklı değeri modele hiç gelmiyor (arama, 14. sıra). QM satırındaki AQL seviyesi farkı netleştirmeye dönmüyor (istem 7. madde). Öneri yazıldı, uygulanmadı.
- **Yapılmayacak:** tablo dışında üçüncü okuma (dal `mac-ucuncu-okuma`).
- **Sorulacak:** 3c (cevap istemi), 3d (kapanmış karar), 11A önerileri.

Ayrıntı: [01](01_aktif_gorev.md), "12 Aralık Mac turu".
