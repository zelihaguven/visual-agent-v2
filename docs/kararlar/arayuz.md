# Kararlar: Arayüz

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Arayüz

### Tek açık tema; koyu tema kaldırıldı (geçersiz)

Arşivde: [_archive/kararlar-eski.md](../_archive/kararlar-eski.md#koyu-tema). Yerini aşağıdaki "Çalışma alanı düzeni; lacivert, mercan, krem görünüm" kaydı aldı.

### Çalışma alanı düzeni; lacivert, mercan, krem görünüm
- **Ne zaman:** 2026-11-16, `arayuz-calisma-alani` dalı; ürün sahibi isteği ve gönderdiği örnek
  görsel. "Tek açık tema" kararının yerini alır: zemin lacivert, cevap ve kaynak krem/beyaz
  yüzeyde (koyu zemin üstünde açık kart; ayrı bir açık tema yok).
- **Ne:** 1080 px ve üstünde belgeler solda, kaynak sağda sabit panel; sohbet ortada kullanılır
  kalır (karartma yok), belgeler paneli açık başlar. Dar ekranda eskisi gibi çekmece. Açılışta
  bento karolar (büyük mercan "Sesli sor", krem "Yazarak sor", beyaz "Belge ekle"). Konuşma
  modundaki küre 2026-11-20'de ses halkasıyla değişti (aşağıda).
- **Nasıl:** `App.css`, `App.tsx`'te açılış durumu, `LandingActions.tsx`'te karo sınıfı ve ok
  simgesi. Metinler ve erişilebilirlik adları değişmedi. Harici yazı tipi yok.
- **Denenmedi:** atölye ışığında koyu zeminin okunurluğu; konuşma modu yalnız stil olarak
  değişti, mikrofonla denenmedi.
- **Sonra:** 22 Kasım arayüz yenilemesi açılış karolarını, belgeler panelinin açık başlamasını
  ve `App.css`'i değiştirdi (aşağıda, "Arayüz yenileme").

### Sesli mod ve cevap kartı tasarımı
- **Ne zaman:** 2026-11-20, `arayuz-sesli-tasarim` dalı; ürün sahibinin tasarımı ve kararları.
- **Ne:** Sesli mod tam ekran, iki sütun (dar ekranda alt alta): ses halkası (dinliyor, bakıyor,
  konuşuyor, anlayamadı) ve "Duyduğum" paneliyle cevap kartı. Yazı tipi sistem, tema yalnız
  koyu (16 Kasım kararı aynı).
- **Kurallar (yalnız görünüm; doğrulama, arka uç durumu ve ses akışı aynı):**
  - "Anlayamadı" akış durumu değil: dinlerken son kayıt yazıya çevrilemediyse görünür; dinleme
    sürdüğü için mikrofon kapalı çizilmez, "Tekrar dinle" düğmesi yok.
  - Büyük değer yalnız doğrulanmış dijital, çelişkisiz cevabın tek cümlesinde tek düz sayı
    varsa. Taramadan okunan cevapta değer cümlede normal boyutta kalır (2026-11-20, ürün sahibi:
    iki okuyucunun ortak hatası doğrulayıcıdan geçebilir; büyük punto kontrol edilmemiş güven
    verir). Rakam taşıyan sözcüklerden biri düz sayı ya da tireli kod
    değilse ("1-5", "M8x1,25", "27½", "−5", "%15") büyük değer gösterilmez.
  - Doğrulanamayan cevapta en az bir cümle gösterildiyse rozet "Kısmen doğrulandı · N cümle
    gizlendi"; hiçbiri gösterilmediyse "Doğrulanamadı".
  - Varsayım notu (sorudaki kod cevabın kaynağında yok) cevabın başında, uyarı renginde; notlu
    cevabın rozeti "Taramadan okundu" değil, "Kısmen doğrulandı" (2026-12-11,
    [0076](dogrulama-niteleyici.md#karar-0076)).
- **Bilinen sınır:** Cümledeki tek düz sayı cevabın kendisi olmayabilir ("Rev 2", boşluklu kod
  "GML 6473"); değer büyük, cümle altında görünür.

### Arayüz yenileme: sade açılış, belgeler menüsü, duyarlı tasarım, Title Case düğmeler
- **Ne zaman:** 2026-11-22, `arayuz-yenileme` dalı; ürün sahibi isteği. 16 Kasım kaydındaki
  "bento karolar (… krem 'Yazarak sor' …)" ve "metinler ve erişilebilirlik adları değişmedi"
  cümlelerinin yerini alır. Renk paleti ve sistem yazı tipi aynı (harici yazı tipi yok).
- **Ne değişti (yalnız `apps/web`; doğrulama, ses döngüsü, sunucu ve RAG aynı):**
  - **Açılış:** "Yazarak Sor" karosu kalktı (yalnız üstündeki soru kutusuna odak veriyordu); soru
    kutusu asıl yol, büyük mercan "Sesli Sor" ve sakin "Belge Ekle" kaldı. Mikrofon yoksa "Sesli
    Sor" görünmez. "N belge hazır" hapı kalktı: sayı "Belgeler" düğmesinde; durum satırı yalnız
    hata, işlenen belge ya da hiç belge yokken ("Henüz belge yok.") görünür.
  - **Belgeler menüsü:** kayarak açılır, içerik kısa bir kademeyle oturur (yalnız dönüşüm ve
    opaklık; yeniden çizimde tekrarlanmaz). Satırlar kutusuz; "Yeniden İşle" ve "Sil" ince
    imleçte üstüne gelince ya da odakla belirir, dokunmatikte hep görünür (48 px). Grup sayısı
    çip değil düz rakam. 1080 px altında menü iletişim kutusudur (`role="dialog"`, Tab içeride
    döner); üstünde sayfanın parçası.
  - **Düğme adları Title Case** ("Ana Sayfa", "Yeniden İşle", "Tüm Belgelerde Ara"); durum
    metinleri, ipuçları, rozet ve uyarı metinleri değişmedi. Sesli modda iki ipucu genişledi:
    "Kaynaklarda arıyorum. Vazgeçmek için halkaya basın." ve "Susmamı isterseniz halkaya
    basın." (2026-12-11'e kadar "Araya girip konuşursanız ya da halkaya basarsanız susarım.";
    sesle söz kesme kalktı, [0023](ses.md#karar-0023)); başlık "Sesli mod" (", eller serbest" kalktı).
  - **Rozetler:** doğrulama, "Taramadan okundu", gizlenen cümle ve belge durumu rozetleri aynen
    duruyor; durum rozetine simge eklendi (onay, ünlem, çarpı: yalnız renkle anlatılmaz). Süs
    niteliğindeki sayı çipleri ve "BAĞLAM" etiketi sadeleşti.
  - **Büyük değer** asla satıra bölünmez ve kesik görünmez: yazı, değerin bütün karakterleri
    karta sığacak kadar küçülür (320 px'te 10 haneli sayı sığar; kod incelemesinde bulundu,
    eskiden kart dışına taşıyor ya da kesik görünebiliyordu).
  - **Duyarlı tasarım:** 320–1920 px. Sesli modda yerleşim pencereye değil kendi alanına bakar
    (telefon yatayda yan yana, dikeyde alt alta; halka boyutu akışkan).
  - **Sesli moddan çıkış:** sol üstteki düğme "Sesli Modu Kapat" (çarpı simgesi; önce "Ana
    Sayfa" ve ev simgesiydi). Uzun ad 375 px'te ikinci düğmeyi ekran dışına itiyordu; düğmeler
    alan 28rem'in altına inince yalnız simge olur (önce 21rem). Pay, sistem yazı tipinin
    Windows ve Android'de daha geniş olabileceği için bırakıldı.
  - **Onay penceresi:** "Yeniden İşle" ve "Sil" artık sorar (`ConfirmDialog.tsx`; tarayıcının
    `confirm` kutusu kalktı). Yeniden işleme tek dokunuşla başlıyordu; belgeyi baştan okur,
    parçalarını ve arama dizinini yeniler, taranmış belgede dakikalar sürer. Odak "Vazgeç"te
    başlar, Escape pencereyi kapatır (arkadaki menüyü değil). Kapanışı da animasyonludur (karar
    animasyon bitince bildirilir); 640 px altında alttan açılan sayfadır.
  - **Belgeler paneli kapalı başlar** (geniş ekranda da): 16 Kasım'daki "belgeler paneli açık
    başlar" maddesinin yerini alır; açılış soru kutusuna ayrılır, liste "Belgeler" ile açılır.
  - **Düğme simgeleri:** ortak `Icon.tsx` (çizgi simgeler, ekran okuyucuya okunmaz): "Kapat",
    "Belgeler", "Belge Ekle", "Yeniden İşle", "Sil", "Yeni Konu", "Tüm Belgelerde Ara", "Tekrar
    Söyleyeceğim" ve onay penceresinin düğmeleri. "Sor" simgesiz kaldı (dar telefonda yer yok).
  - **Marka ve atmosfer:** sol üstte mercan yıldız ve iki tonlu "Visual Agent"; sekme simgesi
    aynı yıldız (satır içi SVG, ayrı dosya yok); arka planda yörünge halkaları, küçük yıldızlar
    ve sağ altta soğuk mavi parıltı. Soru kutusunun yer tutucusu "Sorunuzu yazın…"; sesli mod
    başlığı "Sesli Mod".
  - **Kod:** `App.css` (1.678 satır) `src/styles/` altında 11 dosyaya bölündü (içe aktarma sırası
    basamaklamayı korur); ortak boşluk, yazı ve süre jetonları. `TurnView.tsx` 511 → 240 satır
    (`FinalAnswer.tsx`, `Citations.tsx`); `TopBar.tsx`; kırılım sabiti `layout.ts`.
- **Doğrulanan:** ekran görüntüsüyle 320, 375, 768, 1024, 1440 px'te açılış, menü, cevap kartı,
  kaynak paneli ve sesli modun yerleşimi; yatay kayma yok. Arayüz testleri 159 geçti.
- **Doğrulanmadı:** animasyonların hareketi (menü açılışı, halka), gerçek mikrofonla sesli mod,
  azaltılmış hareket, Safari ve Firefox, gerçek tablet. Kapsayıcı sorguları Chrome 105+,
  Safari 16+, Firefox 110+ ister.
- **Bilinen kalanlar (kod incelemesi; çoğu önceden de vardı):** sesli mod açılınca odak halkaya
  taşınmıyor ve Tab sırası görsel sıradan farklı; menü açıkken ekran 1080 px altına inerse odak
  dışarıda kalıyor; geniş ekranda kendiliğinden açılan kaynak paneli odağı soru kutusundan
  alıyor; menü kapanırken sayfa dolgusu geçiş bitmeden kalkıyor; 320 px'te soru kutusunun yer
  tutucusu "Sorunuzu ya…" diye kısalıyor.

### "Bu belge zaten var" içeriğe bakar (SHA-256)
- **Ne zaman:** 2026-12-09, `kucuk-duzeltmeler` dalı; ürün sahibi kararı. Eski hâli dosya
  adını karşılaştırıyordu (büyük-küçük harf ve Unicode biçimi farkı olmadan).
- **Ne:** Sunucu yüklenen dosyanın SHA-256 özetini yazarken hesaplar. Aynı özette yüklü belge
  varsa dosyayı saklamaz, 409 ve o belgenin adını döner; arayüz sorar ("Bu içerikte bir belge
  zaten var. Yine de eklensin mi?"), onaylanınca dosya `allow_duplicate` ile yeniden gönderilir
  ve ayrı belge olur. Aynı ad, başka içerik ayrı belgedir, sorulmaz. Özet sunucuda hesaplanır:
  denetim API düzeyinde zorlanır (istemciye güvenilmez; örnek belge yükleyicisi de aynı uçtan
  geçer) ve mevcut belgelerin özeti zaten sunucuda.
- **Mevcut belgeler:** `documents.content_sha256` sütunu açılışta eklenir; boş olan kayıtların
  özeti saklanan özgün dosyadan (`data/documents/<doc_id>/original.*`) bir kez hesaplanır.
  Yeniden işleme yok. Özgün dosyası olmayan kaydın özeti boş kalır, o belge içerikle eşleşmez.
- **Bedel:** aynı içerik onaylanırsa dosya iki kez gönderilir (ilki saklanmadan reddedilir).
- **Bilinen sınır:** aynı içerik iki istekte aynı anda yüklenirse ikisi de eşleşme bulmaz, iki
  belge olur (aynı sekmede yükleme sürerken yeni yükleme açılmaz; eski ad denetiminde de vardı).
  İşlenemeyen ("Hata") belge de eşleşir: yeniden yüklemek yerine "Yeniden İşle" kullanılır.

### Arayüzde İngilizce seçeneği
- **Ne zaman:** 2026-12-11, `arayuz-ingilizce` dalı; ürün sahibi isteği ve plan onayı.
- **Ne:** Üst çubukta "Belgeler"in yanında dil düğmesi var. Düğme öbür dili gösterir: Türkçedeyken
  "EN", İngilizcedeyken "TR". Basınca arayüzün bütün sabit yazıları değişir: düğmeler, rozetler,
  belge paneli, sesli mod ekranı ve ekran okuyucu etiketleri. Seçim tarayıcıda saklanır
  (`localStorage`, `va-language`); varsayılan Türkçe. Yazılar `apps/web/src/i18n.ts` içinde; yeni
  bağımlılık yok.
- **Ses:** Arayüz İngilizceyken konuşma tanımaya dil `en` verilir (`/api/transcribe?lang=en`).
  Sesli modun selamı ve bekleme cümleleri de İngilizce seslendirilir (`/api/voice/phrases?lang=en`,
  dil başına bir kez üretilir). Türkçede adres değişmez; sunucu ayardaki dili (`stt_language`)
  kullanır. Sesli modu kapatan sözcüklere İngilizceleri eklendi ("close", "goodbye").
- **Değişmeyen:** Cevabın dili sorunun dilini izler (ürün sahibi, 2026-12-11): arayüz İngilizceyken
  Türkçe sorulan soru Türkçe cevaplanır. Sunucudan gelen metinler (cevap, gizleme ve uyarı
  metinleri, belge raporu, hata ayrıntıları) çevrilmez. Kural 1 uyarılarının ne zaman çıktığı
  değişmedi; yalnız rozetin dili değişir.
- **İngilizce selam:** "hi", "hello", "good morning", "thanks", "goodbye" tek başına İngilizce
  sayılır (`ask/language.py`, güçlü İngilizce sözcükler); önceden dil belli olmadığı için Türkçe
  selamla cevaplanıyordu (ürün sahibi, 2026-12-11). Dili belli olmayan başka sorular eskisi gibi
  Türkçe sayılır; arayüzün dili dil tespitine katılmaz.
- **Bilinen sınır:** Arayüz İngilizceyken Türkçe cevapta, gizlenen alıntının yerine söylenen
  "kaynaktaki satır ekranda" cümlesi İngilizce seslendirilir.

### Cevabın dayanağı daha okunur: kaynak etiketi büyüdü, cümlenin durumu şeritle görünür
- **Ne zaman:** 2026-12-12, `arayuz-kaynak-okunur` dalı; ürün sahibi isteği.
- **Ne:** Yalnız görünüm (`turn.css`, iki bileşende sınıf adı); metin, alan ve kural yok, TR ve EN
  aynı.
  - Kaynak etiketi 13 px'ten 15 px'e çıktı, orta kalınlıkta ve ince çerçeveli; "Kaynaktaki metin"
    başlığı 13 px'ten 14 px'e.
  - Doğrulanmış cümlenin solunda yeşil şerit; uyarıyla gösterilen cümle sarı zeminde, sarı şeritli,
    notu kalın ve uyarı işaretli (önceden gizleme notuyla aynı kırmızıdaydı). Gizlenen cümle
    şeritsiz, notu kırmızı kalır. Akış sırasında da aynı (uyarılı cümle metniyle gelen
    doğrulanmamış cümle).
- **Değişmeyen:** Rozetler, uyarıların ne zaman çıktığı ve seslendirme. Renk tek işaret değil:
  uyarılı ve gizli cümlenin notu yazılı kalır.

### İnternetsiz açılış: VA_MODELS_OFFLINE; BM25 önbelleği kalıcı klasörde
- **Ne zaman:** 2026-11-13, `cevrimdisi-acilis` dalı; ürün sahibi isteği (fabrika ağında
  internet olmayabilir).
- **Ne:** Ayar açıkken `apps.local`, Hugging Face kütüphaneleri yüklenmeden önce
  `HF_HUB_OFFLINE` ve `TRANSFORMERS_OFFLINE` koyar; bge-m3, BM25 ve Docling modellerinin
  önbellekte olmadığını görürse ne eksik olduğunu söyleyip durur. Varsayılan kapalı: ilk
  kurulum modelleri indirir.
- **Kontrol neden klasör düzeyinde:** `snapshot_download(local_files_only=True)` yanlış
  "eksik" dedi: fastembed modelin yalnız gereken dosyalarını indiriyor, Docling sabit bir
  sürüm (`v2.3.0`) kullanıyor. Bedeli: Docling sabit sürümü değiştirirse açılış kontrolü
  geçer, hata ilk belgede çıkar (Docling model adlarını kurulu sürümle eşleştiren test var).
- **BM25 önbelleği:** `%TEMP%astembed_cache` yerine `data/models/fastembed`; geçici klasör
  temizlenince model internetten yeniden inmek zorunda kalıyordu. Mevcut önbellek bu
  bilgisayarda yeni yere kopyalandı.
- **Sınırı:** Cevap modeli bulutta (OpenRouter); internetsiz ağda uygulama açılır ama soru
  cevaplanamaz.
