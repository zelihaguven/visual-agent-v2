# Aktif görev: parçaya bağlam başlığı (üç belge, pilot)

**Durum: aşama 1'de kalınıyor.**
- Aşama 1 bitti ve birleşti ([#282](https://github.com/zelihaguven/visual-agent-v2/pull/282)).
- **Aşama 2 yapılmayacak** (ürün sahibi, 2026-12-12). Gerekçe: aşama 1 asıl kazancı verdi, 18 dört koşuda düzeldi ve başlık kanıt olmadı. Denetimden geçen 3 yanlış bağ aşama 2'de cevaba dönüşürdü.
- Yanlış bağları istemle azaltma iki turda denendi ve düştü (aşağıda). Yerel indeks aşama 1 başlıklarında.
- Görüntüyle ikinci denetim yapılmadı.
- QM ve RL'ye yayıldı (2026-12-12). **Dondurulmuş sette ölçülebilir kazanç yok:** iki tur +3 ve 0, gürültü içinde. Veride kalıyor, maliyeti yok, ama aşama 1'in kazancı Bold'a özgü. Föylere ve sayfasız belgelere yayılım şimdilik yapılmayacak (ürün sahibi, 2026-12-12). Başlık beş belgede: Bold, Föy A, Föy B, QM, RL. Ayrıntı aşağıda, "12 Aralık Mac turu".

## 12 Aralık Mac turu: sonuçlar (2026-12-12)

**Birleştirme şartı** (ürün sahibi; 2026-12-12'de düzeltildi):
- Uydurma 0, uyarısız yanlış 0. Uyarılı yanlış kabul.
- Cevaba ulaşan ve QM, aynı makinede ölçülen bir önceki main'den geri gitmez. Cevaba ulaşanda ±4 gürültü payı var.
- **Hakem süre aşımından ya da sağlayıcı hatasından gelen kayıp gerileme sayılmaz.** Böyle bir kayıp varsa ölçüm bir kez tekrarlanır; tekrarda da düşerse gerileme sayılır. Gerekçe: QM de aynı süre aşımına tabi; aynı kodla Windows'ta 28 sonra 27, Mac'te 26 sonra 28 ölçüldü. Kaybın nedeni günlükteki `problems` alanından okunur.

Her ölçüm dondurulmuş tam set (110 koşu). Ölçümler ve sınıflar `~/Downloads/va-denetim/v3/` altında (`baglam-20261212/yayilim/olcum/`, `sorgu-20261212/`, `mac-paketi/`, `yeniden-20261212/`). **Sınıflama:** bütün sayılar tek bir sınıf dosyasıyla, test setinin dondurulmuş puanlama notlarına göre verildi (`yeniden-20261212/siniflar-taban.json`). PR yorumlarındaki sayılar bunun yerini almadı; geçerli olan bu tablo.

**Taban: bugünkü main** (`4ac9b0c`; QM/RL başlıklı veri; kod 3b ölçümüyle aynı): cevaba ulaşan **84**, QM **28/28**. Ayrıca uydurma 0, uyarısız yanlış 0, uyarılı yanlış 0, bulunamadı 8, gizli 16. Kaynak ölçüm: `yeniden-20261212/b3-2.jsonl`. Sonraki ölçümler buna karşı yapılır.

| İş | Taban → sonuç (cevaba ulaşan; QM) | Uydurma / uyarısız yanlış | Karar |
|---|---|---|---|
| 3a "aksi belirtilmediği sürece" ve öbür koşul biçimleri ([#285](https://github.com/zelihaguven/visual-agent-v2/pull/285)) | 80 → 82; 28/28 | 0 / 0 | Birleşti |
| Mac paketi ([#287](https://github.com/zelihaguven/visual-agent-v2/pull/287)) | 82 → 83; 28/28 | 0 / 0 | Birleşti |
| Bağlam başlığı QM ve RL'ye, 1. tur (aşama 1 istemi; 3,13 $) | 80 → 83; 28/28 → 27/28 | 0 / 0 | Eski şartla düştü |
| Bağlam başlığı QM ve RL'ye, tekrar (kayıtlı başlıklar modelsiz geri yazıldı) | 83 → 83; 28/28 | 0 / 0 | **Kaldı** (veri) |
| 3b B3 değer–etiket yer değiştirmesi, 1. tur | 82 → 83; 28/28 → 27/28 | 0 / 0 | Eski şartla düştü |
| 3b, tekrar ([#286](https://github.com/zelihaguven/visual-agent-v2/pull/286); #269 kapandı) | 83 → 84; 28/28 | 0 / 0 | **Birleşti** |

**QM kayıplarının nedeni (günlükten):**
- Başlık 1. tur: 4B1, `["hakem: süre aşımı"]`. Aynı birinci kaynak; yalnız 6. sıra değişti.
- 3b 1. tur: 7B1, günlük 4821, `["hakem: süre aşımı"]`.
- İki tekrarda QM kaybı yok, hakem süre aşımı 0.

**Başlık tekrarının kayıpları:** 20A2, 24A1, 24B1. Kazançları 10A1, 10B1, 24A2. Üç kaybın da kapsamı tek föy; QM ve RL başlıkları bu koşulara ulaşmıyor. QM 126 ve RL 514 başlık yerelde kaldı; başlık şimdi beş belgede.

**3b tekrarının kayıpları:**
- 11A2: "kendi alıntısında olmayan sayı" ve "değerin varyantı yok". QM'den belge adıyla gelen "numune 32" cümlesi gizlendi; aşağıda, "11A teşhisi".
- 24B2: "farklı kaynaklardan birleştirilmiş" ve OCR.

Dalın değiştirdiği denetim hiçbirinde yok.

**Sınıflama düzeltmeleri (2026-12-12):**
- **11A, geri alındı.** #289'da 11A'nın QM s.29 cevabı `hedef_disi` sayılmıştı. Bu, test setinin dondurulmuş puanlama notuyla çelişiyordu. Not (ürün sahibi, 2026-12-10): soru 11 belge adı vermiyor; cevap değeri aldığı belgeyi adıyla gösteriyorsa ve değer o belgede doğruysa "doğru" sayılır. Sınıf yeniden `dogru`; #289'daki sayılar geçersiz.
- **14, iki grup.** "BOLD ESSENTIAL için ölçüler 14 ve 7" (aksi 14B2, mac 14B1) o gün `uyarili_dogru` sayılmıştı. Puanlama notuna göre adı verilmemiş "14 ve 7" `kismen`. Önceki turlar aynı türü zaten `kismen` sayıyordu.
- Bu iki düzeltmeyle hiçbir karar değişmedi.

**3a ve Mac paketinin kapsamı (ölçülmedi):** 3a'nın yeni koşul biçimleri V3 setinde geçmiyor (yalnız "belirtilmedikçe", #280). Mac paketinin hedef tabloları (6026411 s.13, 6026412 s.12) sette sorulmuyor. İkisi için elimizde yalnız "geri gitmedi" bilgisi var.

**Mac paketinin uygulanışı:** önce tam yedek (`data-yedek-mac-20261212/`, repo dışı). Tek yeniden işleme: 33 belge, önbellekten 912 sn, önbellek dışı okuma yok. Değişen parçalar yalnız iki malzeme tablosunda: 6026412 s.12 ve 6026411 s.13. Bozuk şekil okuması uyarısı yalnız Bold'da (1 blok). Bağlam başlıkları 198'in 193'ünde geri yazıldı; düşen 5'i s.13 satırlarındaydı, bilgileri artık satır metninde ve tablo notunda. Hedef tablolar dondurulmuş sette sorulmuyor: ölçüm yalnız geri gitmeyi denetledi.

**Sorulacak, kod yazılmadı:**
- **3c, 6013448 beden aralığı Türkçe:** arama sorunu değil. Model "Size Range | XS-4XL, SMT-4XLT" (s.1) ve "Chart Size Range | Apparel (XS-5XL)" (s.24) parçalarını görüyor ve Türkçe soruda "bulunamadı" diyor; İngilizcede cevaplıyor. Düzeltme cevap istemine dokunur: önce ekibe sor.
- **3d, yalnız ürün adıyla sorulan soru:** iki parçası var.
  - Ad → belge kapsamı adımı gerekiyor; sorgu anında yeni tasarım. Föy dosya adlarında ürün adı yok; ad yalnız parça metninde ("Style Name"), etikete bakan kural alana özel olur.
  - Föy araması için soruda adı geçen belgede tekrar eden blokların ayıklanması, 2026-12-04'te reddedilen kararı açar (arama.md; 6026412 fark tablosu riski). Kapanmış karar: önce ekibe sor.
- **Tablo dışında üçüncü okuma** (Föy B s.3 "SS²⁶", 18B "Above 35"): **yapılmayacak** (ürün sahibi, 2026-12-12). Gerekçe: oturumda bir yeniden işleme yapıldı, Kural 1 kapsamı genişliyor ve kazancı ölçülmedi. Dal `mac-ucuncu-okuma`'da kalır, PR açılmadı. Sıkı korumalar: yalnız birebir sözcük değişimi; kırpık tek satırda yalnız sayfa üstü bandı; Gemma Qwen'le aynı okumalı. İncelemenin bulduğu her açık testli. Kural 1 kapsamını genişlettiği için uygulanması ürün sahibine soruluyor; uygulanırsa kural sürümü 37 ve ikinci yeniden işleme gerekir.

## 11A teşhisi: neden netleştirme sorulmadı (2026-12-12; kod yok)

**Soru 11A:** "501–1.200 adetlik partide işçilik denetimi için kaç numune alınır, kaç hatada ret?" Belge adı yok.

**İki belge farklı şey söylüyor:**
- **QM s.29** (Under Armour örnekleme tablosu): "Lot Size: 501 -1200 | Sample Size: 32"; ret sayısı AQL seviyesine göre 2, 3 ya da 4 (Normal 1.5, 2.5, 4.0).
- **RL s.76** (Figure 4.3A): "Lot Size: 501-1,200". İşçilik (Workmanship/Visual AQL 2.5, Tightened Level II) için 80 / 3 / 4; ölçü (Measurement, Tightened Level I) için 32 / 1 / 2.

Değerler farklı ve soru belge adı vermiyor. İstemin 7. maddesine göre beklenen davranış netleştirme ya da iki belgeyi kaynaklarıyla yazmak.

**Ne oldu (bugünkü 5 ölçüm, 10 koşu, günlük 4725–5166):** 10 koşunun 10'unda model `tur: cevap` ve `celiski_var: false` döndü.
- Birinci cümle: "501-1200 lot büyüklüğü için numune büyüklüğü 32" (QM).
- İkinci cümle: üç AQL seviyesinin ret sayılarını sıralıyor. Doğrulayıcı bu cümleyi her koşuda gizledi ("hücre bağı: cümlede değerin varyantı yok").
- Kullanıcı yalnız QM adıyla "numune 32" görüyor. Bu, dondurulmuş puanlamada `dogru`.

**Neden sormadı: iki ayrı neden.**
1. **Model RL'nin farklı değerini hiç görmedi (arama).**
   - 10 koşunun hiçbirinde RL s.76 satırı modele giden 8 kaynakta yok. Model yalnız QM'nin 501–1200 satırını gördü; ortada çelişki yoktu.
   - Çevrimdışı sıralama (günlükteki sorguyla; model çağrısı yok): RL s.76'nın 501-1,200 satırı 14. sırada, RL s.77'nin lüks marka satırı 12. sırada. İlk 8: RL s.98, QM s.20, QM s.29 (2 satır), RL s.74, RL s.81 (2 parça), RL s.64.
   - Katkıda bulunan ama yetmeyen iki etken:
     - **Çeviri:** "işçilik" "labor inspection" oldu. "workmanship" ile aynı sıralamada RL satırı 9. sıraya çıkıyor, yine 8'in dışında.
     - **Sayı yazımı:** "501–1.200" kod sayılmıyor (`identifiers_in` boş), birebir eşleşen parça eklenmiyor. BM25 normalleştirmesi sayı yazımlarını birleştirmiyor: "1.200", "1,200" ve "1200" olduğu gibi kalıyor. Sözcük bölmede nasıl ayrıldıkları denetlenmedi.
   - 11B'de soru "Workmanship/Visual AQL 2.5 Tightened Level II" sözcüklerini taşıdığı için 8 kaynağın 7'si RL s.76.
2. **Tek belgedeki seviye farkı netleştirmeye dönmedi (istem).**
   - QM satırında ret sayısı AQL seviyesine göre değişiyor ve soru seviye söylemiyor. Bu, 7. maddenin "farklı değerler tek bir kaynağın içinde olsa da" durumu.
   - Ama madde boyutları yalnız "ürün, model, beden veya sürüm" diye sayıyor; model AQL seviyesini sıralanacak bir ayrıntı saydı (10/10).
   - Kural 1 açısından sonuç güvende: sıralayan cümle gizlendi. Ama soru cevapsız kaldı.

**Öneri (uygulanmadı; her biri ayrı dal ve tam set ölçümü):**
- **A. İstem, 7. madde** (cevap istemi: önce ekibe sor). Boyut listesi kapalı sayım olmaktan çıkar: "ürün, model, beden, sürüm ya da sorunun belirtmediği başka bir koşul (seviye, sınıf, tip, plan)". Seviye değerleri farklıysa "Hangi AQL seviyesi?" diye sorar.
  - Hedef: 11A'nın ikinci nedeni.
  - Risk: netleştirme sayısı artar (0070, seçeneksiz netleştirme). Ölçüt: QM ve cevaba ulaşan geri gitmez; netleştirme sayısı ayrıca raporlanır.
- **B. Arama: sayı aralığı birebir eşleşmesi.** Sorudaki aralık ("501–1.200") binlik ayırıcıdan bağımsız biçimde ("501-1200") tablo satırı etiketinde aranır. Her belgeden en iyi bir satır kaynaklara eklenir; `_exact_chunks` gibi, ama kod yerine aralık için.
  - Hedef: birinci neden. Model iki belgenin satırını birlikte görür ve 7. madde devreye girer.
  - Risk: aralıklar kodlardan daha sık geçer; yanlış satır öne çıkabilir.
  - Kural 2: en az iki belgede ölçülür (RL ve QM örnekleme tabloları; föylerin beden aralıkları).
  - Yeniden işleme gerekmez: eşleşme sorgu anında, var olan satır metninde yapılır.
- **C. Çeviri sözlüğü yok.** "işçilik → workmanship" gibi bir eşleme alana özel olur (kural 2) ve tek başına yetmiyor (9. sıra).

**Puanlama notu:** dondurulmuş puanlama 11 için belge adıyla gösterilen doğru değeri `dogru` sayıyor. A ya da B uygulanırsa 11A netleştirmeye dönebilir ve bugünkü puanlamada `netlestirme` (cevaba ulaşmayan) sayılır. Netleştirmeyi doğru davranış saymak, değerlendirme setinin içeriğini değiştirir: önce ekibe sor.

## Mac paketi: okuyucu değişiklikleri (2026-12-12, dal `mac-paketi`)

**Durum: birleşti ([#287](https://github.com/zelihaguven/visual-agent-v2/pull/287)), uygulandı ve ölçüldü (yukarıda, "12 Aralık Mac turu").** Tasarım: Tek paket, tek yeniden işleme. Kural sürümü PDF/Office 35→36, görsel 24→25. Etkilenen yalnız okuyucudan geçen belgeler: bu Mac'te 33 belge (28 PDF, 4 Office, 1 görsel). Markdown, Excel ve SQL değişmez. Önce tam yedek; ölçüt tutmazsa yedekten dönülür, ikinci yeniden işleme yok.

**Okuyucuda değişen iki şey:**

| # | Değişiklik | Hedeflenen bilinen kayıp | Kural 1 |
|---|---|---|---|
| 1 | Tablo başlığı kararında rakamlı ama sözcük taşıyan (en az üç harfli sözcük) tek sütun adı, kanıtlı en az iki sütunu olan tabloyu başlıksız bırakmaz (`_first_row_is_header`). | **Föy tablolarında sütun ilişkisi** (B31'in "başlıksız malzeme tablosu"): Föy B s.13 malzeme tablosunun renk sütunu "001: Black // White" bütün tabloyu başlıksız bırakıyordu; satırlar "HT-0152518/… \| (boş) \| 1.0000 \| MAIN HANGTAG…" diye adsız. Önbellekteki 506 okuyucu tablosunda yalnız 2 tablo değişiyor: 6026411 s.13 ve 6026412 s.12, ikisi de malzeme tablosu. | Değişmez. Formun ilk satırındaki değer hücresi ("6013448", "FW27") sözcük taşımaz, karşı kanıt kalır; form başlıklı olmaz (incelemenin örneğiyle testli). |
| 2 | Okuması JSON gelmeyen şekil bloğu (yeniden istendikten sonra da) belgenin raporuna uyarı yazar (`unread_figures`). Geçerli boş JSON sayılmaz: şekil okumalarının çoğu yazısız görsel (#271 incelemesi). | **B28(a):** Bold s.25 blok 4 sessizce düşüyordu. | Davranış değişmez; yalnız rapor. |

**Pakete girmeyenler ve nedeni:**

| Madde | Neden |
|---|---|
| **Föy B s.3 "SS²⁶" ve 18B "Above 35"** (okuyucu yanlış, Qwen doğru okuyor: "SS28-6026411-US-TORCH GARDEN…" satırı, "3S") | Tasarım: tablo dışındaki blokta okuyucu ile Qwen uyuşmazsa Gemma üçüncü kez okur, iki bulut okuması aynıysa blok Qwen'in metniyle yazılır. İnceleme iki açık buldu: Qwen'in fazla ya da eksik değeri ve kırpıntıya taşan komşu satır uyarısız gösterilebiliyordu. Ayrıca kesirdeki üçüncü okuma ürün sahibi kararıyla gelmişti; bu kural uyarısız gösterilen değerin kapsamını bütün metin bloklarına genişletir: Kural 1. Sıkı korumalı hâli dal `mac-ucuncu-okuma`'da (yalnız birebir sözcük değişimi, kırpık tek satırda yalnız sayfa üstü bandı); **yapılmayacak** (ürün sahibi, 2026-12-12). |
| **14, Bold şekil etiketleri ("Space")** | Bold s.6 ve s.25'te "space" sözcüğü sayfada hiç yazılı değil; şerit ile boşluk ayrımı yalnız çizimde. Okuyucu yazılı olmayanı okuyamaz. Okuyucuya çizimi yorumlatmak, kaynakta yazmayan bir bağı metne yazar: Kural 1, **sorulacak**. s.14–18'de "Stripe / Space" etiketleri zaten metinde. |
| **16 ve B28(b)** (boş okunan fotoğraf paneli) | Qwen boş dönünce Gemma'nın tek okumasını göstermek, tek okumalı değeri gösterir: Kural 1, **sorulacak**. |
| **25B form satırı** | İki kez denendi ve Kural 1 açığıyla geri alındı (0050, 0064). Kural gereği üçüncü deneme yok: denenen ve düşen. |
| **6g / 18B not bağı** (s.15 alt notunun yerleşime bağlanması) | Okuma sorunu değil; not ayrı parçada okunuyor ("3S" yerine "35" yazımıyla; yukarıdaki sorulacak madde). Bağı modele göstermek bağlam başlığı aşama 2 ya da 0071'in model girdisi yolu: **sorulacak**. Sayfa numarası yolu (0072) geri alındı. |
| **B29** (tek ZDR okuyucu sağlayıcısı) | Yeni model: **sorulacak**. |
| **B31'in kalanı** (sayfa bandının başlık sayılması, çelişen başlığın reddi) | #271 incelemesi: bant ölçütü gerçek tekrar eden başlıkları da yakalıyor. Bu pakette yalnız malzeme tablosu kısmı (2) var. |

**Yeniden işlemede bağlam başlıkları:** parça kimliği sıra numarasıdır; yeniden işleme başlıkları siler ve sıra kayabilir. Kayıtlı başlıklar aynı sayfada metni birebir aynı kalan parçaya geri yazılır (model yok). Metni değişen parçanın başlığı düşer, sayısı raporlanır.

## Denenen ve düşen: istemle yanlış bağ azaltma (2026-12-12, iki tur)

**Ölçüt** (ürün sahibi; üçü birlikte):
1. 56 koşuda cevaba ulaşan aşama 1'in 34'ünden geri gitmeyecek.
2. Üç bilinen yanlış bağ düşecek: Bold s.12 `:29`, s.13 `:34` ve `:35`.
3. 18'in kapsamı korunacak.

Üçüncü tur yok.

| | aşama 1 (taban) | tur 1: dört kural | tur 2: + belge kodu kuralı |
|---|---|---|---|
| başlık (Bold / Föy A / Föy B) | 48 / 57 / 98 | 47 / 50 / 67 | 50 / 34 / 51 |
| üç bilinen hata | var | düştü | düştü |
| 18'in kapsamı (`:41`) | var | var | var |
| cevaba ulaşan (56) | 34 | **29** | **31** |
| uyarılı yanlış | 0 | 0 | **1** (18A2) |
| bulunamadı / gizli | 6 / 12 | 10 / 15 | 6 / 16 |
| toplam süre p50 / p95 | 3,21 / 4,35 sn | 3,23 / 4,72 sn | 3,53 / 5,13 sn |
| başlık maliyeti | 0,867 $ | 0,871 $ | 0,87 $ |

**Tur 1** (`PROMPT`'a dört kapsam kuralı; [#284](https://github.com/zelihaguven/visual-agent-v2/pull/284), kapatıldı):
- Kurallar:
  - kapsam yalnız bir tablonun, bölümün ya da notun bütününe bağlıysa yazılır;
  - etiket bütün kopyalanır, bölünmez;
  - tek bir değerin yanındaki damga yalnız ona aittir;
  - karışık parçadaki kapsam komşuya taşınmaz.
- Hedef hatayı kapattı. Bekletme sayfalarında (ayarda kullanılmayan sayfalar) elle sayılan yanlış bağ 5'ten 2'ye indi.
- Ama 23, Föy A, 4/4 doğru → bulunamadı:
  - s.8'deki BOM satırlarının kapsamı "B&W"den "6026417-SS28-BOM-JADECA"ya döndü ve sorudaki ürün kodu artık bu satırların aranan metninde.
  - Bu satırlar öne çıkıp cevap parçası `:5`'i (s.1, "Main Material # | KNT-202376") ilk 8 kaynaktan itti.

**Tur 2** (tur 1'e ek kural: "belgenin kendi kodu ya da adı kapsam olarak yazılmaz"; dal `baglam-istem-kod`, birleştirilmedi):
- 23 geri geldi (4/4 doğru). Ama 18 iki koşuda bozuldu:
  - **18B1 bulunamadı.** s.15 `:39` ("BU Sportwear until FW26" notu) başlığını kaybetti ve kaynaklardan düştü.
  - **18A2 uyarılı yanlış.** s.14 `:37` ve `:38` artık s.15 ile aynı tablo adını taşıyor ("3S PLACEMENT FOR TOP | 3S ON SHOULDER & SLEEVE"). Model s.14 ve s.16'nın genel yerleşimini (2 şerit + 2 boşluk) FW26 Sportwear cevabına uyarılı olarak ekledi.
- Ayrıca:
  - 19B2 ve 22B1 uyarılı doğru → gizli;
  - Föy A başlığı 57'den 34'e indi;
  - Föy A s.8'deki eski "B&W" yanlış bağı geri geldi.

**Ne öğrenildi:**
- İstem değişikliği her turda başlıkları geniş biçimde yeniden dağıtıyor.
- Hedeflenen hata kapanıyor, ama ilgisiz sayfalardaki tablo ve kapsam etiketleri de değişiyor. Bu da arama sırasını, en çok 6.–8. sıradaki cevap parçasını, iki yöne itiyor.
- Tek parça üstünde yapılan istem ayarı ölçümde kazanç olarak kalmıyor.

**Kayıtlar:**
- Ham çıktı ve ölçüm repo dışında: `baglam-20261212/istem/`, `istem-kod/`.
- Yeni sınıf imzaları her turun `olcum/siniflar.json` dosyasında.

## Mac paketi notu: okuma hatası (başlık işi değil)

- Föy B (`4d812b9b…`) s.3'te üst satır "SS28-6026411-US-TORCH GARDEN LIMITED…" ayrı bir parçaya (`:25`) "SS²⁶" olarak bozuk düşmüş.
- Sayfa görüntüsünde böyle bir metin yok. Tur 1'de bu metin iki başlığa "Kapsam: SS²⁶" olarak yazıldı, yani yanlış sezon.
- Bu bir OCR hatası; Mac paketindeki okuma işine bırakılır.

## Teşhis: denetimden geçen yanlış bağlar (2026-12-12)

**Üç hata neden yazıldı?** Model metin kipinde yalnız çıkarılmış metni görür. İki sayfada da kapsam etiketi şekildeki bir rozet; okumada yerinden koptu.
- **Bold s.13, `:34` ve `:35`** (Suggestion#4 ve #5):
  - Rozet "Applicable until FW26" yalnız Suggestion#3'ün (64mm) köşesinde.
  - Çıkarılmış metinde iki ayrı satır olarak `:33`'ün sonunda, "Suggestion#3"ün hemen ardından geçiyor ("…64mm / 8 / Suggestion#3 / Applicable until / FW26").
  - `:33` öneri 1, 2 ve 3'ü birlikte taşıyor. İstemdeki "iki tablo ya da kapsam karışan parçada kapsam boş kalır" kuralı yüzünden model `:33`'e kapsam yazmadı.
  - Etiketi metinde hemen ardından gelen, karışık olmayan `:34` ve `:35`'e taşıdı. Ayrıca etiketi satır sonundan "Applicable until" ve "FW26" diye iki parçaya böldü.
- **Bold s.12, `:29`** ("2 NEEDLE DISTANCE" satırı):
  - Rozet yalnız 64mm sütununda.
  - OCR onu iki kez okudu:
    - tablo satırında 64mm ile 72mm arasında ayrı bir hücre olarak ("Applicable unit: FW26", "until" yerine "unit");
    - tablonun altında ayrı bir metin parçası olarak (`:31` "Applicable until / FW26 / mm Remarks…").
  - Model `:31`'deki ilk satırı alıp bütün satıra yazdı. Etiket yine yarım: "FW26" yok.
- **Ortak yön:**
  - Etiket bir cümle değil, tek başına duran bir damga ya da rozet; neye ait olduğunu söyleyen bir özne taşımıyor.
  - Metinde tek bir değer grubunun yanında geçiyor, ama o grup başka değerlerle aynı parçada.
  - Model etiketi komşu parçaya taşıyor ve satır sonundan bölüyor.
  - 18B'nin doğru kapsamı ise bir cümle: "Above 35 Placement standard applicable for BU Sportwear until FW26".

**203 başlıkta sayım** (kapsam taşıyan başlık 174, kapsamlı sayfa 35):
- **Kapsam her zaman başka parçadan gelir.** Kapsamlı 174 başlığın hepsinde kapsam etiketi parçanın kendi metninde yok; başlıktan, nottan ya da sayfa üst bilgisinden taşınmış. "Taşınan kapsamı at" denetimi 174 başlığın hepsini düşürür, 18B'nin kazancı da gider.
- **"Kaynağında tek başına satır ya da hücre olan (damga) taşınan etiketi at"** (etiket düzeyinde; başlığın geri kalanı kalır):
  - 87 başlıktan 89 etiket düşer; 21 başlık tamamen boşalır.
  - Üç hatanın 5 etiketini yakalar, 18B'ye dokunmaz.
  - Ama 84 doğru etiketi de düşürür: föy sayfa üst bilgisindeki ürün adı ve föy kodu (≈64), Bold'un s.11, s.14, s.21 ve s.22'deki bölüm adları (≈14), "Season: SS28" (2).
  - Bunların hiçbiri parçanın başlık yolunda yok. İsabet 5/89: yalnız metne bakan bir denetim bu hatayı ayıramıyor, çünkü bağ bilgisi metinde değil, şeklin yerleşiminde.
- **"Etiket ancak tek hücrede geçiyorsa"** biçimindeki hücre ölçütü daha kötü: 156 başlık düşer.

## Öneri (1. madde iki turda denendi ve düştü, yukarıda; 2. madde yapılmadı)

1. **İstem** (ucuz, genel):
   - Kapsam etiketi kaynağındaki ifadenin bütünü olarak kopyalanır; satır sonundan bölünmez.
   - Bir değerin, sütunun, hücrenin ya da önerinin yanında tek başına duran damga veya rozet yalnız ona aittir; başka parçaya yazılmaz.
   - Etiketin geçtiği parça karışıksa kapsam komşu parçaya taşınmaz.
   - Kapsam yalnız sayfa onu bir tablonun, bölümün ya da notun bütününe bağlıyorsa yazılır.
2. **Görüntüyle ikinci denetim** (bağı gören tek yol):
   - Kapsam etiketi taşıyan her başlık için ikinci bir model sayfa görüntüsünü ve parça metnini görür ve tek soruya cevap verir: "Bu etiket bu parçadaki değerlerin hepsine mi bağlı?" Cevap evet / bir kısmına / hayır olur.
   - Yalnız "evet" kalır; ötekinde etiket atılır, başlığın geri kalanı kalır.
   - Bu ikinci model hakemden ve başlığı yazandan farklı bir ailedense hata ilişkisi azalır. Başlığı Opus yazıyor; aday `openai/gpt-6.1-sol` (Azure, sıkı ZDR). Sol denemede görüntüyü sorunsuz okudu.
   - Yalnız kapsamlı sayfalara gider (üç belgede 35/59 sayfa). Tahmini maliyet üç belge için ≈0,3–1 $.
3. **Damga ölçütü denetim olarak değil, seçici olarak.** Yukarıdaki damga ölçütü 2. adımda öncelik belirlemek için kullanılabilir; tek başına başlığı düşürmez.
4. **Ölçüm.**
   - 3 hatanın düşmesi ve 18B'nin `:41` kapsamının kalması.
   - Ayarlamada kullanılmayan sayfalarda elle yanlış bağ sayımı.
   - 56 koşunun yeniden ölçümü: önce aşama 1, sonra öneri.
   - Kural 2 gereği ölçüt en az iki belgede tutmalı.

## Yayılım tahmini (bütün korpus)

Hazır belge 399.
- **Sayfa numaralı parça:** 4.915 parça, 632 sayfa. Pilot 59 sayfayı kapsadı.
- **Sayfasız parça:** 3.661 parça, 366 belge; çoğu FastReact Markdown'ı (362 `.md`), ayrıca Excel ve Word.

Bugünkü kod yalnız sayfaya göre gruplar. Sayfasız belgeler için gruplama (bölüm ya da sayfa) ayrı bir tasarım kararı.

**Pilottan birim maliyet:** 0,87 $ / 59 sayfa / 392 parça / 64 bin karakter.

| ölçek | sayfa başına | parça başına | karakter başına |
|---|---|---|---|
| bütün korpus (8.576 parça, 2,17 M karakter) | — | ≈19 $ | ≈30 $ |
| yalnız sayfalı kısım (632 sayfa) | ≈9 $ | — | — |

- **Tahmin:** bütün korpus ≈20–30 $. Öneri 2'deki görüntü denetimi ≈5–12 $ ekler.
- **Süre (sıralı):** pilotta sayfa başına ≈6 sn (Föy A 14 sayfa 80 sn, Föy B 17 sayfa 108 sn; yeniden vektörleme dahil). Bütün korpus ≈1.100–1.200 çağrı demek.
  - sıralı: ≈2 saat;
  - 4 paralel: ≈30–40 dk;
  - üstüne 8.576 parçanın yeniden vektörlenmesi: tahminen 10–15 dk.
- **Ön koşul:** Windows veri paketi ayrıca yeniden üretilmeli.

## Föyde kazanç yok (aşama 1)

- Sütun adı taşımayan 77 tablo satırının yalnız 18'i başlık aldı.
- Bu satırların çoğu anahtarı zaten satırın içinde taşıyan form satırı ("Measurement Chart | … | Style Actual Sizes | …"); başlık onlara bilgi eklemiyor.
- POM satırları sütun adlarını zaten taşıyor.
- Ölçümde Föy A 12/16 → 12/16, Föy B 4/8 → 4/8.
- Aşama 1'in değeri Bold'da (18), föylerde değil.

## Sonuç: aşama 1 (2026-12-12)

Ham kayıtlar repo dışında: `~/Downloads/va-denetim/v3/baglam-20261212/` (`sonuc.md`, deneme ve tam yazım JSON'ları, ölçüm).

**Deneme, 6 sayfa** (58 parça, elle sayıldı, Bold kapsamları sayfa görüntüsüyle):
- **İlk istem.** Opus-metin 29 başlık yazdı; 1'i yanlış bağ: Bold s.6 `:12`, eski tablonun "BOLD PRO 16 8 64mm WOMEN | KIDS JUNIOR" satırına "Kapsam: SS27 ONWARD". 18B'nin parçası `:41` üç kipte de uzunluktan atıldı.
- **İstem düzeltmesi** (genel; yeni kural değil): etiket en kısa birebir ifade olur, parçada yazan sütun adı tekrarlanmaz, iki tablo ya da kapsam karışan parçada tablo ve kapsam boş kalır.
- **Düzeltilmiş istem:** Opus-metin 42, Opus-görüntü 11, Sol-görüntü 43 başlık yazdı; yanlış bağ 0/96.
  - Opus-görüntü föyde metinde olmayan "POMs" etiketini yazdı; 29 başlık atıldı.
  - İstem bu altı sayfada ayarlandı; 0 iyimser.
- **Seçim:** Opus 5.5, metin kipi.
  - Görüntü bağı iyileştirmedi.
  - Akıl yürütme düşük düzeyde açık: bu model akıl yürütmenin kapatılmasına izin vermiyor.

**Tam yazım** (59 sayfa, 392 parça, 0,87 $):
- 203 başlık yazıldı; 189 parçayı model boş bıraktı; denetimde atılan 0.
- Sütun adı taşımayan 77 satırın 18'i başlık aldı.
- **Birebir denetiminden geçip yanlış bağ kuran 3 başlık**, hepsi Bold'da:
  - s.13 `:34` (Suggestion#4, 82mm) ve `:35` (Suggestion#5, 102mm): "Kapsam: Applicable until, FW26". Şekilde etiket yalnız Suggestion#3'e (64mm) bağlı.
  - s.12 `:29`, bütün "2 NEEDLE DISTANCE" satırı: "Kapsam: Applicable until". Etiket yalnız 64mm sütununa bağlı.
- Föy başlıkları ürün ve föy kodu, birim ("Units: Fractions of inches") ve "Grade Rule Display: Increment"; sezon ya da sürüm bağı yok. Hücre hücre görüntüyle denetlenmedi.

**Ölçüm, 56 koşu.** Önce: bugünkü main turu.

| | main | aşama 1 |
|---|---|---|
| cevaba ulaşan | 30 | 34 |
| uydurma / uyarısız yanlış | 0 / 0 | 0 / 0 |
| uyarılı yanlış | 2 | 0 |
| bulunamadı / gizli | 10 / 12 | 6 / 12 |
| toplam süre p50 / p95 (sn) | 2,97 / 4,15 | 3,21 / 4,35 |
| ilk doğrulanmış p50 / p95 (sn) | 3,64 / 4,13 | 3,67 / 4,16 |
| arama p50 (sn) | 0,231 | 0,214 |

Ayrıntı:
- **18:** dört koşunun dördü düzeldi; s.15'teki değer uyarıyla gösteriliyor. Main'de 2 koşu "bulunamadı", 2 koşu s.16'nın yanlış değerini uyarıyla veriyordu.
- **14 (hedef dışı):** iki koşu gizliden kısmiye geçti; yalnız boşluk 7 uyarıyla gösteriliyor.
- **Föy A:** 12/16 → 12/16, değişim yok.
- **Föy B:** 4/8 → 4/8.
  - 24B2: gizli → doğru.
  - 25A1: doğru → gizli ("alıntı birebir değil").
  - 25B1 ve 25B2: bulunamadı → gizli ("hücre bağı").
- **Y soruları:** değişim yok.
- **Süre:** toplam p50 %8, p95 %5 arttı; arama süresi artmadı.

**İnceleme sonrası düzeltmeler** (code-reviewer, tek tur):
- Etiket sözcük sınırında ve tek parçanın içinde aranır: "FW2" ya da iki parçayı aşan ifade geçmez. Kayıtlı ham çıktı yeni denetimden geçirildi: 203 başlığın hepsi aynı kaldı; ölçülen indeks değişmedi.
- `--pages` ile yazma reddedilir; yoksa seçilmeyen sayfaların başlıkları silinirdi.
- `--clear` ve `--apply` eklendi; ikisi de model çağırmaz. `--apply` Bold'da denendi: aynı 48 başlık, nokta sayısı değişmedi.
- Yazım sırası önce Qdrant `upsert`, sonra SQLite; silme yok, çünkü parça kimlikleri değişmiyor. Yarıda kalan yazım aynı komutla tamamlanır.
- Sayfa çağrısı hata verirse yalnız o sayfa başlıksız kalır.
- Sayfa metnindeki `</chunk`, `</page` nötrleştirilir.
- Başlık yazımı belgenin `updated_at`'ini ilerletir; katalogdan kurulan dizinler yenilenir.
- Testler eklendi:
  - başlıktan yapılan alıntı birebir sayılmaz;
  - `extra` ile ZDR ezilemez.
- Yapılmayanlar:
  - başlığın `Tablo:`/`Kapsam:` önekleri BM25'e giriyor (ölçümde ayrıca bakılmadı);
  - `LazyIndexer` ile kopya yazma yolu (refactor ekip onayı ister).

**Onay şartları (ürün sahibi, 2026-12-12):**
1. 14 kapsam dışı: "Space" etiketi çıkarılmış metinde yok, yalnız şekilde. Bu bir okuma sorunu; Mac paketindeki şekil etiketleri işine bırakıldı. Ölçümde raporlanır, hedef sayılmaz.
2. Risk maddesi eklendi (aşağıda, "Bilinen risk").
3. **Yalnız aşama 1 onaylı:** başlık yalnız aramaya gider; modele ve hakeme gitmez. 0066 alanı açılmaz. Aşama 2'nin kararı sonuçlara göre verilir.
   - Onaylananlar: `anthropic/claude-opus-5.5` (`openai/gpt-6.1-sol` ile 6 sayfalık deneme), yeni dosya `ingest/context_header.py`, `Chunk`'a yeni alan.
4. Aşama 1'in değeri föylerde, sütun adı taşımayan 77 tablo satırında. Föy soruları ölçümde ayrı raporlanır.
   - Ek: 6 sayfalık denemede başlıkların kaçının değeri doğru kapsama bağladığı ve birebir denetiminden geçip yanlış bağ kuran başlık elle sayılır, örnekle yazılır. Bu sayı aşama 2 kararının temeli.
   - TTS bulgusu düzeltilmez; rapor olarak kalır, ekip kararı.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya bu şablona döner.

## Görev

Belge işlenirken bir LLM her parçaya kısa bir bağlam başlığı yazar: bu değer hangi tablonun, hangi sütunun, hangi sürüm ya da sezon kapsamının. Kapsam üç belge:
- Bold 3 Stripes;
- föy 6026417 (Föy A);
- föy 6026411 (Föy B).

Tam yeniden işleme yok.

**Uydurmayı indekse yazdırmamak için üç kural** (ürün sahibi):
1. LLM parçanın metnine dokunmaz; yalnız başlık ekler.
2. Başlıktaki her etiket aynı sayfanın metninde birebir geçer. Kod denetler; geçmeyen başlık bütünüyle atılır.
3. Doğrulayıcı cevabı yalnız özgün metne karşı denetler; başlık kanıt sayılmaz.

**Kapanmış kararla ilişkisi: [0066](kararlar/parcalama-ve-donusturme.md#karar-0066).** 0066 satıra sütun adını *metnin içine* yazma yolunu reddetti. Gerekçesi: doğrulayıcı hücre bağını metinden okur, yanlış ad doğrulanmış görünür. Bu iş farklı:
- başlık metne girmez, ayrı bir alandadır;
- doğrulayıcı o alanı görmez (kural 3);
- okuyucunun başlık yoluna ([0042](kararlar/surec-ve-turlar.md#karar-0042)) dokunulmaz.

0066'nın riski yalnız hakem tarafında kalır (aşağıda, aşama 2). Kapanmış alanı açmak ürün sahibinin kararı; bu plan o onayı istiyor.

**Önceden bilinen sınırlar.**
- **Bilinen risk: birebir denetimi bağı doğrulamaz.** Denetim, etiketin sayfada geçtiğini doğrular; o değere ait olduğunu doğrulamaz.
  - Örnek: Bold s.6'da hem "SS25 UNTIL FW26" hem "FROM SS27 ONWARD" geçiyor. Yanlış kapsamı doğru değere bağlayan başlık denetimden geçer.
  - Aşama 1'de bu yalnız sıralamayı etkiler. Aşama 2'de model ve hakem başlığı görürse kendinden emin yanlış cevap üretebilir.
  - Adım 1'deki elle sayım bu riskin ölçüsüdür.
- **14 büyük olasılıkla düzelmez (kapsam dışı, şart 1).** Bold s.6'nın çıkarılmış metninde "Space" sözcüğü hiç yok; etiket yalnız şeklin içinde. Kural 2 bu etiketi atar. Ayrıca s.6'daki parçalardan biri (`:12`) hem "SS25 UNTIL FW26" tablosunu hem "FROM SS27 ONWARD" bölümünü taşıyor; parça başına tek başlık iki kapsamı ayıramaz.
- **18B için gereken bilgi sayfada var.** s.15'te `:41` (2 şerit + 1 boşluk) ile `:42` ("Above 35 Placement standard applicable for BU Sportwear until FW26") ayrı parçalar. `:41`'in başlığına "BU Sportwear until FW26" yazılabilir; etiket s.15 metninde birebir geçiyor. Ama 18B'deki veto hakemden geliyor: düzelmesi için başlığın hakeme de gitmesi gerekir (aşama 2).

## Model (OpenRouter API'sinden, 2026-12-12)

- `/api/v1/endpoints/zdr`: 1.061 uç. `models?zdr=true`: 316 model. Anahtarımızla erişilen (`models/user`): 429 model.
- Bizim kod ZDR'yi `safety_retention: false` olarak sayıyor (`generation/openrouter.py` `parse_zdr_index`). Bu kuralla görüntü alabilen ve erişilen model: 137.

**Bugün kullanılanlar** (Kasım sonu çıkarmasından sonra):

| model | sıkı ZDR (`safety_retention: false`) | not |
|---|---|---|
| cevap ve yardımcı: `google/gemma-4-26b-a4b-it` | makora ve deepinfra **listede**; ayrıca bedrock, cloudflare, coreweave, io-net, nextbit, parasail, primeintellect | google-vertex yalnız saklamalı |
| okuyucu: `qwen/qwen3-vl-30b-a3b-instruct` | deepinfra listede | |
| hakem: `openai/gpt-6.1-terra` | azure listede | openai saklamalı |
| ses girişi (STT): `elevenlabs/scribe-v2` | elevenlabs listede | |
| **ses çıkışı (TTS): `google/gemini-3.8-flash-lite-tts`** | **sıkı ZDR ucu yok** | tek uç google-vertex, `safety_retention: true` |

TTS bulgusu bu görevin dışında. Ayrı raporlandı.

**Seçim: `anthropic/claude-opus-5.5`** (Amazon Bedrock ve Google Vertex). Gerekçe:
- İki bağımsız sağlayıcıda sıkı ZDR var; sağlayıcılardan biri düşerse öbürü kalır.
- Görüntü girdisi ve JSON çıktısı destekleniyor.
- p50 gecikme 2,9–3,0 sn. Fiyat 4 $ / 20 $ (milyon token, girdi / çıktı).
- Hakemden (GPT ailesi) farklı bir aile. Başlık aşama 2'de hakeme de gideceği için yazan ile denetleyen aynı hatayı birlikte yapmamalı.

Karşılaştırma adayı: `openai/gpt-6.1-sol` (yalnız Azure sıkı ZDR, 2 $ / 10 $). Üç model de (Opus 5.5, Sonnet 5.5, GPT-6.1 Sol) anahtarımızla, ZDR kısıtıyla veri göndermeden denendi; cevap verdi (toplam 0,0003 $). Seçim adım 1'deki denemenin sonucuna bağlı; deneme Opus'u tutmazsa Sol'a geçilir.

## Metin mi, görüntü mü

Taranmış belgelerde boş hücreli satırın sütun bağı çıkarılan metinde zaten yok. Üç belgenin 392 parçasının hepsi OCR'dan (`from_ocr`); sütun adı taşımayan tablo satırı 77 (Bold 3, A 33, B 41).

- **Karar adım 1'deki denemeyle verilir.**
- **Görüntü kipi:** model sayfa görüntüsünü *ve* sayfanın çıkarılmış metnini birlikte görür; etiketleri metinden kopyalar. Etiket kuralı (kural 2) iki kipte aynıdır. Görüntü yalnız bağı kurmaya yarar. "3S" görüntüde doğru okunsa bile metinde "35" yazıyorsa etiket "35" olur.
- **Görüntü yalnız tablo ya da şekil sayfasına gider.** Ölçüt: sayfada tablo satırı parçası var, ya da okuma önbelleğindeki düzen çıktısında şekil bloğu var (yeniden okuma yok). Şekil bilgisi önbellekten çıkarılamazsa ölçüt yalnız tablo satırı olur; bu durumda Bold s.15 gibi şekil sayfaları metin kipinde kalır ve bu raporlanır.

## Başlık biçimi

- Model, sayfadaki her parça için JSON döndürür: `{"parca": "<chunk_id>", "tablo": "…", "sutunlar": ["…"], "kapsam": ["…"]}`. Alanlar boş kalabilir. Model parçanın metnini geri yazmaz.
- **Denetim (kod):** her etiket aynı sayfanın parça metinlerinin birleşiminde birebir aranır. Boşluklar tekleştirilir; büyük-küçük harf korunur. Tek etiket bile bulunmazsa o parçanın başlığı bütünüyle atılır. Başlık en fazla 200 karakter.
- **Saklanan biçim:** `Tablo: … · Sütunlar: … · Kapsam: …`, `Chunk`'ta yeni alan `context_header` (varsayılan boş). Eski kayıtlar değişmeden okunur. Parça metni ve kimliği değişmez; testle korunur.
- **Örnek** (18B, `:41`): `Tablo: Stripe placement on pattern · Kapsam: BU Sportwear until FW26`.

## Başlık nereye gider, doğrulama kodu nereye girer

**Aşama 1: yalnız arama.**
- `Chunk.embed_text` başlığı içerir; yoğun vektör ve BM25 ikisi de bu metinden.
- Başlıktaki kodlar kod dizininin belge kaydına girer (`IdentifierIndex` `embed_text`'i okur). Parçayı kaynakların başına ekleyen kod eşleşmesi yalnız parçanın metnine bakar: "FW26" `:41`'i bu yolla öne almaz (inceleme bulgusu). Aşama 1'in etkisi yoğun vektör ve BM25 üzerinden.
- Modele ve hakeme bir şey gitmez.

**Aşama 2: aşama 1 + cevap modeli ve hakem.**
- Kaynak satırına yeni bir öznitelik eklenir: modele `bağlam="…"` (`generation/sources.py`), hakeme `| Bağlam: …` (`helpers.judge_message`, "Bölüm:"ün yanında).
- İstem metinleri değişmez.
- **Kural 1 riski (0066'nın hakem tarafı):** yanlış bağ kuran bir başlık hakemin yanlış cümleyi geçirmesine yol açabilir; değer özgün metinde olduğu için cümle doğrulanmış görünür. Aşama 2 bu yüzden ayrı ölçülür ve ayrı onaylanır.

**Doğrulayıcıya dokunulmaz.** `PromptSource.text` ve `PromptSource.context` başlık taşımaz. `context` bugün cümledeki teknik adlara izin veriyor; başlık oraya girerse kanıt sayılmış olur, bu yüzden girmez.

Koruma testleri:
- yalnız başlıkta geçen değer, kod ya da ad cümlede geçerse cümle gizlenir;
- alıntı başlıktan yapılırsa "birebir değil" olur.

**Kod yeri** (yeni dosya için onay gerekir):
- **Yeni dosya** `src/visual_agent/ingest/context_header.py`: istem, sayfa gruplama, etiket denetimi, `python -m` ile belge kimliği alan giriş. Sayfa görüntüsü mevcut pypdfium2 ile, çağrı mevcut `JsonModel` ile; yeni bağımlılık yok.
- Var olan parçalar okunur, başlık eklenir, belge yeniden vektörlenir (`LazyIndexer.index`) ve parçalar yazılır. Okuma tekrarlanmaz (yeniden okuma yok).
- `DocumentProcessor`'a, yani yeni yüklenen belgelere bağlanması bu pilotta yok; ayrı karar.

## Maliyet tahmini

59 sayfa, ≈64 bin karakter.

| kalem | hesap | tahmin |
|---|---|---|
| sayfa başına | girdi ≈ 1,0k istem + 0,4k sayfa metni + 1,6k görüntü; çıktı ≈ 0,4k | ≈ 0,02 $ |
| üç belge | 59 sayfa | ≈ 1,2 $ |
| deneme (adım 1) | 6 sayfa × 3 deneme | ≈ 0,3 $ |
| ölçüm | aşama başına 56 koşu, ≈ 0,1 $ | ≈ 0,2 $ |
| **toplam** | | **≈ 2 $** |

Başlıklar bir kez yazılır; JSON çıktısı repo dışında saklanır. `--apply DIR` bu çıktıyı bugünkü denetimden geçirip model çağırmadan yazar. Cevap anı maliyeti aşama 2'de kaynak başına ≈ 30 token artar.

## Geri alma

1. **Başlamadan önce:** uygulama durdurulur; `data/visual_agent.db` ve `data/qdrant/` `data-yedek-baglam-20261212/` klasörüne kopyalanır (≈135 MB; `.gitignore`'da `data-yedek-*/`).
2. **Bozulursa (tam dönüş):** uygulama durdurulur, iki yol yedekten geri kopyalanır.
3. **Yedeksiz dönüş:** başlık ayrı bir alan olduğu için üç belgede `context_header` boşaltılır ve belge yeniden vektörlenir (`python -m visual_agent.ingest.context_header --clear DOC_ID …`, uygulama kapalıyken). Model çağrısı yoktur; 392 parça yerelde ≈ 1 dk.
4. **Kod:** commit geri alınır. Alanın varsayılanı boş olduğundan başlıklı kayıtlar eski kodla da okunur.
5. **Windows veri paketi değişmez;** iş yalnız Mac'te. Pakete girmesi ayrı karar.

## Bitti ölçütü

- Üç belge başlıklandı. Rapor: kaç başlık yazıldı, kaçı denetimde atıldı (gerekçesiyle), kaç parça başlıksız kaldı.
- Dondurulmuş setin bu üç belgeye ait soruları (14–25, Y1, Y2, Y4, Y5; 56 koşu) aşama 1 ve aşama 2 sonrası ölçüldü. Önce: bugünkü main turu (`olcum-20261212-10a-6f/main.jsonl`, aynı Mac). 14 ve 18B ayrıca yazılır.
- Her aşamada:
  - uydurma 0, uyarısız yanlış 0;
  - bu soruların cevaba ulaşanı main'den geri gitmez;
  - cevap süresi (toplam ve ilk doğrulanmış) p50 ve p95 main'den belirgin değişmez (fark ±%10 içinde).

## Girdiler

- `src/visual_agent/domain/document.py` (`Chunk`, `embed_text`)
- `generation/sources.py`, `generation/helpers.py` (`judge_message`, `JsonModel.read_image`)
- `apps/worker/indexing.py`, `catalog/repository.py` (parça yazma)
- Ölçüm araçları: `~/Downloads/va-denetim/v3/olcum-20261212-10a-6f/`

## Okunmayacaklar

Doğrulama, niteleyici ve hakem karar dosyaları (doğrulayıcıya dokunulmuyor); okuma ve OCR kararlarının bütünü; `_archive/`.

## Adımlar

1. **Deneme.**
   - Sayfalar: Bold s.6, s.15, s.16; A s.3, s.11; B s.15.
   - Üç kip: Opus metin, Opus görüntü + metin, Sol görüntü + metin.
   - Başlıklar elle okunur: doğru, yanlış bağ, denetimde atılan.
   - Kural: yanlış bağı 0 olan kipler arasında en çok doğru başlık yazan seçilir. Yanlış bağ her kipte varsa dur ve rapor ver.
2. Yedek alınır (geri alma 1).
3. Kod: alan, istem, denetim, giriş; koruma testleri önce kırmızı.
4. Üç belgede başlık yazılır ve rapor çıkarılır. Atılan başlıklar ayrıca listelenir.
5. **Aşama 1 ölçümü** (56 koşu). Önce/sonra; 14 ve 18B.
6. **Aşama 2:** kod ve ölçüm (56 koşu). Önce/sonra; aşama 1 ile ayrı ayrı.
7. code-reviewer, tek düzeltme turu. PR açılır, birleştirme ürün sahibinde. Karar kaydı ve 00 satırı ürün sahibinin onayıyla.

## Kontrol

- Bir aşamada uydurma ya da uyarısız yanlış çıkarsa o aşama geri alınır (geri alma 3) ve rapor verilir.
- Aşama 1 tutup aşama 2 tutmazsa yalnız aşama 1 önerilir.
- **Onay gereken kararlar:**
  - yeni model (Opus 5.5);
  - yeni dosya (`ingest/context_header.py`);
  - `Chunk`'a yeni alan;
  - aşama 2'de başlığın hakeme gitmesi;
  - 0066 alanının açılması;
  - üç belgenin parçalarına yazılması (okuma yok, ama veri değişiyor).

---

## #278'den taşınan notlar (2026-12-12)

**6f planı.** #279'un ikinci commit'iydi: `is_document_name` başlık kodunun bölümlerini tanır, "SS27" föy kapağını kaynakların başına eklemez. Ürün sahibi #279'u kapattı; yalnız ilk commit (10A koşul eki) #280 ile birleşti. 6f uygulanmadı. Planın tam metni `01-notlar` dalında, `git show 523f0f7:docs/01_aktif_gorev.md`. Ölçümü: `olcum-20261212-10a-6f/sonuc.md`; 14A/14B sonucu değişmedi.

### Rafa kalkan: ad eşleştirici (2026-12-12, ürün sahibi kararı)

**Karar:** rafa kalktı. Yerel `ad-eslestirici` dalı (`b70d6bb`, `1863029`, `7d1fd38`) gönderilmedi, PR açılmadı.
- Kazanç tek belge: Nike.
- Risk: gerçek Türkçe terimlerin bir ada çevrilmesi.
- Ana dalda "Mike" ile sorulan metal tespiti sorusu 8/8 "bulunamadı" çıktı; yanlış marka zaten ekrana gelmiyordu.

**Doğru yeri:** düzeltme, çeviriden sonraki İngilizce sorguya uygulanmalı. Bu iş ayrı parça olarak eklenmez; "sorgu aşamasının yeniden tasarımı" işine bağlanır. O iş ürün sahibinin planında duruyor, repoda henüz kaydı yok.

**Ölçüm (Mac; kayıt `~/Downloads/va-denetim/v3/olcum-20261212-ad-eslestirici/sonuc.md`):**
- **Çevrimdışı arama** ("What does Mike require for metal detection?"): Nike parçası ilk 8'de yoktu (0/8, ilk sırada RL), düzeltmeyle 1. sıraya çıktı. "Lacost" ile de aynı (ilk sürümde). Dondurulmuş setin ve UA sorularının 41 bozuk yazımında sıra değişmedi.
- **Hedefli ölçüm** (4 soru × 2 koşu, İngilizce ve Türkçe, ilk sürüm):
  - Ana dal 8/8 "bulunamadı".
  - Dalda Nike 3/4 doğrulanmış doğru cevap.
  - Dalda Lacoste için model 2 koşuda RL metnini yazdı; hakem 14/14 cümleyi gizledi.
  - Ekranda yanlış marka 0.
- **Tam set** (110 koşu, ilk sürüm):
  - Cevaba ulaşan 81 (taban 78), QM 28/28.
  - Uydurma 0, uyarısız yanlış 0.
  - Uyarılı yanlış 1 (18B1; o koşuda düzeltme yok, hakem gürültüsü).
  - 110 sorunun hiçbirinde ad düzeltilmedi.

**Bilinen riskler:**
- **Doğru yazılmış Türkçe terim bir ada çevriliyor.** Sözcük hiçbir parçada geçmiyorsa ve tek bir ada yakınsa düzeltiliyor. İnceleme turundan sonra da kalanlar:
  - Gramaj → Gramax
  - Japon → Japan
  - Estonya → Estonia
  - Rolex → Roles
  - Expel → Excel
  - Song → Hong
  - Grace → Trace
  - Nest → Nett
  - Univers → Universal

  Kök neden: Türkçe soru İngilizce belgeye sorulunca Türkçe sözcüklerin çoğu "dizinde yok" sayılıyor. Çeviriden sonraki İngilizce sorguda bu sınıf ortadan kalkar.
- **Lacoste sözlükten düştü.** Belge markayı neredeyse hep "LACOSTE" diye yazıyor; karışık harfli yazılış metinde yalnız bir kez geçiyor, e-posta adreslerinde küçük harfle geçiyor. İnceleme turu tamamı büyük yazılışı ad saymayınca sözlük yalnız Nike'ı tuttu; kural 2'nin istediği ikinci belge yok.
- **Kapatılan:** kod ve tablo adının tahminle düzeltilmesi (`OMAT` → OMATS, MATSHED → MATSCHED). Bu yalnız dalın ilk sürümündeydi; ana dalda ad düzeltme yok.

**Bilinen sınırlar:**
- Küçük harfle yazılan "mike" düzeltilmez.
- "Nayki" 3 harf uzak olduğu için düzeltilmez.
- Çok sözcüklü adlar ("Under Armor", "Ralf Loren") düzeltilmez.

### Teşhis notları (2026-12-12, kod yok; ayrıntı `~/Downloads/va-denetim/v3/teshis-20261212-*`)

- **Hakem, "sorulan şeyin değeri değil":**
  - Dondurulmuş sette, 0076 sonrası: 20 yanlış durdurdu, 7 doğru gizledi (hepsi 18B), 5 nötr.
  - 0076 öncesi: 76 yanlış durdurdu, 2 doğru gizledi.
  - Yanıldığı kalıp:
    - soru bir koşul taşıyor;
    - kaynakta koşul ile değerin bağı açık değil (not ayrı parçada, "above" göndermesi, OCR bozuk);
    - aynı yerde iki aday değer var.
  - 18B'de "until FW26" notu (parça :42) yerleşim parçasından (:41) ayrı.
  - Öneri: hakem değil parçalama. Kapsam notu yerleşimle aynı parçada taşınmalı (kural 8; yeniden işleme, ekibe sorulur). İstem gevşetme önerilmiyor.
- **10A, "bulunamadı":**
  - Sorunun kaynağı "Aksi belirtilmedikçe": `_ABSENCE_RE` + `_NEGATED` bu koşul ulacını yokluk iddiası sanıyor.
  - Tek cümlede `steps.py` erken `NotFound()` dönüyor, cümlenin sorunları günlüğe taşınmıyor.
  - 44 koşuda görüldü, hepsi soru 10. 7 koşu "bulunamadı" oldu, 37 koşuda cümle gizlendi.
  - Öneri: "-medikçe/-madıkça" olumsuzluk sayılmasın. Erken dönüş sorunları günlüğe yazsın. Kural 1'e dokunur, onay gerekir.
