# Durum özeti (2026-12-02)

Ürün sahibi için iki sayfalık özet. Ayrıntı ve gerekçeler [kararlar.md](kararlar.md)'de, açık işler
[acik-notlar.md](acik-notlar.md)'de.

## Uygulama bugün ne yapıyor

- Fabrikanın iç belgelerine (kılavuz, ölçü föyü, kalite el kitabı, Excel, Word, SQL, Markdown) Türkçe ya
  da İngilizce soru sorulur; belge belirtmek gerekmez. Cevap kaynak sayfasıyla ve bölümüyle gelir;
  belirsizse (iki benzer model, iki revizyon) sistem hangisini kastettiğinizi sorar.
- **Yanlış değer gösterilmez:** cevaptaki her sayı, kod ve teknik ad kaynağın kendi alıntısında birebir
  aranır; tutmayan cümle gizlenir ("doğrulanamadığı için gösterilmiyor"). Taranmış ya da görsel
  içerikten okunan değer iki bağımsız okumada uyuşmazsa gizlenir; uyuşursa "Taramadan okundu" rozetiyle
  gösterilir ([0011](kararlar.md#karar-0011), [0027](kararlar.md#karar-0027), [0035](kararlar.md#karar-0035)).
- Taranmış sayfalar ve görseller Mac'te okunur, işlenmiş veri Windows'a paketle taşınır
  ([0015](kararlar.md#karar-0015)). Bulut yalnız veri saklamayan (ZDR) sağlayıcılarla; soru anında buluta
  yalnız soru ve ilgili parçalar gider.
- Sesli soru ve sesli cevap, takip soruları ("Peki XL?"), belge grupları (yüklerken seçilir), aynı adlı
  belgelerin ayrılması, İngilizce soruda İngilizce sunucu metinleri.

## Projenin başından bugüne ne değişti

- **Mimari:** eski pilotun yerine temiz yapı ([0001](kararlar.md#karar-0001)); Docker'sız yerel kurulum,
  SQLite ve tek süreç ([0003](kararlar.md#karar-0003), [0017](kararlar.md#karar-0017)); arama yerel bge-m3 +
  BM25, reranker yok; cevap modeli Gemma 4 26B (OpenRouter, ZDR); doğrulama yalnız kodla, LLM hakem yok.
- **Okuma katmanı:** önce ocrmypdf/RapidOCR; ölçümle PaddleOCR-VL + Tesseract'a geçildi
  ([0010](kararlar.md#karar-0010), [0011](kararlar.md#karar-0011)), eski yol kaldırıldı
  ([0028](kararlar.md#karar-0028)); bugün ikinci okuma Qwen3-VL, şekiller Qwen3-VL + Gemma ile okunuyor,
  tablolarda satır düzeyinde uyuşma ([0034](kararlar.md#karar-0034), [0035](kararlar.md#karar-0035)).
  2 Aralık'ta okuyucu tablolarının başlıkları (iki katlı başlık, bant, grup ara satırı) ve parçalama
  kuralları B2 setiyle düzeltildi ([0037](kararlar.md#karar-0037)).
- **Doğrulama kuralları:** sayı/kod/ad alıntıda birebir; birim kuralı; niteleyici denetimi
  ([0019](kararlar.md#karar-0019)); şablon satırının ürün değeri sanılmaması (Kural E); fark tablosu notu
  ([0029](kararlar.md#karar-0029)); "belgede yok" iddiası doğrulanmaz.

## Ölçülen sonuçlar

- **Taban setleri (üretilmiş belgeler, 40'ar soru):** taban 7 ve 11 40/40 ve 40/40 (2026-11-29);
  bugün (son kurallarla, canlı): taban 7 40/40, taban 11 39/40; doğrulanmış yanlış 0 (taban 11'de `dikim-revizyon-netlestir` iki revizyonu adlarıyla listeledi, netleştirme atlandı; 0004'ten beri bilinen).
- **313 değer (okuma planı setleri, sayfa görüntüsünden):** yanlış gösterilen 0 (2026-11-29 ve bugünkü
  her adımda). Bugünkü taban: set 1 doğru 104 / gizlenen doğru 30 / gizlenen yanlış 9 / okunamayan 7;
  set 2 doğru 120 / 17 / 7 / 19 (yeniden işleme 5 değeri açtı).
- **B2 seti (225 madde, gerçek belgeler):** hedef 110 maddeden doğru gösterilen 0 → 34, gizli 9;
  koruma ihlali 0, gerileme 0, doğrulanmış yanlış 0 (araç 1; aynı etiketli iki SL095 satırı, elle 0).
  Adım adım tablo: [0037](kararlar.md#karar-0037).
- **B2'nin 15 canlı sorusu (bugün, her biri bir kez, yeni sohbette):** doğru gösterilen 3 (6013448 HD015 16 1/2, RL Level 4 %95, 6013448 numune durumu), beklenen "bulunamadı" 1 ('Prototype 1' tuzağı), gizlenen 5, bulunamadı 6; yanlış gösterilen 0. RL soruları açılmadı: s.25'te ana okuma sütun düşürüyor, s.76/77 çok katlı başlık olduğu için güvenli yönde başlıksız.
- **RL ve Bold arayüz soruları:** 2026-12-01'de RL 12'de 6, Bold 12'de 5 doğru, yanlış 0; bugün (yeni
  sorular, 13): RL 6'da 1 doğru (Level 4 VQA ≥97%), 2 gizlenen, 3 bulunamadı; Bold 7'de 2 doğru, 1 kısmen (56mm sorusuna dört ayarın hepsi listelendi), 4 gizlenen; yanlış gösterilen 0.

- **İstem turu (C1 özgün ifade, B8 "TL", şekil parçası tanımı):** aynı gün eski ve yeni istemle ölçüldü;
  C1 ve B8 ikisinde de 5/5, taban setleri kötüleşmedi, ama yeni istemde D6'da doğrulanmış yanlış çıktı
  (eski istem 5/5 netleştirme). Birleştirilmedi ([0037](kararlar.md#karar-0037)).

## V2 listesi (ertelendi)

| Madde | Neden ertelendi |
|---|---|
| Okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak (RL s.25 Level 2–4) | Ana okumanın yapısını değiştirir; ayrı tasarım ve ölçüm ister |
| Grafik ve şekil içeriği okuma (çubuk grafikte değer–etiket bağı) | Ayrı tasarım; bugün şekil metni düz metin |
| Sesli modda gerçek konuşmacı, ortam gürültüsü, söz kesme eşiği | Gerçek kullanım olmadan ölçülemez |
| Departman bazlı yetki ve giriş | Sunucu ve dağıtım ekibin işi değil ([0036](kararlar.md#karar-0036)) |
| Görsel gösterme (cevapta şekil) | İlk sürüm kapsamı yalnız yazılı cevap |
| Belge sürüm yönetimi (eski/yeni sürüm birlikte) | Ayrı tasarım; gerçek kullanımda görülürse |
| Kesirleri okuyabilen ikinci okuma | Ölçülen alternatif yok ([0030](kararlar.md#karar-0030)) |
| Ham okuyucu çıktısının saklanması dışında okuma önbelleğinin sınırlanması | Disk büyümesi küçük; canlı belge sayısıyla bakılacak |
| Qwen3-VL için yedek ZDR okuyucu | Bugün devre açılmadı; seçenekler açık notlarda |
