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

### Varsayım notu önce okunur; varsayımlı cümle okunmaz
- **Ne zaman:** 2026-12-11, `v3-niteleyici-sade`
  ([0076](dogrulama-niteleyici.md#karar-0076)).
- Sorudaki kod cevabın kaynağında yoksa sesli modda önce not okunur, sonra kısmi cevap uyarısı.
  Varsayımlı cümle uyarılı olduğu için öbür uyarılı cümleler gibi okunmaz
  ([0068](dogrulama.md#karar-0068)).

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

### 0023: Cevabı yalnız halka durdurur; sesle söz kesme 2026-12-11'de kaldırıldı
Tarih: 2026-11-22 (eşikli söz kesme, `soz-kesme-esigi`); 2026-12-11 (söz kesme kaldırıldı, `ses-soz-kesme-kalkar`). Ürün sahibi kararı.

**Karar (2026-12-11).**
- Sistem konuşurken (açılış selamı ve cevap) mikrofon dinlenmez; kullanıcının sesi ya da hoparlörün yankısı cevabı kesmez. Sistem düşünürken ya da konuşurken halkaya basmak susturur ve dinlemeye döner.
- Dinlerken ses halkasına basmak "bitti" demektir: o ana kadar söylenen, sessizlik beklenmeden gönderilir; hiçbir şey söylenmediyse yok sayılır. "Bitti"nin hemen ardından gelen ikinci dokunuş (600 ms) soruyu iptal etmez. Önceki dinlemenin sonunda basılmış "bitti" sonraki dinlemeyi bitirmez.
- Ses ipucu: "Susmamı isterseniz halkaya basın." / "Tap the ring if you want me to stop."

**Neden kaldırıldı.** 22 Kasım'daki eşikli söz kesme (en az 0,05 ya da duyulan en yüksek yankının 1,8 katı, 300 ms; sistem sustuğu anda süren 150 ms'lik söz de soru sayılıyordu) tek bir cihazda ölçülen yankıya (en çok 0,035) göre ayarlıydı. Kod incelemesinin benzetiminde yankısı 0,05'in üstünde dalgalanan cihazda (zayıf yankı engellemesi, yüksek sesli hoparlör, tablet) sistem kendi sesiyle kendini kesiyor ve cevabın son hecesinin yankısı soru olarak sorulabiliyordu (200 denemede tepe 0,08'de 73, 0,10'da 190 kendi sözünü kesme). Atölyede ve tablette denenmemişti. Ekip sunumundan sonra ürün sahibi sesle kesmeyi kaldırdı. Eşik ölçümleri ve kod `547ff14` öncesi git geçmişinde.
