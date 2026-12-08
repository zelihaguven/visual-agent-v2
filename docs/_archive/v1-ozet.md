> Arşiv: `docs/ozet.md`'nin 2026-12-08 hâli, birebir (ICM taşıması). Güncel durum: [../00_durum.md](../00_durum.md).

# Sürüm özeti: V1 (2026-12-06, kapanış)

Ürün sahibi için kısa özet. Ayrıntı ve gerekçeler [kararlar.md](../kararlar/CONTEXT.md)'de, açık işler
[acik-notlar.md](../acik-notlar.md)'de. Belge içeriğinden yalnız değerler yazıldı.

## Uygulama ne yapıyor

- Fabrikanın iç belgelerine (kılavuz, ölçü föyü, kalite el kitabı, Excel, Word, SQL, Markdown) Türkçe ya da
  İngilizce soru sorulur; belge belirtmek gerekmez. Cevap kaynak sayfası ve bölümüyle gelir; belirsizse (iki
  benzer model, iki revizyon) sistem hangisini kastettiğinizi sorar. 399 belge, 8.576 parça.
- Taranmış sayfalar Mac'te okunur, işlenmiş veri Windows'a paketle taşınır ([0015](../kararlar/okuma-ocr.md#karar-0015));
  son paket `va-veri-20261205.zip` (kural PDF/Office 35, sha256 `2768f128…`; Windows'ta okuyucu gerekmez).
  Bulut yalnız veri saklamayan (ZDR) sağlayıcılarla; soru anında buluta yalnız soru ve ilgili parçalar gider.
- Sesli soru ve yazılı cevap, takip soruları, belge grupları, aynı adlı belgelerin ayrılması.

## Neyi güvence ediyor (kural 1, [0042](../kararlar/surec-ve-turlar.md#karar-0042))

- **Güvence:** gösterilen her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer; tutmayan cümle
  gizlenir. Taramadan ya da görselden okunan değer iki okumada aynıdır ("Taramadan okundu" rozeti); değilse
  gizlenir ([0011](../kararlar/okuma-ocr.md#karar-0011), [0035](../kararlar/okuma-ocr.md#karar-0035)); taranmış belge ölçüm setinde (set B) yanlış
  gösterim oranı %2,9 ([0027](../kararlar/olcum.md#karar-0027); o günün okuma kurallarıyla, sonradan yeniden ölçülmedi). Föy kesirleri iki okumada
  uyuşmazsa üçüncü okuma yapılır; ikinci okumayla birebir aynıysa gösterilir.
- **Hakem ([0061](../kararlar/hakem.md#karar-0061)):** ikinci bir model (GPT-6.1 Terra, Azure, ZDR) bütün kaynaklara bakarak değerin,
  cümlenin andığı ve sorunun sorduğu şeyin değeri olduğunu denetler. Hakem cevap vermezse (süre aşımı, hata)
  cümle gösterilmez.
- **Güvence değil:** cümlenin, sorunun kastettiği satırı ya da anlamı seçtiği; hakemin yanılmaması. Rozet
  "değer kaynakta yazıyor ve hakem itiraz etmedi" der, "cevap doğru" demez.
- Emin olunamayan değer gösterilmez: gizli ve "bulunamadı" bu sürümde kabul edilen sonuçlardır.

## Son ölçümler (5–6 Aralık, oturum 3 ve 4)

- **Okuma, 313 değer:** gösterilen 273 (set 1 132, set 2 141; oturum 3'ün yeniden işlemesiyle 262 → 272,
  B2-14-7 anahtar düzeltmesiyle 273). Gizli 15. Yeni okunan 40 değerin 40'ı sayfa görüntüsüyle aynı.
- **B2 (gerçek belgeler, 110 hedef madde):** hedefte doğru 54, gösterilen yanlış 2 (aynı etiketli iki satır;
  okuma doğru, iki değer de sayfada), koruma ihlali 0, gerileme 0.
- **Taban 7 ve 11:** 40/40 ve 40/40.
- **13 arayüz sorusu, üçer koşu:** 8'i üç koşuda da doğru gösterildi; 1mm–2mm sorusu üç koşunun birinde
  (model iki sayfanın alıntısını birleştiriyor); 4'ü gizli. İlk doğrulanmış cümle medyan 2,40 sn; çeviri
  düşmesi 0/39.
- **Doğrulanmış yanlış 0** (39 cevap, taban 80 soru, kapanışın 12 sorusu). Yalnız o koşularda ölçülen sorular
  için söylenir; ölçüm setleri kural 1 açıklarının çoğunu görmez.
- Maliyet: yeniden işleme 0,044 $, cevap seti 0,027 $, kapanış 0,004 $.

## Kapanış testi (2026-12-06, elle 11 soru ve F13448 SL095 sorusu)

Ürün sahibinin isteğiyle Claude sordu. Doğru 6 (numune durumu, AB025 MD 14 3/4, MUSTERI_KODU 19, İngilizce beden aralığı, hafta numarası, "Bu belge
zaten var" uyarısı), gizli 3 (gövde kumaşı, ön ağ, Türkçe beden aralığı), bulunamadı 3 (Challenger Train Pant
bedenleri, SL100 Forearm, F13448 SL095), **yanlış 0**. İngilizce beden aralığı sorusu ilk denemede netleştirme
istedi, ikinci denemede doğru gösterildi; ilk deneme sayılırsa doğru 5. Ayrıntı açık notlarda, "Elle kapanış testi".

## Bilinen kural 1 açıkları (kayıtlı olanların tamamı)

*Anlam (doğrulamanın güvencesi dışında):*
- Şablon satırı: cümle önekli etiketi adıyla anıp yine de "beden aralığı" derse geçer: "Beden aralığı (Chart
  Size Range) XS-5XL'dir." ölçümde gösterildi (#2375). Kural E öbür biçimleri gizliyor ([0032](../kararlar/dogrulama.md#karar-0032)).
- Notu okunmayan 4 fark tablosu ([0029](../kararlar/parcalama-ve-donusturme.md#karar-0029)): fark değeri ölçü diye gösterilebilir; bugün
  bu satırların kesirleri çoğunlukla belirsiz işaretli olduğu için gizli.
- RL Level 4 "%100": s.18'in kapsama cümlesi seçilirse "%100" doğrulanmış gösterilir (doğrusu %95, s.25);
  testte xfail.
- RL Level 4 "en az %95" (günlük 2727): VQA Master'ın yenileme koşulu (s.19) asgari performans diye
  gösterildi (doğrusu ≥97%, s.28).
- FastReact "250 karakter" (günlük 2564): "Tedarikçi adı en fazla kaç karakter olabilir?" sorusuna alan
  boyutunun genel üst sınırı ("her alan için maksimum 250 karakter") doğrulanmış gösterildi (doğrusu 15).
- Bold 56mm: model s.6'dan "2 iğne arası mesafe 14 ve 7" diyor; yalnız OCR işareti gizliyor (testte xfail).
  Günlük 2867, 2962, 3035 ve 3135 (son üçü hakem pilotu ölçümleri; 3035'te tek soruluk hakem geçirdi,
  3135'te iki soruluk hakem 2,5 sn'de süre aşımına düştü): aynı soruda
  başka satırın dört ayarı (8mm → 9mm, 10mm → 11mm, 12mm → 13mm, 14mm → 15mm) gösterildi; doğrusu 10mm → 11mm.
- Bold "48mm" (günlük 2965): "SS25–FW26'da Bold Essential kadın ürünlerinde tek şerit kaç mm?" sorusuna
  çocuk bloğunun değeri ("Bold Essential için değer 48mm'dir.") gösterildi.

*Doğrulayıcı (değer kaynakta var, bağı ya da birimi yanlış geçebilir; günlükte gösterilmiş cümle 0):*
- "…" ile birleştirilmiş alıntı tek hücre okunuyor: RL s.141'de "Pull test requirement is 21 mm" geçer
  ([0052](../kararlar/dogrulama.md#karar-0052)). 0052'nin öbür üç açığı: hücre içi satır sonu, başka satırın aynı ilk
  hücresi, birimli başlıklı hücreye satır adının birimi.
- Düz metin satırında etiketin birimi bütün sayılara gidiyor ("Tork (Nm): 25, hız 1500 devir" → "1500 Nm");
  harfle başlayan kod ("M8") ilk hücrede satır adı sanılıyor.
- Beden açığı 3: "Bel 40 ve 42" (iki bedenin değeri biri öbürünün etiketine eşit) bedensiz geçiyor
  ([0046](../kararlar/dogrulama.md#karar-0046), xfail).
- Bitişik kesir: kaynakta "1¼" yazarken "11" doğrulanıyor (veride 0; xfail). Boşluklu karma kesirde ("14 3/4")
  tam kısım tek başına doğrulanıyor (gösterilen 0).
- Kesik alıntı: ham uzunluk kapısı boşlukla aşılabiliyor; kuyrukta "thirteen"–"nineteen", "milyon" gibi
  listede olmayan sayı sözcükleri denetlenmiyor.

*Sayısız ya da biçim:*
- Para birimi "$" okuyucu parçasında siliniyor (sayı doğru; [0048](../kararlar/parcalama-ve-donusturme.md#karar-0048)).
- Bold s.11: birincil okuma kaynaktaki sözcükleri "düzeltiyor" ("applicated" → "applied"); sayı yok. Lacoste
  s.5'te "Hosiery" "Hosiety" okundu.
- Seste boşlukla gruplanmış binlik ("1 500") "bir beş yüz" okunuyor (yüklü belgelerde bu yazım 0).
- Aralık tiresi ("–") parçada boşluksuz "-" (Lacoste); rakam aynı, eksi gibi okunabilir.
- Kural 8: tablo satırlarının %23,8'i sütun adı taşımıyor; Lacoste satırlarının çoğu test adını taşımıyor.

## Kararlar (çalışma kuralları [0039](../kararlar/olcum.md#karar-0039), denetim kararları [0042](../kararlar/surec-ve-turlar.md#karar-0042))

- Yeni doğrulama kuralı ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (bir giren bir çıkar).
- Oturum başına en çok bir yeniden işleme; kural değişiklikleri önce önbellekten ölçülür.
- Ölçüm üç sette: okuma (B2 + 313; her kural değişikliğinde, ücretsiz), cevap (taban 7 ve 11 + 13 arayüz sorusu;
  oturumda bir kez), kapanış (elle 11 soru; sürüm sonunda; V1'de F13448 SL095 sorusu eklendi). Koşulmayan öbür setler 4 Aralık'ta silindi ([0043](../kararlar/olcum.md#karar-0043)).
- Depo herkese açık kalır; gerçek belgeler, okuma önbelleği ve gizli setler repoya girmez.
- K4 kapandı (iki başlık yolu kalktı, iki yol gerekçesiyle kaldı); K3 kapandı (üç denemede tutmadı, geri
  alındı, [0040](../kararlar/surec-ve-turlar.md#karar-0040); 4 Aralık'ta "yapılmayacak" diye kapandı). K2 kapandı (2026-12-04,
  [0041](../kararlar/dogrulama.md#karar-0041)): bağ denetimleri tek "hücre bağı" denetimi; günlükteki 370 cevapta davranış farkı 0.
- 56mm riski K2 ile kapanmadı: modelin hatası bağ değil anlam hatası (dil farkı); alıntı birebir, sayılar alıntıda.
- **4 Aralık denetimi ([0042](../kararlar/surec-ve-turlar.md#karar-0042)):** kural 1'in yeni metni ve kural 8 (bağlamı sistem
  getirir) CLAUDE.md'de. OCR işaretinin kapsamı gevşetilmez (0054 denemesi geri alındı); Kural B ve başlık yoluna dokunulmaz; Marker elendi
  (doğruluk kaybı); LLM hakem yok (V2 listesi; 2026-12-08'de değişti, [0061](../kararlar/hakem.md#karar-0061)); kapsam dışı sorulara özel yanıt yok (ekibin işi). Eski pilotun
  kopyası (`v1/`, 572 dosya) ve `main`'e birleşmiş uzak dallar silindi.
- **Tur 3 kapanışı ([0044](../kararlar/surec-ve-turlar.md#karar-0044)):** kopya mantık PR'ı birleştirilmedi (rapor ile dal tutmadı, satır azaltmıyor); kalan iki iş yapılmayacak. Karma kesirde sıkılaştırma yok (yalnız tam kısmı söyleyen gösterilmiş cümle 0; bilinen açık). Çeviri yarışında hedef dil anahtarı taşımayan cevabın kazanabilmesi tur 4'te kapandı.
- **Tur 5, alıntı denetimi ([0045](../kararlar/dogrulama.md#karar-0045)):** alıntı, baştaki ondalık ayraç, boşluklu eksi ya da kesir çizgisiyle bağlı sayının ortasından başlayamaz; kesik alıntı kuyruğunda onlar, yüz, bin de sayı sözcüğüdür. Günlük tekrarında değişen cümle 0. Canlı ölçüm (13 soru birer kez, main): çeviri düşmesi 0, doğrulanmış yanlış 0.
- **Tur 5, beden tablosu ([0046](../kararlar/dogrulama.md#karar-0046)):** birimli ya da işaretli beden hücresi ("38: 72,0 cm", "S: ±0,5") bedeni söylenmeden gösterilmez; değer cümlede birimsiz söylense de. Günlük tekrarında değişen cümle 0; gerçek belgelerde böyle hücre 0. "İki bedenin değeri, biri öbürünün etiketine eşit" açığı kapanmadı (açık notlar).
- **Taranmış sayfanın çizim çözünürlüğü ([0047](../kararlar/okuma-ocr.md#karar-0047)):** en büyük görüntüsü 70 dpi'dan düşük sayfa 300 dpi'da çizilir, üstte 600 sınırı. Lacoste'un 23 sayfası ve Bold s.28 hiç parça üretmiyordu (0,3–1,3 dpi), Bold s.14/16 25 dpi'daydı (okunamayan 49 değerin 11'i). Kural sürümü PDF/Office 34; etkisi yeniden işlemeden sonra ölçülür.
- **Para birimi "$" ([0048](../kararlar/parcalama-ve-donusturme.md#karar-0048)):** okuyucu parçasında "$" silinmeye devam ediyor (sayı doğru, para birimi görünmez). Gösterme denemesi iki kural 1 açığı yüzünden geri alındı; açıklar koruma testi.
- **Form XObject içindeki görselin kutusu ([0049](../kararlar/okuma-ocr.md#karar-0049)):** görselin kutusu formun matrisiyle sayfaya taşınır; QM s.27'de okuyucu görsel yerine altbilgiyi okuyordu. Kural sürümü PDF/Office 35; yeniden işlemede 1 kırpıntı yeniden okunur (ekip onayı).
- **Form satırlarında etiket (kural 8, [0050](../kararlar/parcalama-ve-donusturme.md#karar-0050)):** föylerin kapak formu gibi tablolarda "etiket: değer" eşlemesi denendi (203 satır, ölçüm aynı); doğrulayıcı satırın ilk hücresindeki birimi bütün satıra saydığı için yanlış birim doğrulanmış gösterilebiliyordu. Geri alındı; açıklar koruma testi. Satırlar okunduğu gibi kalıyor.
- **Okuma setinin anahtarı ([0051](../kararlar/olcum.md#karar-0051)):** 13 maddede anahtar okunan değerden başka yazıyordu (değer aynı); 11 madde kaynaktaki yazıma çevrildi, 2 madde için puanlayıcı parçadaki notu da düşürüyor. 313 değerde gösterilen 249 → 262; yeni taban bu ölçüm.
- **Satırın ilk hücresindeki birim (kural 1, [0052](../kararlar/dogrulama.md#karar-0052)):** ilk hücrenin birimi satırın bütün değerlerine artık yalnız ilk hücre rakamsız bir satır adıysa (devrik tablo, "Tork (Nm)") sayılıyor; "Torque: 25 (Nm) | Speed: 1500" satırında "1500 Nm" düz alıntıyla geçmiyor; "…" ile birleştirilmiş alıntıda ve üç başka yolda ana daldaki gibi geçiyor (ikinci inceleme). Günlük tekrarında gösterilen 360 / 360, yeni gizlenen 0, açılan 0; indekste değişen satır 1.
- **Tek düzeltme turu ([0053](../kararlar/surec-ve-turlar.md#karar-0053)):** yalnız değişikliğin açtığı açıklar için; incelemenin bulduğu, ana dalda da olan açıklar açık notlara yazılır, geri almaya gerekçe olmaz. Değişiklik ana daldaki bir açığın görülme yolunu genişletiyorsa açığı değişiklik açmış sayılır (onay 2026-12-08).
- **Belirsiz işaret hücre düzeyinde (kural 1, [0054](../kararlar/dogrulama.md#karar-0054)): geri alındı.** Komşu sayısal hücrenin (ör. tolerans) işaretini muaf tutan değişiklik ölçümde temizdi (F3–F5 açıldı, görüntüyle yanlış açılan 0) ama iki incelemede kural 1 açığı verdi; kod geri alındı, incelemelerin girdileri 45 koruma testi. F3–F7 gizli kalıyor. Doğrulayıcı düzeyinde üç deneme tutmadı, bu yol kapandı; sonraki yol okuma tarafında (işaretin parçada hücreye bağlanması, form satırlarıyla aynı yeniden işlemede, Mac).
- **Karma kesir tek değer ([0056](../kararlar/dogrulama.md#karar-0056)): geri alındı.** "24 1/2"yi tek sayı okumak 2718 türü yanlış gizlemeyi açıyordu (tekrarda 3 cümle, yeni gizlenen 0) ama iki incelemede kural 1 açığı verdi; kod geri alındı, girdiler koruma testi, hedefler xfail.
- **Alıntı sınırı ([0055](../kararlar/cevap-modeli.md#karar-0055)):** cevap isteminde ve şemada tablo satırı alıntısı 600 karaktere kadar uzar (düz metin 150 kalır); 150'de kesilen alıntı değerin hücresine varmıyordu. 33 soruda F13, F15, R3 açıldı (3/3), yanlış gösterilen 0; F8 netleştirmeye döndü, izleniyor. Kesik alıntı hoşgörüsü yalnız 135–150 karakterde ve hücreli alıntıda şema sınırına 15 kala açık; 150'yi aşan düz metin alıntısının bozuk sonu reddedilir. İstem cümlesi tek kural (düz metinde en kısa parça, tablo satırında değerin hücresine kadar); onar koşuluk seçim ölçümünde tur 1 cümlesinden iyi (doğru gösterilen 28'e 25, yanlış 0). RL4 (AQL satırı) bu istemle 10 koşunun 4'ünde gösteriliyor (ana dalda gösteriliyordu; model "Lot Size" hücresini alıntıya almıyor, lot aralığı dayanaksız kalıp gizleniyor), izleniyor.
- **Hakem ölçümü 1 ([0057](../kararlar/hakem.md#karar-0057)):** Gemma, Claude Haiku 5.5 ve GPT-6.1 Terra 167 kayıtlık sette ölçüldü; 26 Kasım ölçütlerini tutan yok (Haiku gerçek anlam hatalarının 5/7'sini yakalıyor ama doğru cümlelerin %15'ini veto ediyor; Terra 2/7, %2,1; Gemma 0/7). "LLM hakem yok" sürüyor.
- **Hakem ölçümü 2 ve pilot ([0058](../kararlar/hakem.md#karar-0058)): kabul tuttu, kod ölçüm 3'e kadar birleştirilmez.** Bütün kaynaklar verilince GPT-6.1 Terra yanlış veto vermedi (0/140) ve kendi içinde yanlış dört gerçek cümleyi yakaladı; "doğru cümle, yanlış soru" türünü (56mm dört ayar, şablon satırı, 250 karakter) yakalamıyor. Ayarın arkasındaki pilot (varsayılan kapalı, 2 sn sınır) uygulama yolundan ölçüldü: 33 çağrıda veto 0, süre aşımı 1, rozet medyanı 1,05 sn uzadı; hakem açıkken 56mm cümlesi yine gösterildi (yanlış gösterilen kapalıda 2, açıkta 1; ölçüt "kapalıdan fazla değil" olarak düzeltildi ve tuttu). Kod `hakem-pilot` dalında duruyor.
- **Hakem ölçümü 3 ([0059](../kararlar/hakem.md#karar-0059)): iki soruluk istem kabul edildi.** İkinci soru ("cümle, sorunun andığı şeyin değerini mi söylüyor?") ile Terra gerçek pozitiflerin 9/10'unu yakaladı (56mm dört ayar, şablon satırı, 48mm dahil; kaçan 250 karakter), yanlış veto 2/140 (iki tartışmalı veto ayrı), p95 2,01 sn. Hakemin süre sınırı 2,5 sn oldu.
- **Hakem pilotu 2 ([0060](../kararlar/hakem.md#karar-0060)): kabul ölçütleri tuttu; ayar varsayılan kapalı, açma kararı ürün sahibinde.** İki soruluk istem ve 2,5 sn sınırla uygulama yolundan 36 hakem çağrısı: veto 0, süre aşımı 1. O tek süre aşımı 56mm cümlesine denk geldi ve cümle gösterildi (günlük 3135); hakem canlıda henüz bir yanlışı durdurmadı.
- **Hakem açıldı ([0061](../kararlar/hakem.md#karar-0061)).** Varsayılan `openai/gpt-6.1-terra` (Azure, ZDR); süre aşımı (2,5 sn) ve hatada cümle gizlenir. 13 arayüz sorusu üçer kez: yanlış gösterilen 0, doğru gösterilen 8 soru, veto 1 (56mm dört ayar, günlük 3174; doğru veto), süre aşımı 0. Yan etkiler: hakem sağlayıcısı çökerse değer gösterilmez; cevap seti ölçümlerinin önbelleği hakem çağrılarını içermiyor.
- **Hakemli cevap seti ve Kural E ([0062](../kararlar/olcum.md#karar-0062)).** Cevap seti hakemli ölçülür; hakem cevabı önbelleğe girer, çevrimdışı koşuda eksikse açık hata. Taban 7 ve 11'in yenilenmesi Mac'te yapılacak (Windows'ta çalışma klasörü yok). Kural E ölçümü: hakem 7 vakanın 6'sını yakaladı (kaçan 2598), gerçek yanlış veto 0; Kural E çıkarılamaz.

## V2 listesi (öncelik sırasıyla)

| # | Madde | Neden ertelendi |
|---|---|---|
| 1 | Anlam denetimi: 2727, 2867 ve RL Level vakaları; güçlü modelle hakem ölçümü | İlk sürümde doğrulama yalnız kodla; hiç ölçülmedi ([0042](../kararlar/surec-ve-turlar.md#karar-0042)) |
| 2 | Kural 8'in kalanı: form satırlarında "etiket: değer" ve satırlara sütun adı; önce doğrulayıcının açıkları | İki denemede kural 1 açığı; ürün sahibi kararıyla bu sürümde denenmez ([0050](../kararlar/parcalama-ve-donusturme.md#karar-0050)) |
| 3 | Para birimi "$"ın okuyucu parçasında kalması | Doğrulayıcı değişikliği ister; bu sürümde açık ([0048](../kararlar/parcalama-ve-donusturme.md#karar-0048)) |
| 4 | Beden açığı 3 ("Bel 40 ve 42") | Denenen kural aynı yapıdaki doğru cümleyi de gizledi ([0046](../kararlar/dogrulama.md#karar-0046)) |
| 5 | "…" ile birleştirilmiş alıntı ve 0052'nin öbür üç açığı | Ana dalda da var; ayrı iş ([0052](../kararlar/dogrulama.md#karar-0052), [0053](../kararlar/surec-ve-turlar.md#karar-0053)) |
| 6 | Bold s.11 sözcük düzeltmeleri | Okuyucu istemi değişikliği ister (ekip onayı) |
| 7 | Şablon satırını adıyla anan cümle (#2375) ve notu okunmayan fark tabloları (0029) | Şablon: kök neden sıralamada, denenen düzeltme netleştirmeye yol açtı ([0032](../kararlar/dogrulama.md#karar-0032)); fark tablosu: okuyucu notlu alt satırı okumuyor ([0029](../kararlar/parcalama-ve-donusturme.md#karar-0029)) |
| 8 | Okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak (kalite el kitabı s.25) | Ana okumanın yapısını değiştirir; ayrı tasarım ve ölçüm ister |
| 9 | Grafik ve şekil içeriği okuma (değer–etiket bağı) | Ayrı tasarım; bugün şekil metni düz metin |
| 10 | Sesli modda gerçek konuşmacı, gürültü, söz kesme | Gerçek kullanım olmadan ölçülemez |
| 11 | Görsel gösterme (cevapta şekil) | İlk sürüm kapsamı yalnız yazılı cevap |
| 12 | Belge sürüm yönetimi | Ayrı tasarım; gerçek kullanımda görülürse |
| 13 | Okuma önbelleğinin sınırlanması | Disk büyümesi küçük; canlı belge sayısıyla bakılacak |
| 14 | Qwen3-VL için yedek ZDR okuyucu | Devre açılmadı; seçenekler açık notlarda |

## Ekibe devredilenler ([0036](../kararlar/altyapi.md#karar-0036))

- Sunucu ve dağıtım; giriş, departman bazlı yetki.
- Tablet: dokunma, ekran boyutu, Safari.
- Hakem sağlayıcısı çökerse sistem değer göstermez, yalnız kaynak; acil durumda `VA_JUDGE_MODEL` boş verilir
  ([0061](../kararlar/hakem.md#karar-0061)).
- Windows ve sunucuda okuma hızı (PaddleOCR işlemcide sayfa başına dakikalar) ve okuyucuya verilen görüntüyü
  küçültme denemesi ([0024](../kararlar/okuma-ocr.md#karar-0024)); bugün taramalar Mac'te okunup paketle taşınıyor.
- Kapsam dışı sorulara özel yanıt ([0042](../kararlar/surec-ve-turlar.md#karar-0042)).
