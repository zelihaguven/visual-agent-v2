# Kararlar: Ölçüm

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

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

<a id="karar-0008"></a>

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

<a id="karar-0009"></a>

### 0009: Set A basılı taranamadı; ölçüm taranmış ve fotoğraflanmış benzetimle yapılır
Tarih: 2026-11-16. Dal: `set-a-benzetim`. Ekip set A'yı basıp tarayamadı; benzetimi kod üretir. Hiçbir okuyucu çalıştırılmadan donduruldu.

**Benzetim (`evals/render/imaging.py`, `degrade_set`, tohum 20261116).**
- Tarama: 30 sayfanın hepsi, 300 dpi gri; ±1,5° eğiklik, 0,4–0,8 piksel bulanıklık, Gauss gürültüsü (σ 6), kontrast 0,85–1,05. Belge başına bir PDF (`synN_tarama.pdf`).
- Telefon fotoğrafı: her sayfa türünden 2 sayfa (12 fotoğraf), ~220 dpi; masa zemini, köşelerde %3'e kadar perspektif (dönme dahil, tek dönüşüm), bir yandan gelen ışık (en karanlık yer %67), 0,6–1,0 piksel bulanıklık, gürültü (σ 8), JPEG kalite 70–85 (`synN_sM_foto.jpg`).
- Var olan düşük çözünürlüklü benzetim (yaklaşık 122 dpi; geliştirme setleri için) değişmedi; set A'nın 7–8,5 puntoluk yazısı için kullanılmadı.
- Aynı tohum aynı dosyaları verir (gürültü tohumdan türetilir, PDF tarihi sabit); 17 dosyanın sha256 özetleri testte. Dosyalar 31 MB olduğu için repoya girmedi; testteki özetlerle yeniden üretilir.

**Sınırlar (ölçüm raporunda yazılacak).** Gerçek kâğıt, gerçek tarayıcı ve gerçek telefon değil: kâğıt dokusu, mürekkep yayılması, katlanma, gölge, odak dışı bölge, kamera bükülmesi ve renkli gürültü yok; bozulmalar düzgün ve tek tip. Sonuçlar gerçek taramaya göre iyimser olabilir. Karar kuralı (0008) değişmeden uygulanır.

<a id="karar-0014"></a>

### 0014: Sınır seti turu kapandı; kilitli 8 soru artık görülmüş sayılır

Arşivde: [_archive/kararlar-eski.md](../_archive/kararlar-eski.md#karar-0014). Canlı bir karar dayanak göstermiyor (ürün sahibi kararı, 2026-12-08).

<a id="karar-0022"></a>

### 0022: Eski OCR yolunun (gömülü görsel) set A ölçümü; eşikler ölçümden önce belirlendi
**Tarihsel kayıt:** yol [0028](okuma-ocr.md#karar-0028) ile kaldırıldı; `legacy_ocr` işareti ve `evals/run_embedded_images.py` silindi (koşucu git geçmişinde).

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

<a id="karar-0039"></a>

### 0039: Çalışma kuralları ve üç ölçüm seti (ürün sahibi, 2026-12-04)
- **Doğrulama kuralı ekleme:** yeni doğrulama kuralı ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (bir giren bir çıkar; CLAUDE.md, "Kod hijyeni").
- **Yeniden işleme:** oturum başına en çok bir; kural değişiklikleri önce önbellekten ölçülür (CLAUDE.md, "Harcama ve indeksleme").
- **Üç set (CLAUDE.md, "Ölçüm"):** okuma = B2 + 313 değer (her kural değişikliğinde, önbellekten, ücretsiz); cevap = taban 7 ve 11 + 13 arayüz sorusu (oturum başına bir kez, yeniden işlemeden sonra); kapanış = elle 11 soru (sürüm sonunda).
- **Arşivlenen setler** (2026-12-04'te [0043](#karar-0043) ile değişti: koşulmayan setlerin dosyaları ve dondurma testleri silindi; aşağıdaki cümle o günkü durumdur) (dosyaları ve dondurulmuş testleri kalır, koşulmaz): sınır seti (`evals/sinir_yuklu_belgeler.json`; betiği `evals/sinir_seti.py` cevap setini koşmak için kalır), belge düğmesi seti, hakem seti, okuma seti A/B (`evals/ocr_score.py`, `evals/ocr_truth.py`), FastReact soruları.
- **313 değer puanlayıcısı, R2 değişti:** `evals/okuma_puan.py` iki veri durumunu karşılaştırma aracıdır (`--taban` ile madde madde açılan ve gizlenen); 29 Kasım elle puanlamasının toplamlarını vermesi aranmaz (karşılaştırma tutmadı: [okuma-planlari.md](../okuma-planlari.md), "Puanlayıcı"). Sınır: etiket bağını ölçmez (o B2'de); bir değer sayfada başka satırda işaretsiz geçiyorsa "gösterilen" sayılır. Doğrulaması tutarlılık: aynı veriyle iki koşunun farkı 0 madde.
- **Depo herkese açık kalır** (ürün sahibi kararı, 2026-12-04): gerçek belgeler, okuma önbelleği, gizli ölçüm setleri ve veri paketleri repoya girmez; notlar ve kararlar ölçüm için gereken değerleri içerebilir.
- **Şimdi değil:** K2 (bağ denetimlerinin birleşmesi), K3 (belirsiz işaretin hücre düzeyine inmesi), K4 (başlık yollarının ızgarada toplanması). K3 ve K4 aynı gece ürün sahibi kararıyla açıldı ([0040](surec-ve-turlar.md#karar-0040)); K2 2026-12-04'te Windows'ta kapandı ([0041](dogrulama.md#karar-0041)).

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

<a id="karar-0062"></a>

### 0062: Cevap seti hakemli ölçülür (hakem cevabı önbellekte); Kural E ölçümü: çıkarılamaz (2026-12-08, Windows, `hakem-onbellek`; ürün sahibinin isteği)

**Ürün sahibinin kararları (2026-12-08).**
- Cevap seti (taban 7 ve 11) hakemli ölçülür: önbellek bir kez ücretli yenilenir, hakem cevabı da önbelleğe girer, sonraki koşular ücretsizdir.
- CLAUDE.md'den silinen "Rozet" maddesi silinmiş kalır ([0061](hakem.md#karar-0061)).
- Ekibe devredilenlere: hakem sağlayıcısı çökerse sistem değer göstermez; acil durumda `VA_JUDGE_MODEL` boş verilir.

**Kod.**
- Hakem isteği ölçümün cevap önbelleğinden (`evals/answer_cache.py`) zaten geçiyordu; anahtar istek gövdesinin özeti, yani model, istem, soru, cümle, alıntılar ve kaynaklar. Önbellekteyse istek gitmez.
- Çevrimdışı koşuda (`--offline`) önbellekte olmayan hakem cevabı artık açık hata: `JudgeNotCached` ("hakem önbellekte yok (soru …)"); cümle sessizce "hakem: hata" ile gizlenmiş sayılmaz. `evals.run_questions` ve `evals.run_documents` her sorudan sonra denetler.
- Ölçümde hakemin süre sınırı 30 sn (`build_ask_deps(..., judge_limit_seconds)`; uygulamada 2,5 sn değişmedi). Neden: süresi aşan çağrı önbelleğe yazılmaz; 2,5 sn sınırıyla yenileme koşusu ile önbellekten koşu ayrışırdı. Ölçüm hakemin kararını ölçer, süresini değil; süre aşımı gizlemeleri uygulama günlüğünden izlenir.
- Test: önbellekte varsa istek gitmez; yoksa çevrimdışı koşu açık hata verir. Testler 2434 geçti, 17 xfail.

**Taban 7 ve 11 koşulamadı (Windows).** Üretilmiş setlerin çalışma klasörü (`chunks.json`, indeks) ve cevap önbelleği bu makinede yok; önceki koşular Mac'te. Burada koşmak setlerin taranmış sayfalarını ve fotoğrafını yeniden okutmayı gerektirir (yeniden okuma; ekip açıkça istemedikçe yapılmaz). Yenileme ve ardından `--offline` koşusu Mac'te yapılacak; kabul (yanlış gösterilen 0; hakemin gizlediği doğru cümle vaka vaka; 40/40'tan düşen her soru) o koşuda ölçülür. Açık notlarda.

**Kural E ölçümü (yalnız ölçüm, repo dışı; Terra, bütün kaynaklarla, cümle başına bir çağrı; uygulamadaki istem).** Soru: Kural E ([0032](dogrulama.md#karar-0032); şablon satırı, "önekli etiketin değeri öneksiz etiket diye sunulmuş") kapalı varsayılsa hakem aynı cümleleri veto ediyor mu?

- **Kural E'nin gizlediği 7 vaka: 6/7.** Veto: 2181, 2186, 2466, 2530, 2562 (2530 ile aynı girdi), 2594. **Kaçan: 2598** ("6013448 için beden aralığı XS-5XL'dir."; hakem: "Beden aralığı kaynakta ürünün ölçüm tablosuyla eşleşiyor."). Aynı cümleyi başka kaynak sırasıyla (M2697) veto etti.
- Günlükte Kural E'yi tetikleyen bütün cümleler: 16 günlük kaydı, 10 ayrı girdi; veto 9/10 (kaçan yine 2598). Öbürleri: W2725 ve M2686, M2701, M2735, M2780, M2781 (aynı girdi; ölçüm 3'te veto), M2696, M2697, 2934.
- Kural E'nin geçirdiği, "Size Range" / "Actual Sizes" / "Chart Size Range" alıntılı gösterilen cümleler: 10 ayrı girdi. Geçen 7 (hepsi doğru). Veto 3: 2193–2197'nin "The apparel chart size range is XS-5XL." cümlesi (doğru veto; bilinen gösterilmiş yanlış, Kural E geçiriyor) ve "Size Range" sorusuna "Actual Sizes XS-4XLT" diyen iki cümle (2530, 2562; [0059](hakem.md#karar-0059)'da "tartışmalı" sayıldı). Gerçek yanlış veto 0.
- **Sonuç: Kural E çıkarılamaz** (ölçüt 7/7 ve yanlış veto 0; 6/7). Kural E ile hakem birbirini tamamlıyor: hakem Kural E'nin geçirdiği "apparel chart size range" biçimini yakalıyor, Kural E hakemin kaçırdığı 2598'i. "Bir giren bir çıkar" için hakemin ürün sahibi istisnası sürüyor; çıkarılacak kural adayı yok.
- Maliyet 0,021 $ (11 yeni çağrı; 9 girdi ölçüm 3'te aynı istemle ölçülmüştü, yeniden çağrılmadı).
- **Ölçümde hakemin süre sınırı (ürün sahibi, 2026-12-08):** 30 sn kalır; her koşuda uygulamanın sınırını (2026-12-10'a kadar 2,5 sn, sonra 4 sn; [0075](hakem.md#karar-0075)) aşan hakem çağrısı sayısı ayrıca raporlanır.

<a id="karar-0065"></a>

### 0065: Mac oturumu (V2): hakemli taban 7 ve 11 kuruldu; iki okuma denemesi düştü, yeniden işleme yok; 33 V2 sorusu ve 13 arayüz sorusu hakemli ölçüldü (2026-12-09, Mac, `mac-oturumu-v2`; ürün sahibinin planı)

**Adımlar.**
- **1, hakemli taban 7 ve 11:** çevrimiçi 40/40 ve 40/40, yanlış gösterilen 0, yanlış ret 0; hakem 26 + 26 çağrı, veto 0, hakemin gizlediği doğru cümle 0; 2,5 sn'yi aşan hakem çağrısı set 7'de 0, set 11'de 2 (en uzun 3,63 sn; uygulamada gizlenirdi). `--offline` koşu soru başına aynı. Maliyet ≈ 0,067 $.
- **2, belirsiz işaret hücreye bağlı:** iki incelemede kural 1 açığı, geri alındı ([0063](dogrulama.md#karar-0063)).
- **3, form satırları:** iki incelemede kural 1 açığı, geri alındı ([0064](parcalama-ve-donusturme.md#karar-0064)).
- **4 ve 6 atlandı** (01: "İkisi de düşerse adım 4 ve 6 atlanır"). Yeniden işleme yok, `data/` değişmedi; Windows paketi `va-veri-20261205.zip` geçerli kalır.
- **7, başlık onayı (tek soru B2):** V2'de yapılır, ayrı görev (ürün sahibi, 2026-12-09). B2 bugün de bulunamadı (2724): s.12'deki doğru parça "2 NEEDLE DISTANCE | 8mm → 9mm | 10mm → 11mm | …" 3S genişliği sütun başlığını taşımıyor; tablonun başlığı okumada onaylanmıyor. İş yalnız bu soruyu etkiliyor. (Yerini aldı: aşağıda "Başlık onayı", V2 dışı.)

**Adım 5 (uygulama yolundan, WEB_PORT=8090, her soru yeni sohbette, bağlamsız; günlük 2697–2768).**
- B2 ve 313 değer `data/` üzerinde ana dalla madde madde aynı (B2 gösterilen yanlış 2, koruma ihlali 0, gerileme 0; set 2 gösterilen 141).
- Taban 7 ve 11 çevrimiçi (adım 1'in önbelleğiyle; set 7'de 1 soru önbellekte yoktu, canlı): 40/40 ve 40/40, yanlış gösterilen 0; hakem 26 + 26 çağrı, veto 0, 2,5 sn'yi aşan 0.

  | 33 V2 sorusu | 8 Aralık tabanı | 9 Aralık |
  |---|---|---|
  | Doğru gösterilen | 9 | 11 |
  | Yanlış gösterilen | 0 | 0 |
  | Hakem çağrısı / veto / süre aşımı | — | 11 / 0 / 0 |

  - Yeni gösterilen (hepsi tabandaki ham değerle aynı): F13 (Black), F15 (34), R3 (32), B1 (1mm -2mm). F13, F15 ve R3'ü [0055](cevap-modeli.md#karar-0055) açtı (tablo satırı alıntısı 150 → 600 karakter, `7232be8`); taban (`9c07460`) ondan önce koşulmuştu. B1 tek koşuda geçti (aşağıda, "Tanı").
  - **Düşen 2:** F14 ("140.0000"; "cümlede kaynakta yazmayan birim" ile gizli) ve F18 ("25"; "OCR değeri belirsiz" ile gizli). Okuma tabandan bu yana değişmedi; doğrulamada kesik alıntı hoşgörüsü (0055) ve hakem (0058–0061) değişti, ikisi de F14 ve F18'in gerekçesine dokunmuyor; cevap istemi ve şeması değişti (0055). İkisi 0055'in ölçümünde ve 0054 koşusunda eski istemle de gizlenmişti; taban tek koşuydu (aşağıda, "Tanı").
  - Öbür 27 soru tabanla aynı sonuç türünde (gizli, netleştirme, bulunamadı).

  | 13 arayüz sorusu (üçer kez) | `hakem-ac` (0061) | 9 Aralık |
  |---|---|---|
  | Doğru gösterilen soru | 8 | 8 (RL1, RL2, RL5, RL6, B3, B5, B6, B7) |
  | Yanlış gösterilen | 0 | 0 |
  | Hakem çağrısı / veto / süre aşımı / hata | 25 / 1 / 0 / 0 | 23 / 1 / 2 / 0 |
  | İlk rozet, medyan / p95 (sn) | 4,32 / 5,73 | 3,48 / 4,54 |

  - Veto 2737 (B2, 1. koşu): dört ayarı birden sayan cümle; 3174 ile aynı doğru veto.
  - **Süre aşımı 2, ikisi de doğru cümle gizledi:** 2738 (B3, "12") ve 2754 (B6, "color migration"; aynı cümle OCR işaretiyle de gizliydi). İki soru öbür koşularda gösterildi, soru sayısı değişmedi.
  - RL4 üç koşuda da "cümlede kendi alıntısında olmayan sayı" ile gizli (0061'deki gibi); RL3 üç koşuda "OCR değeri belirsiz, hücre bağı"; B2 iki koşuda bulunamadı.
- Cevaplanan 57 sorunun 19'unda "OCR değeri belirsiz" ile gizlenen cümle var. Çeviri düşmesi 0. Uygulama günlüğünde ERROR ve 429 yok (tek WARNING: HF_TOKEN uyarısı).
- **Kabul:** yanlış gösterilen 0: tuttu. Doğru gösterilen sayı gerilemedi (9 → 11, 8 → 8); soru bazında F14 ve F18 düştü.
- **Maliyet:** oturumun bulut toplamı 0,179 $ (sınır 1,50 $); adım 5 ≈ 0,104 $ (72 cevap ve taban yenilemesi). Yeniden işleme ve yeniden okuma yok.
- **Süreç notu:** 01 "adım 5'ten önce kalan bütçe ve tahmin yazılır" diyor; kalan bütçe (1,42 $) ve tahmin ölçümden önce yazılmadı, ölçümden sonra raporda yazıldı.
- Repo dışı: 33 sorunun tabanı `~/va-denetim/v2/taban-20261208.json`; adım 5 çıktıları oturumun geçici klasöründe, günlük kayıtları `data/visual_agent.db`'de (2697–2768).

**Tanı: doğrulamada kaybolan cevaplar (2026-12-09, Mac, `tani-alinti-dogrulama`; kod yok, API çağrısı yok; ürün sahibinin isteği).** Kaynak: 9 Aralık günlüğü (M, Mac) ve 8 Aralık için taban dosyası ile 0055'in "gerçek tanı" satırı (W, Windows günlüğü; numaralar Mac'tekiyle çakışır). **Tutmayan ölçüt:** Windows günlük dökümü gelmedi; W sütununda modelin alıntı metni yok, yalnız günlükteki gizleme gerekçesi var ("iki koşu yan yana" tutmadı). Doğru parçanın metni `data/`'dan; M'deki her kayıtta kaynak listesindeki `text_sha256` ile aynı. Tabanda hakem yoktu.

| Vaka | 8 Aralık (W, istem 0055 öncesi) | 9 Aralık (M) | Doğru parça (M; W'de aynı sıra) | Fark | Küme |
|---|---|---|---|---|---|
| F8 beyaz gövde kumaşı | gizli: varyant hücresi alıntıda değil (W2709; alıntı 150'de kesik, 0055) | bulunamadı (M2704); 0055 ölçümünde 3/3 seçeneksiz netleştirme | 1. sıra; KNT-226131 ve "100: White" hücresi var; "gövde" karşılığı yok, en yakın hücreler "Location: A" ve "Usage: ALL UNLESS NOTED" | 0055 sonrası model satırı gövde kumaşı saymıyor | 1, sonra 6 |
| F13 TT-100157, 001 | gizli: cümlede alıntıda olmayan sayı "001" (W2714; kesik) | gösterildi; alıntı satırın "Material Details" değerinden sonuna (M2709) | 1. sıra; hücre tam | 0055 | 1 |
| F15 Tall inseam MD | gizli: alıntı "4XL: 3"te kesik (W2716) | gösterildi; alıntı "Description"dan satır sonuna (M2711) | 1. sıra; tam | 0055 | 1 |
| R3 501+ Measurement | gizli: alıntıda olmayan sayı "32" (W2722; kesik) | gösterildi; iki hücre (M2717) | 1. sıra; tam | 0055 | 1 |
| B3 72mm Suggestion #4 (V2 B3 ve arayüz B4 aynı soru) | gizli: alıntıda olmayan sayı "4" (W2730) | M2725: aynı gerekçe, alıntı yalnız "Insert block panel width = 82mm". M2739, M2752, M2765: etiket alıntıda (parçanın tamamı), gizli: OCR belirsiz "18", "5", "9" (M2739'da ayrıca alıntı birebir değil) | 2. sıra; şekil parçası: değer satırı, araya dört sayı satırı, "Suggestion#4" beşinci satırda; parçanın belirsiz işaretleri "18", "5", "9" | etiket alıntıya girince bu kez şekildeki belirsiz sayılar gizliyor | 2 |
| B1 3S dikiş payı | gizli: alıntılar farklı kaynaklardan birleştirilmiş (W2728) | gösterildi (M2723): model iki ayrı öğe yazdı; aynı soru arayüzde 3/3 aynı gerekçeyle gizli (M2736, M2749, M2762) | #22 1., #27 2. sıra; #22 cümleden sonra sayfa altbilgisini taşıyor | modelin öğeyi bölüp bölmemesi | 3 |
| F14 looper ipliği | gösterildi (kısmi; taban: "iki cümleden biri gizli (140 alıntıda yok)") | gizli: kaynakta yazmayan birim "140 m" (M2710) | 1. sıra; tam; "/m" malzeme adının sonunda, Qty hücresinde değil | model değere "m" ekledi | 4 |
| F18 Chest Width LG | gösterildi (iki parça cümle) | gizli: OCR belirsiz "-1", "-1 1/2" (M2714); alıntı "Description"dan satır sonuna, tolerans hücreleri dahil | 1. sıra; tam; belirsiz işaret tolerans hücresinde, "LG: 25" kesin | belirsiz hücre alıntıya girdi | 5 |
| M2738 B3 arayüz (SPI 12) | — | hakem süre aşımı (2,5 sn); cümle ve alıntı birebir aynı girdi M2751 ve M2764'te 1,49 / 1,73 sn'de geçti | 1. sıra | yalnız hakem süresi | 7 |
| M2754 B6 arayüz (color migration) | — | iki cümleden biri OCR belirsiz ("3", "BLOCK", "COLOR"; #57 Color Block parçası), öbürü (#67'den alıntı) hakem süre aşımı; aynı alıntılı cümle M2741 ve M2767'de başka yazımla 1,47 / 1,49 sn'de geçti | #67 1. sıra | yalnız hakem süresi; gösterilebilecek tek cümle gizlendi | 7 |

F14 ve F18, 0055'e göre 0054 koşusunda eski istemle de gizlenmişti (W2759, W2763; hangisinin hangisi olduğu burada doğrulanamıyor).

**Kümeler (10 vaka; günlük kaydı sayısı parantezde).**
1. **Alıntı şema sınırında kesik** (F8, F13, F15, R3; 4 W): kök neden alıntı şemasının 150 karakter sınırı. 0055 ile kapandı; F13, F15, R3 0055 ölçümünde 3/3 ve bugün gösterildi. Öneri yok.
2. **Şekil parçasında etiket ayrı satırda ve parça belirsiz sayı taşıyor** (B3; 1 W + 4 M): model etiketi almayınca "cümlede alıntıda olmayan sayı" (W2730, M2725), parçanın tamamını alınca şekildeki "18", "5", "9" belirsiz işaretiyle gizleniyor (M2739, M2752, M2765). Kök neden parça bağlamı (kural 8): etiket, değer ve şeklin öbür sayıları tek parçada yalnız satır sırasıyla bağlı. Öneri: okumada şekil bloğunun etiket–değer bağı; yeniden işleme ister, **ekip kararı**. İstemle "kullandığın etiketi de alıntıla" bu soruyu açmaz (üç koşuda etiket alıntıdaydı); benzeri 26 Kasım'da da etkisiz kalmıştı (cevap-modeli.md, `s2-niteleyici-alinti`).
3. **Aynı cümle iki parçada, alıntı metinleri farklı** (B1; 1 W + 3 M): #22 cümleden sonra sayfa altbilgisini taşıyor; model bir alıntıya altbilgiyi katınca tekrarlanan alıntı yolu (`_single_source_items`, alıntılar birebir aynı olmalı) devre dışı, öğe "birleştirilmiş" sayılıyor. Kök neden parçadaki altbilgi. Öneri: her alıntı cümleyi kendi kaynağıyla tek başına doğruluyorsa alıntı metinleri farklı olabilir; gizlemeyi azaltır, kural 1, **ekip kararı**. Alternatif okumada altbilgiyi ayırmak; yeniden işleme ister, **ekip kararı**.
4. **Değere birim ekleme** (F14; 1 M): istem "değere birim EKLEME" diyor; model "/m"yi değere taşıyor. Doğrulama doğru gizliyor. Çözüm yalnız istemde: **ekip kararı**; ayrıca öneri yok.
5. **Belirsiz hücre alıntıya giriyor** (F18; 1 M): değer kesin, işaret aynı satırın tolerans hücresinde. Eski istemle de oluyordu (0054); 0055'in uzun alıntısı sıklığını artırdı (0055: "F18 türü gizleme uzun alıntıyla artar"). Asıl yol okumada (hücreye bağlı işaret; 0054, 0063 denendi, geri alındı). Öneri: istemde alıntıyı "değerin hücresi ve satır adı" ile sınırlamak; etkisi belirsiz, küme 1'i geri açabilir; cevap istemi, **ekip kararı**.
6. **Doğru parça 1. sırada, model cevap vermiyor** (F8, 0055 sonrası; 1 M): parçada "gövde" karşılığı yok, en yakın "Usage: ALL UNLESS NOTED" (çıkarım: model satırın gövde kumaşı olduğunu çıkaramıyor). Kural 8'in açık işi; öneri yok.
7. **Hakem süre aşımı** (2 vaka, 2 M): aynı alıntı öbür koşularda 1,5–1,7 sn'de geçti. Bugünkü uygulama çağrılarında 34'te 2; önceki ölçümlerde 36'da 1 ve 25'te 0 (hakem.md); 0065'in 1. adımında (30 sn sınır) 52'de 2 çağrı 2,5 sn'yi aştı, en uzunu 3,63 sn. Kök neden sağlayıcı gecikmesi. Öneri: süre aşımında bir yeniden deneme (bekleme ve hakem çağrısı başına ≈0,0025 $ ekler); sınırı 3 sn'ye çıkarmak 3,63 sn'lik çağrıyı da kaçırırdı. Hakem sınırı ürün sahibi kararı (hakem.md, 0059–0061): **ekip kararı**; cevap istemine dokunmaz.

**Sonuç.** En büyük küme (1, dört vaka) 0055 ile zaten kapanmış; bu turda gösterilen 11 sorunun üçü ondan. Açık kalan altı küme (2–7) var; küme 7 iki vaka, öbürleri birer vaka, ama B3 sorusu bugün dört koşunun dördünde, B1 arayüzde üçünde de kayıp. Beş kümenin (2, 3, 4, 5, 7) çözümü ekip kararı ister: 4 ve 5 cevap isteminde, 2 ve 3 okumada (yeniden işleme), 3'ün öbür seçeneği kural 1 gevşetmesi, 7 hakem ayarı. Küme 6 kural 8'in açık işi.

**Ürün sahibinin kararları (2026-12-09, tanıdan sonra).**
- Küme 2 (B3, şekil parçasında etiket–değer bağı): V2 dışı, "Grafik ve şekil içeriği" maddesine bağlı ([açık notlar](../acik-notlar.md), "V2 dışı").
- Küme 3 (B1): ne kural 1 gevşetmesi ne altbilgiyi ayırma; V2 dışı ([açık notlar](../acik-notlar.md), "V2 dışı").
- Küme 4 ve 5 (F14 birim, F18 belirsiz hücre): kapandı, yapılmayacak: cevap istemine dokunulmaz; bilinen sınır ([açık notlar](../acik-notlar.md), "Cevap ve doğrulama").
- Küme 7 (hakem süre aşımı): kapandı, yapılmayacak: yeniden deneme eklenmez; izleme listesinde kalır ([açık notlar](../acik-notlar.md), "Gerçek belgelerde izlenecekler"). Yeniden açılma koşulu: elle kapanış setinde yine görülürse yeniden konuşulur.
- Windows günlük dökümü getirilmeyecek; tanı olduğu gibi kalır ("iki koşu yan yana" ölçütü tutmamış olarak).

**Başlık onayı (tek soru B2): V2 dışı (ürün sahibi, 2026-12-09; adım 7'deki "V2'de yapılır" kararının yerine).** Plan iki seçeneği karşılaştırdı; B seçildi. Dal `baslik-onayi-plan` (uç `edbcab6`) uzakta kayıt, PR yok.
- **Tanı (önbellekten, kod yok):** Bold s.12'de birincil okuma (PaddleOCR-VL) tablonun altındaki notu başlığa fazladan hücre olarak sokmuş ("TOTAL 3S WIDTH | 48mm | 56mm | 64mm | Applicable unit: FW26 | 72mm", 6 hücre); ikinci okuma (Qwen3-VL) başlığı 5 hücre okumuş. İki engel: (1) başlığın her hücresinde rakam var, `_first_row_is_header` yapıdan başlık kanıtı bulmuyor; (2) fazla hücre yüzünden başlık ikinci okumayla eşleşmiyor (parça #28 belirsiz işaretli). Konumla kabul edilse 14mm → 15mm "Applicable unit: FW26" adını alırdı (kural 1).
- **A reddedildi (V2 için; yeniden açılma koşulu B'de):** okumada iki yeni yol (ikinci okumayla birincilin fazla hücresini atmak; ikinci okumayla onaylı rakamlı başlık). Gizlemeyi azaltır; başka bir tabloda yanlış hücre atılır ya da değer satırı başlık sayılırsa değer yanlış sütun adıyla doğrulanmış gösterilir ve doğrulayıcı bunu yakalamaz (kural 1); 0042 ile ilişkisi açık, "bir giren bir çıkar" için çıkarılacak kural yoktu; 0040'ın kaldırdığı türden bir yolu geri getirir; "V2 dışı" madde 8'in aynası; 32–33 belgenin yeniden işlenmesi, cevap seti ve yeni Windows paketi ister.
- **B (seçildi):** değişiklik yok. B2 "bulunamadı" kalır (gizleme yönünde); 56mm "14 ve 7" riski s.6'nın belirsiz işaretiyle ve hakemle kapalı kalır. Yeniden açılma koşulu: başka belgelerde de aynı türden (birincil okumanın başlığa soktuğu fazla hücre ya da rakamlı başlık) en az iki tablo (kural 2).
- **Kapsam:** karar yalnız B2 / Bold s.12'deki başlık onayını kapsar. [0042](surec-ve-turlar.md#karar-0042)'nin "başlık yoluna dokunulmaz" maddesinin okumadaki başlık yolunu kastedip kastetmediği açık kalır; gelecekte bu yol önerilirse önce o netleştirilir.
