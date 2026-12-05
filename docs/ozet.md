# Durum özeti (2026-12-04, denetimden sonra)

Ürün sahibi için iki sayfalık özet. Ayrıntı ve gerekçeler [kararlar.md](kararlar.md)'de, açık işler
[acik-notlar.md](acik-notlar.md)'de. Belge içeriğinden yalnız değerler yazıldı.

## Uygulama bugün ne yapıyor

- Fabrikanın iç belgelerine (kılavuz, ölçü föyü, kalite el kitabı, Excel, Word, SQL, Markdown) Türkçe ya da
  İngilizce soru sorulur; belge belirtmek gerekmez. Cevap kaynak sayfası ve bölümüyle gelir; belirsizse (iki
  benzer model, iki revizyon) sistem hangisini kastettiğinizi sorar. 399 belge, 8.576 parça.
- **Gösterilen her değer kaynağında birebir yazar ve kaynağıyla gösterilir (kural 1,
  [0042](kararlar.md#karar-0042)):** cevaptaki her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir
  aranır; tutmayan cümle gizlenir. Taranmış ya da görsel içerikten okunan değer iki bağımsız okumada uyuşmazsa
  gizlenir; uyuşursa "Taramadan okundu" rozetiyle gösterilir ([0011](kararlar.md#karar-0011),
  [0035](kararlar.md#karar-0035)); taranmış belgede ölçülen yanlış gösterim oranı %2,9
  ([0027](kararlar.md#karar-0027)). **Güvence olmayan:** cümlenin, sorunun kastettiği satırı ya da anlamı
  seçtiği. Rozet "değer kaynakta yazıyor" der, "cevap doğru" demez (aşağıda "Bilinen kural 1 riskleri"). Ölçü föylerinde kesir iki okumada uyuşmazsa üçüncü bir okuma yapılır; ikinci okumayla birebir aynıysa
  gösterilir, değilse gizli kalır.
- Taranmış sayfalar Mac'te okunur, işlenmiş veri Windows'a paketle taşınır ([0015](kararlar.md#karar-0015));
  son paket `va-veri-20261204b.zip` (kural 33; kod 35 ile geçersiz, yeni paket bekleniyor). Bulut yalnız veri saklamayan (ZDR) sağlayıcılarla; soru anında buluta
  yalnız soru ve ilgili parçalar gider.
- Sesli soru ve cevap, takip soruları, belge grupları, aynı adlı belgelerin ayrılması.

## 2 Aralık'tan beri ne değişti

- **K3 ve K4 turu (4 Aralık gecesi, #207, [0040](kararlar.md#karar-0040)):** kural eklemeyen, eksilten tur. Tablo
  başlığını bulan iki eski yol kalktı (önceki sayfadan öğrenilen başlık, sayı dizisi başlığı); iki yol kaldı,
  kaldırılınca başlıklar kayboluyor ve B2 geriliyordu. K3 (onaylı başlığın belirsiz işaretini satırlardan
  kaldırmak) üç denemede tutmadı ve geri alındı: inceleme üç denemede yanlış değeri doğrulanmış gösterebilecek
  dört açık buldu ("1 1/2" / "11/2", "10mA" / "10MA", "(MA)" / "(mA)", karşılaştırılmayan rakamsız başlık).
  Okuma kodu 36 satır kısaldı; ölçümler tabanla aynı. Kural sürümü PDF ve Office 33, görsel 24.
- **Okuma (#193–#196):** tablo ızgarası ve çok katlı başlıklar sütun hizasıyla kuruluyor; föy tablolarında
  belirsiz işaret satır yerine hücre düzeyinde; başlıkta işaret çelişkisi varsa tablo başlıksız kalıyor; kesirli
  hücrede okuyucu ile ikinci okuma uyuşmazsa üçüncü okuma (Gemma) yapılıyor, ikinci okumayla birebir aynıysa
  değer gösteriliyor. Ayrıca #197–#200: sadeleştirme, çeviri düşmesinin
  nedeni soru günlüğüne yazılıyor, notlar.
- **Üçüncü okumanın denetimi:** değiştirdiği 738 hücrenin hepsi sayfa görüntüsüyle tek tek karşılaştırıldı;
  738'i doğru, yanlış 0 ([0038](kararlar.md#karar-0038)).
- **Kural E (#201):** önekli bir etiketin değeri (ölçü şablonunun beden aralığı) öneksiz etiketin değeri (ürünün
  beden aralığı) diye sunulamaz; öneksiz satır artık belgenin bütün tabloları arasında aranıyor. Nedeni bir
  **kural 1 ihlaliydi:** 3 Aralık Mac turunda (Windows'tan gelen 13 soruluk set) çeviri düştü ve şablon aralığı
  "XS-5XL" ürünün beden aralığı diye kısmen doğrulanmış rozetle gösterildi.
- **Doğrulama (4 Aralık, Windows):** aynı cümle aynı belgenin iki parçasında geçiyorsa ve model ikisini de
  alıntıladıysa cümle gizlenmiyor (her parçayla tek başına doğrulanır). Günlük tekrarında gizlenen 48 → 45
  (doğru 35 → 32, yanlış 13 → 13). **Kesir düzeltmesi geri alındı:** kaynakta "1¼" yazarken "11" hâlâ
  doğrulanmış çıkıyor (veride bitişik kesir yok); düzeltme iki incelemede kural 1 açığı verdi. Tolerans
  denetimi silinmedi: inceleme, silinince iki yanlış cümlenin açıldığını gösterdi (kararlar, "Bitişik kesir
  düzeltmesi geri alındı…"). Bilinen açıklar testte "geçmemeli" diye işaretli.
- **Çeviri süre sınırı (#202):** 1,5 → 2,5 sn. O turda çevirinin düşmesi büyük ölçüde sağlayıcı kesintisiydi.
- **Çeviri yarışı (2026-12-04):** sorgu çevirisi iki ZDR sağlayıcıda aynı anda başlar, ilk cevap alınır. 13 soru × 4 koşuda çeviri düşmesi 4 → 0; ilk cümle süresi kısalmadı (ölçüm gürültüsü içinde, +0,4 sn); kesintideki yararı ölçülemedi (kararlar, "BM25 sorgusu belge diline çevrilir").
- **Hücre atlayan alıntı (#203):** model bir tablo satırından aradaki hücreleri atlayarak alıntı yaparsa, her
  parça aynı satırın tek bir hücresiyse kabul ediliyor (kalite el kitabındaki 315 artık gösteriliyor).
- **Soru günlüğü (4 Aralık, Windows):** teşhis kaydına aramanın kapsamı, kodla daraltma ve her kaynağın parça
  metninin özeti yazılıyor; yeniden işlemeden sonra eski kayıtların hangi metinle alındığı ayırt edilebilir.
- **Ölçüm araçları ve kurallar (#204, #205):** 313 değer tek komutla puanlanıyor (`evals/okuma_puan.py`);
  notlar ve kararlar güncel.
- **İnceleme:** her yeni kod birleştirmeden önce incelendi. Kural 1 açıkları bulundu ve hepsi kapandı: #193–#196'da
  5, #201'de 2, #203'te 3.

## Ölçülen sonuçlar

- **B2 seti (gerçek belgeler, 110 hedef madde):** hedefte doğru 34 → 54, gizli 9 → 5; koruma ihlali 0.
  Araç 2 madde "yanlış" ve 1 gerileme sayıyor: hepsi aynı etiketli iki satır, okuma doğru, iki değer de sayfada.
- **313 değer (yeni puanlayıcı, gösterilen / gizli / okunamayan):** set 1 124 / 10 / 16; set 2 125 / 5 / 33.
  29 Kasım verisine göre 31 değer açıldı, 1 değer kayboldu. Araç etiket bağını ölçmez (o B2'de); bu sayılar 2
  Aralık özetindeki elle puanlamayla (104 / 30 / 9 / 7 …) aynı ölçek değildir.
- **Cevap seti (bugün, #201–#203 ile ilk canlı koşu, her soru bir kez):** doğrulanmış yanlış **0**.
  - Taban 7: 39/40; geçmeyen tek soru cevap servisinin hatası (kural değil). Taban 11: 40/40. Maliyet 0,014 $.
  - Arayüz seti (2 Aralık'ta yazılan 13 soru): 9'u doğru değerle gösterildi (≥97%, 85%-90%, 315, %10, 1mm-2mm,
    12, Apr 9th 2025, color migration ve cross-grain; 3 doğrulandı, 5 kısmen doğrulandı, birinde ikinci cümle
    gizli); 3'ü gizli, 1'i "bulunamadı". 2 Aralık'a göre 6 açıldı, 1 kapandı (56mm ayarı: önce dört ayar
    listeleniyordu, bugün bulunamadı). Maliyet 0,004 $.
- **4 Aralık gecesi, yeniden işlemeden sonra:** B2 ve 313 değer aynı; taban 7 40/40, taban 11 40/40; 13 arayüz
  sorusu aynı değerler (9 doğru gösterildi, 3 gizli, 1 bulunamadı); doğrulanmış yanlış **0**; bulut isteği 0
  (yeniden işleme), cevaplar 0,004 $.
- **5 Aralık, oturum 3, tek yeniden işlemeden sonra:**
  - Taranmış sayfalar okundu: Lacoste'un 23, Bold'un 3 sayfası ve QM s.27 görseli (parça 8.261 → 8.576). Yeni okunan 40 değerin 40'ı sayfa görüntüsüyle aynı.
  - Okuma: 313 değerde gösterilen 262 → 272. B2 aynı.
  - Cevap: taban 7 40/40, taban 11 40/40. 13 arayüz sorusu üçer koşu: 8'i üç koşuda da doğru gösterildi. 1mm–2mm sorusu üç koşunun birinde gösterildi (model iki sayfanın alıntısını birleştiriyor). 4'ü gizli.
  - Doğrulanmış yanlış **0**. İlk doğrulanmış cümle medyan 2,40 sn. Toplam 0,07 $.
- **Bilinen kural 1 riskleri (anlam hatası; doğrulama yakalamaz, kural 1'in güvencesi dışında):**
  - 56mm ayarı sorusunda model 3 Aralık turunda iki koşuda da yanlış değeri ("14 ve 7") söyledi; cümle yalnız o
    değerler OCR'da belirsiz işaretli olduğu için gizlendi. Okuma kesin olsaydı gösterilirdi (açık notlar,
    "Sıradaki tur").
  - RL Level 4 "%100": "Level 4 bir fabrikada final muayenenin yüzde kaçını VQA onaylar?" sorusunda (doğrusu %95,
    s.25) model s.18'in kapsama cümlesini seçerse "%100" doğrulanmış gösterilir; 1 Aralık'ta Windows'ta görüldü,
    4 Aralık denetiminde bugünkü kodla çevrimdışı yeniden üretildi (açık notlar, "Cevap ve doğrulama").
  - RL Level 4 "en az %95" (kayıt 2727, 4 Aralık canlı ölçüm, reddedilen komşu satır dalı): "Level 4 bir fabrikada
    VQA performansı en az ne olmalı?" sorusuna (doğrusu ≥97%, s.28) model VQA Master'ın otomatik yenileme koşulunu
    (s.19, "≥ 95%") da cevap diye verdi; ikisi de doğrulanmış gösterildi. O parça bugünkü kodda da kaynaklara
    giriyor; aynı gün 6 koşuda görülmedi.
- **"Doğrulanmış yanlış 0"** yukarıda yalnız o koşuda ölçülen sorular için söylenir; ölçüm setleri kural 1
  açıklarının çoğunu görmez ([0042](kararlar.md#karar-0042)).

## Kararlar (çalışma kuralları [0039](kararlar.md#karar-0039), denetim kararları [0042](kararlar.md#karar-0042))

- Yeni doğrulama kuralı ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (bir giren bir çıkar).
- Oturum başına en çok bir yeniden işleme; kural değişiklikleri önce önbellekten ölçülür.
- Ölçüm üç sette: okuma (B2 + 313; her kural değişikliğinde, ücretsiz), cevap (taban 7 ve 11 + 13 arayüz sorusu;
  oturumda bir kez), kapanış (elle 11 soru; sürüm sonunda). Koşulmayan öbür setler 4 Aralık'ta silindi ([0043](kararlar.md#karar-0043)).
- Depo herkese açık kalır; gerçek belgeler, okuma önbelleği ve gizli setler repoya girmez.
- K4 kapandı (iki başlık yolu kalktı, iki yol gerekçesiyle kaldı); K3 kapandı (üç denemede tutmadı, geri
  alındı, [0040](kararlar.md#karar-0040); 4 Aralık'ta "yapılmayacak" diye kapandı). K2 kapandı (2026-12-04,
  [0041](kararlar.md#karar-0041)): bağ denetimleri tek "hücre bağı" denetimi; günlükteki 370 cevapta davranış farkı 0.
- 56mm riski K2 ile kapanmadı: modelin hatası bağ değil anlam hatası (dil farkı); alıntı birebir, sayılar alıntıda.
- **4 Aralık denetimi ([0042](kararlar.md#karar-0042)):** kural 1'in yeni metni ve kural 8 (bağlamı sistem
  getirir) CLAUDE.md'de. OCR işaretinin kapsamı gevşetilmez; Kural B ve başlık yoluna dokunulmaz; Marker elendi
  (doğruluk kaybı); LLM hakem yok (V2 listesi); kapsam dışı sorulara özel yanıt yok (ekibin işi). Eski pilotun
  kopyası (`v1/`, 572 dosya) ve `main`'e birleşmiş uzak dallar silindi.
- **Tur 3 kapanışı ([0044](kararlar.md#karar-0044)):** kopya mantık PR'ı birleştirilmedi (rapor ile dal tutmadı, satır azaltmıyor); kalan iki iş yapılmayacak. Karma kesirde sıkılaştırma yok (yalnız tam kısmı söyleyen gösterilmiş cümle 0; bilinen açık). Çeviri yarışında hedef dil anahtarı taşımayan cevabın kazanabilmesi tur 4'te kapandı.
- **Tur 5, alıntı denetimi ([0045](kararlar.md#karar-0045)):** alıntı, baştaki ondalık ayraç, boşluklu eksi ya da kesir çizgisiyle bağlı sayının ortasından başlayamaz; kesik alıntı kuyruğunda onlar, yüz, bin de sayı sözcüğüdür. Günlük tekrarında değişen cümle 0. Canlı ölçüm (13 soru birer kez, main): çeviri düşmesi 0, doğrulanmış yanlış 0.
- **Tur 5, beden tablosu ([0046](kararlar.md#karar-0046)):** birimli ya da işaretli beden hücresi ("38: 72,0 cm", "S: ±0,5") bedeni söylenmeden gösterilmez; değer cümlede birimsiz söylense de. Günlük tekrarında değişen cümle 0; gerçek belgelerde böyle hücre 0. "İki bedenin değeri, biri öbürünün etiketine eşit" açığı kapanmadı (açık notlar).
- **Taranmış sayfanın çizim çözünürlüğü ([0047](kararlar.md#karar-0047)):** en büyük görüntüsü 70 dpi'dan düşük sayfa 300 dpi'da çizilir, üstte 600 sınırı. Lacoste'un 23 sayfası ve Bold s.28 hiç parça üretmiyordu (0,3–1,3 dpi), Bold s.14/16 25 dpi'daydı (okunamayan 49 değerin 11'i). Kural sürümü PDF/Office 34; etkisi yeniden işlemeden sonra ölçülür.
- **Para birimi "$" ([0048](kararlar.md#karar-0048)):** okuyucu parçasında "$" silinmeye devam ediyor (sayı doğru, para birimi görünmez). Gösterme denemesi iki kural 1 açığı yüzünden geri alındı; açıklar koruma testi.
- **Form XObject içindeki görselin kutusu ([0049](kararlar.md#karar-0049)):** görselin kutusu formun matrisiyle sayfaya taşınır; QM s.27'de okuyucu görsel yerine altbilgiyi okuyordu. Kural sürümü PDF/Office 35; yeniden işlemede 1 kırpıntı yeniden okunur (ekip onayı).
- **Form satırlarında etiket (kural 8, [0050](kararlar.md#karar-0050)):** föylerin kapak formu gibi tablolarda "etiket: değer" eşlemesi denendi (203 satır, ölçüm aynı); doğrulayıcı satırın ilk hücresindeki birimi bütün satıra saydığı için yanlış birim doğrulanmış gösterilebiliyordu. Geri alındı; açıklar koruma testi. Satırlar okunduğu gibi kalıyor.
- **Okuma setinin anahtarı ([0051](kararlar.md#karar-0051)):** 13 maddede anahtar okunan değerden başka yazıyordu (değer aynı); 11 madde kaynaktaki yazıma çevrildi, 2 madde için puanlayıcı parçadaki notu da düşürüyor. 313 değerde gösterilen 249 → 262; yeni taban bu ölçüm.
- **Satırın ilk hücresindeki birim (kural 1, [0052](kararlar.md#karar-0052)):** ilk hücrenin birimi satırın bütün değerlerine artık yalnız ilk hücre rakamsız bir satır adıysa (devrik tablo, "Tork (Nm)") sayılıyor; "Torque: 25 (Nm) | Speed: 1500" satırında "1500 Nm" düz alıntıyla geçmiyor; "…" ile birleştirilmiş alıntıda ve üç başka yolda ana daldaki gibi geçiyor (ikinci inceleme). Günlük tekrarında gösterilen 360 / 360, yeni gizlenen 0, açılan 0; indekste değişen satır 1.

## Karar bekleyen

- Katlı başlıkta Kural B'nin parçalı adı tanıması ve başlık satırındaki belirsiz işaretin tabloya yayılması
  (kalite el kitabı s.76, 6. soru) 4 Aralık'ta kapandı: ikisine de dokunulmaz
  ([0042](kararlar.md#karar-0042)).

## V2 listesi (ertelendi)

| Madde | Neden ertelendi |
|---|---|
| Okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak (kalite el kitabı s.25) | Ana okumanın yapısını değiştirir; ayrı tasarım ve ölçüm ister |
| Grafik ve şekil içeriği okuma (değer–etiket bağı) | Ayrı tasarım; bugün şekil metni düz metin |
| Sesli modda gerçek konuşmacı, gürültü, söz kesme | Gerçek kullanım olmadan ölçülemez |
| Departman bazlı yetki ve giriş | Sunucu ve dağıtım ekibin işi değil ([0036](kararlar.md#karar-0036)) |
| Görsel gösterme (cevapta şekil) | İlk sürüm kapsamı yalnız yazılı cevap |
| Belge sürüm yönetimi | Ayrı tasarım; gerçek kullanımda görülürse |
| Okuma önbelleğinin sınırlanması | Disk büyümesi küçük; canlı belge sayısıyla bakılacak |
| Qwen3-VL için yedek ZDR okuyucu | Devre açılmadı; seçenekler açık notlarda |
| Form satırlarında "etiket: değer" eşlemesi (kural 8) | İki denemede kural 1 açığı; ürün sahibi kararıyla bu sürümde denenmez ([0050](kararlar.md#karar-0050)) |
| Para birimi "$"ın okuyucu parçasında kalması | Doğrulayıcı değişikliği ister; ürün sahibi kararıyla bu sürümde açık ([0048](kararlar.md#karar-0048)) |
| Anlam denetimi (LLM hakem, güçlü modelle) | İlk sürümde doğrulama yalnız kodla; hiç ölçülmedi ([0042](kararlar.md#karar-0042)) |
