# Kararlar: Ses

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Ses

### Yazıya çevirme: elevenlabs/scribe-v2 (bulut)
- **Ne zaman:** 0002. Eski pilotta faster-whisper small, yerel CPU kullanılıyordu (4,1 sn;
  turbo 13,8 sn, 5 cümle).
- **Neden:** 5 sentetik cümlede "M beden"i doğru duyan tek aday.
- **Yeniden düşünülür:** Gerçek konuşmacı ve atölye gürültüsüyle ölçülünce (açık notlar).

### Seslendirme: google/gemini-3.8-flash-lite-tts
- **Ne zaman:** İlk ses `#c5313b3`; `#b264b64` ile Gemini varsayılan oldu (0002). Eski pilotta Chatterbox vardı: CPU'da cümle başına
  12 sn – 1 dk, kabul edilemez bulundu (`SIMPLIFY.md`).
- **Neden:** Kullanıcı dinleyerek seçti. ElevenLabs daha hızlıydı ama daha az anlaşılır
  bulundu.
- **Not:** Ses saklanmaz. Ses yalnız sabit cümlelerden ve doğrulanmış cümlelerden
  üretilir.
- **TL "lira" okunur (2026-11-26, `ses-lira-ekleri`):** önceki okunuş "Türk lirası"
  iyelikli olduğu için eki doğru almıyordu ("TL'de" → "lirasıda", "TL'lik" → "lirasılık").
  "lira" ile ek ünlü uyumuna girer: "lirada", "liraya", "lirayı", "liralık", "liradır".

### Bitişik sayı seste okunmaz; değer ekranda kalır
- **Ne zaman:** 2026-11-20, `ses-bitisik-sayi` dalı; ürün sahibi kararı (gevşek a).
- **Kural (`voice/reading.py`, `_has_unreadable_number`):** Cümlede rakam taşıyan her sözcük
  sesin bütün okuduğu bir yazım olmalı: düz sayı, yüzde, aralık ("1-5"), işaretli sayı ("−5",
  "±0,5"), Türkçe binlik ("1.234,50") ya da kod (E050, ETK-3353). Değilse ("x1.500",
  "2,5x3,5", "M8x1,25", "27½", "190gm/m2", "3/8") cümle yerine "Değer ekranda gösteriliyor."
  söylenir. Dilden bağımsız.
- **Neden:** Bu yazımlar TTS'e olduğu gibi gidiyordu; TTS onları kendi yorumlayıp sayının bir
  parçasını okuyabilir (kural 1). Okuma kuralı yazmak ("x" çarpı mı adet mi, "12/08" tarih mi
  kesir mi) biçimden anlaşılmadığı için yanlış okuma riski taşır.
- **Arayüzün büyük değer kuralından farkı:** Yüzde, aralık ve işaretli sayı seste bugün doğru
  okunduğu için susturulmaz (arayüzde büyük gösterilmezler). Sıkı kural sınır setinde 97
  cümlenin 5'ini (A8 "1-5 yıl…") susturuyordu, gevşek kural 0'ını; ölçüm cevaplarının 31
  doğrulanmış cümlesinde 1'ini ("7ABC", değer değil).
- **Okuma düzeltmeleri (aynı dal):** "±0,5" artık "artı eksi sıfır virgül beş" (önce "artı
  eksi0,5" TTS'e gidiyordu); "°C" "santigrat derece" (önce "°ce").
- **Bilinen sınır:** bitişik yazılmış birimler ("−5°C", "5mm") ve rakamla başlayan beden kodları
  ("3XL") okunmaz, "Değer ekranda gösteriliyor." söylenir. Okunmalarına izin vermek ayrı karar
  ister (açık notlardan taşındı, 2026-11-22).

### Ses yalnız bellekte işlenir, diske hiç yazılmaz
- **Ne zaman:** 2026-12-09, `kucuk-duzeltmeler` dalı; ürün sahibi kararı. Açık notlardaki
  "ses yüklemesi geçici dosyaya düşebilir" maddesi (2026-12-08, ICM denetimi) kapandı.
- **Ne:** Kayıt `/api/transcribe`'a çok parçalı form yerine ham gövde olarak gider
  (`Content-Type` kaydın biçimi); sunucu akışı bellekte okur, 5 MB'ı aşınca okumayı keser
  (413). Starlette'in form ayrıştırıcısı 1 MB'ı aşan yüklemeyi geçici dosyaya taşıyordu; o yol
  artık kullanılmıyor. Sınır 5 MB kaldı.
- **Koruma testi:** `test_transcribe_keeps_a_recording_over_one_megabyte_in_memory` (2 MB kayıt,
  geçici dosya açılırsa test düşer); web: kayıt `Blob` olarak, form olmadan gider.

## Karar belgeleri

<a id="karar-0023"></a>

### 0023: Sesle söz kesme; eşik kullanıcının sesiyle kilitlenmez, halkaya basınca söylenen gönderilir
Tarih: 2026-11-22. Ürün sahibi kararı ve Mac'te elle deneme. Dal: `soz-kesme-esigi`.

**Sorun.** Sesli modda sistem konuşurken kullanıcı araya girince konuşma çoğu zaman durmuyordu. Söz kesme (`#dba91ee`, 9 Kasım) mikrofonu dinler; eşik en az 0,05 ya da duyulan en yüksek "yankının" 1,8 katıdır ve bunun üstünde 300 ms ses gerekir. Yankı engelleme açıktır (`echoCancellation`, `noiseSuppression`, `autoGainControl`).

**Ölçüm (Mac, dizüstü hoparlörü; geçici ölçüm satırı, silindi).** Sistemin kendi sesi mikrofonda en çok 0,035; kullanıcının sesi 0,10–0,27, hece aralarında 0,05'in altına düşüyor. İki ayrı kilitlenme ölçüldü:
- Eşiğin hemen altında kalan her an "yankı" sayılıp tepe değeri oluyordu. Kullanıcının hece araları eşiği üç dilimde 0,05'ten 0,494'e çıkardı; ses 0,275'te kaldı, söz kesilemedi.
- Turun ilk yarım saniyesindeki en yüksek ses "kalibrasyon" diye yankı sayılıyordu. O an sistem henüz konuşmuyor; duyulan sorunun son hecesiydi (0,08), eşik tur boyunca 0,144'e kilitlendi.

**Karar.**
- Yankı tahmini yavaş yükselir (50 ms'de aradaki farkın %5'i), hiç düşmez. Turun ilk yarım saniyesinde ne söz kesme sayılır ne yankı öğrenilir. 0,05 tabanı, 1,8 katsayısı ve 300 ms değişmedi.
- Açılış selamı da sesle kesilebilir (önceden dinlenmiyordu).
- Sistem sustuğu anda kullanıcı en az 150 ms'dir konuşuyorsa kayıt atılmaz, sözün tamamı soru olur (kısa cevapların sonunda ilk sözcükler kayboluyordu). Tur hatayla bittiyse uygulanmaz.
- Dinlerken ses halkasına basmak "bitti" demektir: o ana kadar söylenen, sessizlik beklenmeden gönderilir; hiçbir şey söylenmediyse yok sayılır. Sistem düşünürken ya da konuşurken basmak eskisi gibi susturur. "Bitti"nin hemen ardından gelen ikinci dokunuş (600 ms) soruyu iptal etmez.

**Sonuç.** Son denemede 7 turun 5'inde söz kesildi; kesilmeyen turun nedeni ikinci kilitlenmeydi ve ondan sonra düzeltildi. Son hâli elle bir kez daha denenmeli (bu kayıt yazılırken sonucu bilinmiyordu). Arayüz testleri 151 geçti.

**Kabul edilen risk (kod incelemesi, benzetimle).** Koruma tek bir cihazda ölçülen yankıya (en çok 0,035) göre ayarlı. Yankısı 0,05'in üstünde dalgalanan cihazda (yankı engellemesi zayıf tarayıcı, yüksek sesli harici hoparlör, tablet) sistem kendi sesiyle kendini eskisinden kolay keser: rastgele dalgalı yankıyla 200 denemede kendi sözünü kesme, tepe 0,07'de 1 → 12, 0,08'de 3 → 73, 0,10'da 18 → 190. Aynı cihazlarda cevabın son hecesinin yankısı "sistem sustuğu anda süren söz" sayılıp sistemin kendi cümlesi soru olarak sorulabilir. Eski "kalibrasyon" bu korumayı uygulamada zaten sağlamıyordu (ölçüm sistem konuşmadan yapılıyordu); kaybolan, eşiğin altında kalan her ana sıçrayan tahmindi. Atölyede ve tablette denenmeden pilot cihazı için geçerli sayılmaz.
