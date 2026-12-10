# Çalışma kuralları

Değişmez kuralların tam metni ve çalışma kuralları. Giriş ve yönlendirme: [../CLAUDE.md](../CLAUDE.md); durum: [00_durum.md](00_durum.md); kararlar: [kararlar/CONTEXT.md](kararlar/CONTEXT.md).

## Değişmez kurallar

1. **Kaynakta yazmayan değer asla gösterilmez; kaynakta yazan ama doğrulanamayan değer uyarıyla gösterilir; hakem itiraz ederse cümle gizlenir.** Her değer kaynağıyla gösterilir (ürün sahibi kararı, 2026-12-10; proje belgesi "VA V3 ürün tanımı").
   - **Güvence:** gösterilen her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer; geçmeyen değer uyarıyla da gösterilmez. Uyarısız gösterilen değer doğrulanmıştır: taramadan ya da görselden okunduysa iki okumada aynıdır ve ikinci bir model (hakem), bütün kaynaklara bakarak değerin, cümlenin andığı ve sorunun sorduğu şeyin değeri olduğuna itiraz etmemiştir. Hakemin itiraz ettiği cümle gösterilmez; hakem süre içinde cevap vermezse ya da hata verirse de cümle gizlenir (2026-12-08 kararı, [hakem](kararlar/hakem.md), "Değişen karar"; neden günlük 3135).
   - **Güvence değil:** uyarıyla gösterilen değerin doğru olduğu. Uyarı "değer kaynakta yazıyor ama doğrulanamadı" der: yalnız hakemin itiraz etmediği, doğrulayıcının doğrulayamadığı değer uyarıyla gösterilir (ör. iki okuma aynı değil); kullanıcı kaynağa bakmalıdır. Cümlenin, sorunun kastettiği satırı ya da anlamı seçtiği. Gerçek belgelerde iki vaka görüldü: RL Level 4 "%100" ve 56mm sorusu (açık notlar). Hakemin yanılmaması. Rozet "değer kaynakta yazıyor ve hakem itiraz etmedi" der; "cevap doğru" demez.
   - **Senin için anlamı:**
     - Doğrulanamayan bir değeri uyarısız gösteren ya da kaynakta yazmayan bir değeri gösterebilen her değişiklik (belirsiz işareti silmek, muafiyet eklemek, karşılaştırmayı gevşetmek, uyarıyı kaldırmak) kural 1 değişikliğidir; önce ekibe sor. "Değer kaynakta var" uyarılı gösterimin gerekçesidir, uyarısız gösterimin değil.
     - Anlam hatası görürsen kural yazma: günlük numarasıyla açık notlara yaz ve raporun başında bildir.
     - Raporda "doğrulanmış yanlış 0" yalnız o koşuda ölçülen sorular için söylenir.
2. **Alana bağımsız ve otomatik.** Şu anki test belgeleri üretimde kullanılmayacak. Gerçek belgeler elle düzeltilemez. Her kural, hiç görülmemiş belgelerde de kendiliğinden çalışmalı. Belgeye, soruya ya da belirli bir modele özel yama yazma. Tek bir belge vakasından doğan kural en az iki belgede ölçülür.
3. **Karışık belge türleri.** Gerçek belgeler ham (PDF, taranmış PDF, Word, Excel) ya da hazır Markdown olarak gelebilir. Dönüştürmede içerik kaybı olmamalı.
4. **Bulut kullanımı.** Bulut yalnız ZDR ile; ZDR'siz model çağrılmaz. Soru anında buluta yalnız soru ve ilgili parçalar gider. Belge okumada taranmış ve görsel sayfaların yazı bölgesi kırpıntıları ve gerektiğinde tam sayfa görüntüsü ZDR'li VLM'e gidebilir (27 Kasım şirket onayı, 0035). Tek sayfalık görsel bir belgede bu, belgenin tamamı demektir; onay bunu kapsıyor.
5. **Maliyet / kalite dengesi.** Ucuz ama zayıf model kabul edilmez; maliyet de uçmamalı. Model değişikliği ölçümle gerekçelendirilir.
6. **Uygulama boş açılmaz.** Repodaki örnek belgeler ve FastReact belgeleri uygulamada yüklü kalır.
7. **Gerçek belgeler repoya girmez.** Gerçek müşteri belgeleri, okuma önbelleği, gizli ölçüm setleri ve veri paketleri `data/` altında, repo dışında kalır; depo herkese açık (0039). Veri paketi GitHub'a konmaz.
8. **Bağlamı sistem getirir.** Kullanıcı belgedeki sözle sormaz. Hedef: modele giden her parça, değerin satır adını, sütun adını, bölümünü ve belge ya da ürün adını taşır. Bu bugün tutmuyor (tablo satırlarının %23,8'i sütun adı taşımıyor, 2026-12-04 denetimi; 2026-12-09'da yakın tanımla 1.044/4.295, %24,3; "ad taşıyor" sayılan 178 satır aslında sayfa üst bandı: tarih ve marka yazısı sütun adı olmuş). Açık iş, V2 dışı. Asıl engel form satırları (≈705 satır); iki deneme kural 1 açığıyla geri alındı ([0050](kararlar/parcalama-ve-donusturme.md#karar-0050), [0064](kararlar/parcalama-ve-donusturme.md#karar-0064)). Sütun adı yolu (ii: iki okumada aynı başlık, iii: sayfa devamı) ölçüldü: 109 satır, 5 belge; F1, S1/F2, F16, Q1'e etkisi yok; seçilmedi (ürün sahibi, 2026-12-09; [0066](kararlar/parcalama-ve-donusturme.md#karar-0066)). "Bulunamadı", gereksiz netleştirme ya da yanlış satır görürsen önce doğru parçanın modele gidip gitmediğine ve ne taşıdığına bak; doğrulamaya kural ekleme.

## Harcama ve yeniden işleme

API limiti sınırlı. Gereksiz çağrı ve gereksiz işleme yapma.

- **Yeniden işleme** (önbellekten; okuyucu ve bulut çağrısı beklenmez): oturum başına en çok bir kez, oturumun sonunda, yalnız kural sürümü değişen belgelerde. Önce değişiklik okuma setiyle önbellekten ölçülür ve kabul ölçütü tutar (bkz. "Ölçüm"). Belge sayısı, süre ve bulut isteği sayısı rapora yazılır.
- **Yeniden okuma** (önbellekte olmayan sayfa için okuyucu ya da bulut VLM çağrısı): ekip açıkça istemedikçe yapma. Bir değişiklik bunu gerektiriyorsa gerektiğini ve tahmini süresini/maliyetini rapora yaz.
- Ölçümler ve testler mevcut indeksle çalışır.
- Aynı soru + aynı istem + aynı model için API'yi ikinci kez çağırma; önbelleği kullan.
- Bir ölçüm turu beklenenden pahalıya gidecekse dur ve sor.
- Her soruyu ölçümde bir kez çalıştır. Sonuç beklendiği gibi değilse istemi tekrar tekrar değiştirip yeniden ölçme; nedenini yaz ve geç. İstisna: 13 arayüz sorusu üçer kez koşulabilir (model aynı bağlamda farklı cevap verebiliyor).
- İndeks kopyaları, vektör önbellekleri ve büyük ölçüm çıktıları repoya girmez (`.gitignore`).

## Kod hijyeni

Repo sade kalmalı. Daha önce "overengineered" bulundu; bunu tekrarlama.

- Yeni kod yazmadan önce aynı işi yapan bir şey var mı bak. Varsa onu değiştir, yanına ikincisini yazma.
- Yeni dosya/modül açıyorsan gerekçesini rapora yaz.
- Tek seferlik betikler repoya girmez; scratchpad'de kalır.
- Kullanılmayan kodu bulursan sil. "İleride lazım olur" diye kod bırakma.
- Bir sorunu çözmek için katman ekleme; önce mevcut akışın içinde çözülüp çözülemeyeceğine bak.

## Kural değişiklikleri

"Kural": bir doğrulama denetimi, bir denetimin muafiyeti ya da okumada tablo başlığı ve belirsiz işaret yolu.

- **Bir giren bir çıkar.** Yeni kural ancak eski bir kuralın yerine ya da birleştirilmesiyle girer (0039).
- **İstisna: gösterilmiş yanlış değer.** Canlıda ya da ölçümde gösterilmiş yanlış değeri kapatan sıkılaştırma hemen girer (kural 1 önceliklidir); çıkarılacak kural aynı raporda aday olarak yazılır.
- **Gevşetme yalnız gerçek tanıyla.** Muafiyet ya da gevşetme yalnız soru günlüğündeki gerçek tanıya (`problem_details`) dayanır; yeniden kurguya ya da tahmine dayanmaz.
- **Birleştirme ve kaldırma.** Kaldırılan ya da birleştirilen kuralın mevcut testleri değiştirilmeden geçmeli. Eski kuralları tek adla çağıran sarmalayıcı birleştirme sayılmaz: denetim sayısı ve satır sayısı düşmeli. Gizleme gerekçesi günlükte ayırt edilebilir kalmalı.
- **Tek düzeltme turu.** İnceleme bir değişiklikte kural 1 açığı bulursa bir kez düzeltilir. İkinci açıkta değişiklik geri alınır, açıklar koruma testi olarak kalır, karar ilgili `docs/kararlar/<konu>.md` dosyasına yazılır. Bu kural değişikliğin açtığı açıklar içindir; incelemenin bulduğu, ana dalda da var olan açıklar açık notlara yazılır ve geri almaya gerekçe olmaz. Değişiklik ana daldaki bir açığın görülme yolunu genişletiyorsa, açığı değişiklik açmış sayılır.
- **Kapanan karar.** `docs/kararlar/` altında "yapılmayacak", "geri çekildi" ya da "elendi" yazan bir şeyi yeniden önermek için yeni kanıt gerekir: yeni ölçüm, yeni belge türü ya da değişen gereksinim.

## Ölçüm

Ölçüm üç sete iner (kararlar 0039). Koşulmayan setler silindi (0043); okuma kuralının bekçisi olan evals/ocr_score.py, ocr_truth.py ve test_page_reader kayıtları kalır.

- **Okuma seti:** B2 (`evals/b2_puan.py`) ve 313 değer (`evals/okuma_puan.py`). Her kural değişikliğinde, önbellekten, ücretsiz.
- **Cevap seti:** taban 7 ve 11 (`evals.run_questions`, üretilmiş setler) ve 13 arayüz sorusu (`data/gercek-belgeler/`, uygulamada, her biri yeni sohbette). Oturum başına bir kez, yeniden işlemeden sonra.
- **Kapanış seti:** elle 11 soru (açık notlar, "Elle kapanış testi"). Sürüm sonunda.

13 arayüz sorusunda bir soru, üç koşunun en az ikisinde doğru gösterildiyse "doğru gösterilen" sayılır.

**Kabul ölçütü** (her kural değişikliğinde aynı):

- Gösterilen yanlış tabandan artmaz.
- Koruma ihlali 0, gerileme 0.
- Metinli sayfada doğru değer bozulmaz.
- Canlıda doğrulanmış yanlış 0.

Ölçüm setleri kural 1 açıklarının çoğunu görmez; setin temiz çıkması değişikliğin güvenli olduğunu göstermez. Güvenlik ağı testler ve incelemedir.

## Karar yetkisi

**Kendin karar verebilirsin:**
- Kod düzeni, yeniden adlandırma, ölü kod temizliği
- Hata düzeltmeleri, test ekleme/düzeltme
- Arayüzde küçük düzeltmeler
- Mevcut mimari içinde kalan küçük iyileştirmeler
- Oturumun tek yeniden işlemesi (yukarıdaki koşullarla)

**Önce ekibe sor:**
- Yeniden okuma, oturumda ikinci bir yeniden işleme, parça boyutu / bölme mantığı değişikliği
- Doğrulanamayan değeri uyarısız gösteren ya da kaynakta yazmayan değeri gösterebilen her değişiklik, uyarıyı kaldırmak dahil (kural 1)
- Yeni model, yeni bağımlılık, reranker gibi yeni bileşenler
- Cevap modelinin istemindeki (prompt) değişiklikler
- Para veya sunucu gerektiren her şey
- Değerlendirme setlerinin ve beklenen cevap dosyalarının (`evals/...beklenenler.json` vb.) içeriği — bunları düzeltme, sorunu bildir
- `docs/acik-notlar.md`'deki ertelenmiş işlerden birine başlamak
- `docs/kararlar/` altında kapanmış bir kararı yeniden açmak

## Çalışma biçimi

- Her iş kendi dalında yapılır. Ana dala doğrudan yazma.
- Birleştirme (ekip izni, 2026-11-22; yalnız Mac'te): CI yeşil, code-reviewer bitmiş, kabul ölçütleri
  tutmuş ve ekipten beklenen açık bir karar yoksa PR'ı kendin birleştirebilirsin. Karar, onay ya da
  istisna gerektiren her şeyde yine dur ve sor. Windows'ta PR'ı ürün sahibi birleştirir.
- PR'lar her zaman `main`'e açılır. Bir dal başka bir açık dala dayanıyorsa, önceki PR birleştikten sonra dalı `main`'e taşı ve PR'ın tabanını `main` yap.
- Aynı hatanın etrafında tur atma. Bir yaklaşım işe yaramazsa nedenini yaz, açık notlara ekle, sıradaki işe geç.
- Ertelenen fikirler ve öneriler `docs/acik-notlar.md`'ye yazılır; oradan kendiliğinden iş seçme.
- Durum yalnız `docs/00_durum.md`'de; karar değişince ilgili `docs/kararlar/<konu>.md` ve 00 aynı PR'da güncellenir.
- Büyük işlerde ve "Önce ekibe sor" listesindeki işlerde plan `docs/01_aktif_gorev.md`'ye yazılır ve tek onay beklenir; küçük düzeltmelerde onay beklenmez.
- Her dal gönderilmeden önce şunlar geçmeli:
  - `ruff`, format, `mypy`, `pytest`
  - Web dosyası değiştiyse `npm test` ve `npm run build`
- Dal gönderildikten sonra yerel ve uzak uç karşılaştırılır; rapor ondan sonra yazılır.
- Örnek belgeleri yükleme: `uv run python -m apps.sample_documents`
- Başlattığın uygulama ya da arka plan sürecini işin bitince kapat ve raporda söyle.

## Rapor biçimi

Her iş sonunda kısa ve dürüst bir rapor ver. Sorunlar ve tutmayan ölçütler en başta yazılır.

- Ne yapıldı, hangi dalda
- **Hedeflenen sorun gerçekten çözüldü mü** — çözülmediyse açıkça yaz
- Testler ve ölçümler (önce / sonra), doğrulanmış yanlış değer sayısı
- Kural değişikliğinde: denetim ve kural yolu sayısı, günlük tekrarında gizlenen doğru ve yanlış cümle sayısı (önce / sonra), incelemede bulunan kural 1 açığı sayısı
- Maliyet ve süre değişimi; yeniden işleme yapıldıysa belge sayısı ve bulut isteği sayısı
- Net satır değişimi (eklenen / silinen) ve açılan yeni dosyalar
- Ekibin karar vermesi veya bakması gerekenler
