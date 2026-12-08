# Arşiv: yerini başka bir kararın aldığı kayıtlar

`docs/kararlar.md`'den birebir taşındı (2026-12-08, ICM taşıması). Canlı kararlar: [../kararlar/CONTEXT.md](../kararlar/CONTEXT.md).

## Eski `kararlar.md` girişi

# Karar kaydı

Bugüne kadar alınmış önemli kararlar: ne, ne zaman, neden, hangi durumda yeniden düşünülür.
Kararların tek kaydı bu dosya. Numarayla anılan karar belgelerinin (0001–0044) tam metni en
sonda: [Karar belgeleri](../kararlar/CONTEXT.md).

Yukarıdaki maddelerde numarayla anılan belgeler. 0001–0004 eskiden `docs/decisions/` altındaydı; sonrakiler doğrudan burada yazıldı.

## Kayıtlar

<a id="llm-hakem-yok"></a>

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

<a id="koyu-tema"></a>

### Tek açık tema; koyu tema kaldırıldı (geçersiz)
- **Durum:** Geçersiz. Yerini 2026-11-16'daki "Çalışma alanı düzeni" kaydı aldı (lacivert zemin,
  krem ve beyaz kartlar; aşağıda). Tarihsel kayıt olarak duruyor.
- **Ne zaman:** 2026-11-13, `arayuz-stil` dalı; ürün sahibi kararı.
- **Ne:** Yeni tasarım tek açık temada (açık gri zemin, beyaz kartlar, cam efekti yalnız
  çekmecelerde). İşletim sisteminin koyu tema tercihine uyan renkler silindi.
- **Neden:** Yeni tasarım tek temada sade kalsın; atölyede açık tema daha okunur.
- **Geri eklemek için:** Yeni bir gerekçe gerekir (ör. gece vardiyasında ölçülmüş bir okuma
  sorunu).

<a id="karar-0014"></a>

### 0014: Sınır seti turu kapandı; kilitli 8 soru artık görülmüş sayılır
Tarih: 2026-11-18. Ürün sahibi kararı.

**Tur.** Yüklü belgeler üzerindeki sınır seti (`evals/sinir_yuklu_belgeler.json`: 32 soru; birim, yanlış sütun, olumsuzlama, niteleyici) ile yürütülen tur. Bu turda giren kurallar: "belgede yok" iddiası doğrulanmış gösterilmez (#71); tekrarlanan cümlede rozet (#72); okuyucu yolunda form tabloları başlıksız, okunduğu gibi (#73); boş hücre "(boş)" (#75); soruda geçen sayısal model numarası belgeyi seçer (#76); kaynaklardan söz eden, değer taşımayan cümle doğrulanmış gösterilmez (#77); hücre sayısı uyuşmayan tablo başlıksız ve okuyucuya istekler tek tek (#78). Kurallar yalnız kilitli olmayan 24 soruyla geliştirildi.

**Kilitli set sonucu (8 soru × 5 koşu, #78 koduyla, kural 13 indeksi).** Yanlış 0; doğrulanmış gösterilen sayısız yanlış cümle 0. Koşu başına doğru / güvenli / yanlış: 7/1/0, 6/2/0, 6/2/0, 6/2/0, 6/2/0. A6, B2, B7, C4, D5, D8 beş koşuda da doğru. A3 bir koşuda doğru, dördünde güvenli (model kaynakta olmayan "cm" birimini ekledi; cümle gizlendi, kaynak satırı gösterildi). C7 beş koşuda da "bulunamadı".

**Ölçümün koşulu.** Bu ölçümde sorgu çevirisi 40 sorunun 40'ında süre sınırını (1,2 sn) aştı; arama özgün Türkçe soruyla yapıldı. C7'nin nedeni bu: beklenen parça özgün soruyla 11. sırada (modele 8 parça gider), İngilizce sorguyla 1. sırada. Aynı gün yapılan #78 ölçümünde de çeviri 134 sorunun 127'sinde düştü; bir gün önceki #77 ölçümünde 120 sorunun 11'inde. Yani bu sonuçlar çevirinin çalışmadığı koşulu ölçüyor; çeviri çalışırken sonuç daha kötü olmaz beklenir ama ölçülmedi.

**Karar.** Tur bu sonuçla kapandı. Kilitli 8 soru (A3, A6, B2, B7, C4, C7, D5, D8) artık görülmüş sayılır: cevaplarına bakıldı, bundan sonra kural geliştirirken kullanılabilirler ama kilitli ölçüm yerine geçmezler. Sonraki tur için yeni kilitli sorular yazılacak.

**Açık kalan.** Birim ekleme (A3, A4: istem kuralı var, model yine ekliyor); sorgu çevirisinin süre sınırı; D2 (fotoğrafta bölüm yok); D4 ve D6 (seçeneksiz netleştirme).

<a id="karar-0018"></a>

### 0018: Eski OCR yolu (ocrmypdf, RapidOCR) kalıyor
Tarih: 2026-11-19. Ürün sahibi kararı. **Tersine döndü: [0028](../kararlar/okuma-ocr.md#karar-0028).**

**Ne.** Görünür ama zayıf metin katmanlı sayfalar ve büyük görselli dijital sayfalar (`WEAK`, `SCANNED`) ocrmypdf ile, dijital sayfalardaki gömülü görseller RapidOCR ve Tesseract ile okunmaya devam eder; bu yol silinmez.

**Neden.** Bu (normal) bilgisayarda sayfa okuyucusu sayfa başına 50 sn ile 16 dakika arasında sürüyor (karar 0015); bu sayfaları okuyucuya göndermek pratik değil. Yüklü belgelerde bu türden sayfa şu an yok; eski yoldan kalan parça 0.

**Bilinen zayıflık.** Bu yolun ikinci okuma karşılaştırması okuyucununkinden gevşek (harf-rakam eşdeğerliği, rakamsız kod denetlenmiyor; mimari denetimi B2) ve gömülü görsel tablolarında başlık kayması koruması yok (B3). İkisi yeniden işleme turunun planında.

<a id="karar-0031"></a>

### 0031: Dondurma (2026-11-26)
Tarih: 2026-11-26. Ürün sahibi kararı. Dal: `dondurma-kaydi` (yalnız belge).

**Ne donduruldu.** Kod `main` `8b75044` (`8b750449e5ba920e6ce16a2a25aec3fc22be8275`). Bu kayıttan sonra gerçek belgeler gelene kadar `docs/` dışında dosya değişmez (`src/`, `apps/`, `tests/`, `evals/`, `pyproject.toml`, `uv.lock`, `ornek-belgeler/`, `.github/`); hata bulunursa düzeltilmez, kanıtıyla `acik-notlar.md`'ye yazılır. Kural sürümleri (`PAKET.txt`): pdf 26, office 26, image 17, spreadsheet 6, legacy_spreadsheet 6, sql 3, text 2, markdown 3. Uygulama verisi: 394 belge, 6.295 parça, "Eski kural" 0, "işlenemedi" 0. Veri paketi `va-veri-20261126.zip` (Mac'te, repo dışı), sha256 `acik-notlar.md`'de ("Windows'a veri gönderme").

**Güvenli bilinen sınırlar (yanlış değer gösterilmiyor).**
- **S1:** belge düğmesiyle seçilen 6026412'de beden aralığı "bulunamadı" dönüyor; şablon aralığı gösterilmiyor ("Belge düğmesiyle seçilen belgede her sayfada geçen öbek sıralama sorgusundan çıkar").
- **S2:** model renk hücresini alıntılamadığı için kumaş cümlesi Kural D ile gizleniyor (0019, "Kural D" ve "S2: istem denemesi").
- **S3:** "ön ağ" satırı ya kaynaklara girmiyor (sorgu çevirisi süre sınırı) ya da değeri iki okumada uyuşmadığı için gizleniyor ([0029](../kararlar/parcalama-ve-donusturme.md#karar-0029), [0030](../kararlar/okuma-ocr.md#karar-0030)).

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

**Açık riskler.** Sorgu çevirisinin 1,5 sn süre sınırı (S3'te 5 koşunun 4'ünde düştü); ikinci okumanın kesirleri onaylamayıp gizlemesi (0030); okuyucunun notunu okumadığı 4 fark tablosu (0029; 53 satırda fark değeri ölçü diye gösterilebilir); sentetik sette yanlış gösterilen oranı (set B %2,9; [0026](../kararlar/olcum.md#karar-0026), [0027](../kararlar/olcum.md#karar-0027)).

**Yeniden düşünülür.** Gerçek belgeler geldiğinde; dondurma ürün sahibinin kararıyla kalkar.
