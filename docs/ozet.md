# Durum özeti (2026-12-04)

Ürün sahibi için iki sayfalık özet. Ayrıntı ve gerekçeler [kararlar.md](kararlar.md)'de, açık işler
[acik-notlar.md](acik-notlar.md)'de. Belge içeriğinden yalnız değerler yazıldı.

## Uygulama bugün ne yapıyor

- Fabrikanın iç belgelerine (kılavuz, ölçü föyü, kalite el kitabı, Excel, Word, SQL, Markdown) Türkçe ya da
  İngilizce soru sorulur; belge belirtmek gerekmez. Cevap kaynak sayfası ve bölümüyle gelir; belirsizse (iki
  benzer model, iki revizyon) sistem hangisini kastettiğinizi sorar. 399 belge, 8.251 parça.
- **Yanlış değer gösterilmez:** cevaptaki her sayı, kod ve teknik ad kaynağın kendi alıntısında birebir aranır;
  tutmayan cümle gizlenir. Taranmış ya da görsel içerikten okunan değer iki bağımsız okumada uyuşmazsa gizlenir;
  uyuşursa "Taramadan okundu" rozetiyle gösterilir ([0011](kararlar.md#karar-0011),
  [0035](kararlar.md#karar-0035)). Ölçü föylerinde kesirler iki okumada uyuşmazsa üçüncü okuma karar verir.
- Taranmış sayfalar Mac'te okunur, işlenmiş veri Windows'a paketle taşınır ([0015](kararlar.md#karar-0015));
  son paket `va-veri-20261204.zip`. Bulut yalnız veri saklamayan (ZDR) sağlayıcılarla; soru anında buluta
  yalnız soru ve ilgili parçalar gider.
- Sesli soru ve cevap, takip soruları, belge grupları, aynı adlı belgelerin ayrılması.

## 2 Aralık'tan beri ne değişti

- **Okuma (#193–#196):** tablo ızgarası ve çok katlı başlıklar sütun hizasıyla kuruluyor; belirsiz işaret satır
  yerine hücre düzeyinde; başlıkta işaret çelişkisi varsa tablo başlıksız kalıyor; kesirli hücrede okuyucu ile
  ikinci okuma uyuşmazsa üçüncü okuma (Gemma) karar veriyor. Kural sürümü PDF ve Office 32, görsel 23.
- **Üçüncü okumanın denetimi:** değiştirdiği 738 hücrenin hepsi sayfa görüntüsüyle tek tek karşılaştırıldı;
  738'i doğru, yanlış 0 ([0038](kararlar.md#karar-0038)).
- **Kural E (#201):** önekli etiketin değeri ("Chart Size Range") öneksiz etiket ("Size Range") diye sunulamaz;
  öneksiz satır artık belgenin bütün tabloları arasında aranıyor. Nedeni: çeviri düşünce 2. arayüz sorusunda
  şablon aralığı "XS-5XL" kısmen doğrulanmış gösterilmişti.
- **Çeviri süre sınırı (#202):** 1,5 → 2,5 sn. O turda çevirinin düşmesi büyük ölçüde sağlayıcı kesintisiydi.
- **Hücre atlayan alıntı (#203):** model bir tablo satırından aradaki hücreleri atlayarak alıntı yaparsa, her
  parça aynı satırın tek bir hücresiyse kabul ediliyor (RL'de 315 artık gösteriliyor).
- **Ölçüm araçları ve kurallar (#204, #205):** 313 değer tek komutla puanlanıyor (`evals/okuma_puan.py`);
  notlar ve kararlar güncel. Her yeni kod incelemeden geçti; incelemeler beş kural 1 açığı buldu, hepsi
  birleştirmeden önce kapandı.

## Ölçülen sonuçlar

- **B2 seti (gerçek belgeler, 110 hedef madde):** hedefte doğru 34 → 54, gizli 9 → 5; koruma ihlali 0.
  Araç 2 madde "yanlış" sayıyor: aynı etiketli iki "SL095" satırı, okuma doğru, iki değer de sayfada.
- **313 değer (yeni puanlayıcı, gösterilen / gizli / okunamayan):** set 1 124 / 10 / 16; set 2 125 / 5 / 33.
  29 Kasım verisine göre 31 değer açıldı, 1 değer kayboldu. Araç etiket bağını ölçmez; o B2'de.
- **Cevap seti (bugün, #201–#203 ile ilk canlı koşu, her soru bir kez):** doğrulanmış yanlış **0**.
  - Taban 7: 39/40; geçmeyen tek soru cevap servisinin hatası (kural değil). Taban 11: 40/40.
  - 13 arayüz sorusu: 9'u doğru değerle gösterildi (≥97%, 85%-90%, 315, %10, 1mm-2mm, 12, Apr 9th 2025, color
    migration ve cross-grain); 3'ü gizli, 1'i "bulunamadı". 2 Aralık'a göre 6 açıldı, 1 kapandı (56mm ayarı:
    önce dört ayar listeleniyordu, bugün bulunamadı). Maliyet ≈0,02 $.

## Kararlar (kural envanteri, [0039](kararlar.md#karar-0039))

- Yeni doğrulama kuralı ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (bir giren bir çıkar).
- Oturum başına en çok bir yeniden işleme; kural değişiklikleri önce önbellekten ölçülür.
- Ölçüm üç sette: okuma (B2 + 313; her kural değişikliğinde, ücretsiz), cevap (taban 7 ve 11 + 13 arayüz sorusu;
  oturumda bir kez), kapanış (elle 11 soru; sürüm sonunda). Öbür setler arşivde.
- Depo herkese açık kalır; gerçek belgeler, okuma önbelleği ve gizli setler repoya girmez.
- Şimdi değil: K2 (bağ denetimlerinin birleşmesi), K3 (belirsiz işaretin hücre düzeyine inmesi), K4 (başlık
  yollarının ızgarada toplanması).

## V2 listesi (ertelendi)

| Madde | Neden ertelendi |
|---|---|
| Okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak (RL s.25) | Ana okumanın yapısını değiştirir; ayrı tasarım ve ölçüm ister |
| Katlı başlıkta Kural B'nin parçalı adı tanıması ve başlık işaretinin tabloya yayılması (RL s.76) | Doğrulamayı gevşetir; ürün sahibi kararı gerekir (açık notlar) |
| Grafik ve şekil içeriği okuma (değer–etiket bağı) | Ayrı tasarım; bugün şekil metni düz metin |
| Sesli modda gerçek konuşmacı, gürültü, söz kesme | Gerçek kullanım olmadan ölçülemez |
| Departman bazlı yetki ve giriş | Sunucu ve dağıtım ekibin işi değil ([0036](kararlar.md#karar-0036)) |
| Görsel gösterme (cevapta şekil) | İlk sürüm kapsamı yalnız yazılı cevap |
| Belge sürüm yönetimi | Ayrı tasarım; gerçek kullanımda görülürse |
| Okuma önbelleğinin sınırlanması | Disk büyümesi küçük; canlı belge sayısıyla bakılacak |
| Qwen3-VL için yedek ZDR okuyucu | Devre açılmadı; seçenekler açık notlarda |
