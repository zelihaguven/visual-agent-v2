# Aktif görev: 6f, belge niteliği olan kod parçası başa eklenmez

**Durum: plan** (ürün sahibinin onayını bekliyor; kod yazılmadı)

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya bu şablona döner.

## Görev

**Sorun.** Soruda geçen kod, kodu taşıyan parçayı kaynakların başına ekliyor (`ask/steps.py` `_exact_chunks`). Kod bir belgenin adının parçasıysa (sezon "SS27", föy başlığında "6029278-SS27-6029278-US-T…"), eklenen parça föyün kapak sayfası oluyor ve hedef parçayı aşağı itiyor.

**Bugünkü kural ve açığı.**
- Bugün yalnız başlıktaki kodun *tamamı* soruda geçerse ekleme yapılmıyor (`catalog.is_document_name`).
- Başlıkta kod tek parça yazıldığı için ("6029278-SS27-…") "SS27" bu denetime takılmıyor.

**Değişiklik.**
- `is_document_name`, başlıktaki kodun tire ya da alt çizgiyle ayrılmış bölümlerini de tanır.
- Yeni kural yok: mevcut denetim genişler. Tek çağıranı `_exact_chunks`.
- Kapsam kararı (`_code_documents`) değişmez.

**Çevrimdışı ölçüm** (2026-12-12, Mac, model yok; kayıt `~/Downloads/va-denetim/v3/teshis-20261212-6f/`).

Test setinin kodlu bütün kalıpları ölçüldü:

| Soru | Kod | Hedefin sırası şimdi | Değişiklikle | İlk sıradaki parça (şimdi → değişiklikle) |
|---|---|---|---|---|
| 14A | SS27 | 3 | **1** | föy 6029278 s.1 → Bold s.6 |
| 14B | SS27 | 3 | **1** | aynı |
| Y1 | SS27 | 3 | **1** | aynı |
| 18A | FW26 | 4 | 4 | FW26 hiçbir başlıkta yok; değişmez |
| 18B | FW26 | 3 | 3 | aynı |

**Etki alanı.**
- Günlükteki 278 farklı soru ve test seti tarandı.
- Kodu bir başlıkta bölüm olarak geçen (ama başlık kodunun tamamı olmayan) soru 4: SS27 ile 3 soru, SS28 ile 1 soru ("6026411-SS28 föyünde BL005…"; BL005 eklenmeye devam eder).

**6f'nin özgün tanımıyla ilişki.** "Çok belgede geçen kod kapsamı daraltmasın" bu değişiklikle çözülmüyor. Gece raporuna göre o tanımın kapsadığı dört sorunun hiçbiri buna dokunmuyor. Bu iş, aynı başlık altında ölçülen kalan kayıp.

## Bitti ölçütü

1. Koruma testleri önce kırmızı, sonra yeşil:
   - "SS27" başlıktaki "6029278-SS27-…" kodunun bölümü olarak tanınır.
   - "SS2" ve "S27" tanınmaz.
   - Başlık kodunun tamamı eskisi gibi tanınır.
   - Bölümü olan kodun parçası başa eklenmez.
   - Başlıkta olmayan kodun parçası eskisi gibi eklenir.
2. Mevcut testler yeşil.
3. Çevrimdışı ölçüm dalda tekrarlanır; 14A, 14B ve Y1'de hedef 1. sırada.
4. Tam set (110 koşu), aynı makinede main ve dal. Birleştirme şartı:
   - uydurma 0, uyarısız yanlış 0;
   - cevaba ulaşan ve QM main'den geri gitmez.
   - Raporda 14 ve Y1 koşuları ayrıca yazılır.

## Girdiler

- `src/visual_agent/catalog/memory.py`: `is_document_name`, `squash`.
- `src/visual_agent/ask/steps.py`: `_exact_chunks`.
- Ölçüm betikleri: `~/Downloads/va-denetim/v3/teshis-20261212-6f/`.
- Tam set: `~/Downloads/va-denetim/v3/test-seti.json`.

## Okunmayacaklar

Doğrulama ve hakem karar dosyaları; okuma ve OCR kararları; `_archive/`.

## Adımlar

1. Koruma testleri, kırmızı.
2. `is_document_name` genişler; yeni yardımcı ya da dosya yok.
3. Çevrimdışı ölçüm.
4. Tam set: main ve dal.
5. code-reviewer, tek düzeltme turu.
6. PR. Karar kaydı (`kararlar/arama.md`) ve 00 satırı ürün sahibinin onayıyla.

## Kontrol

- Tam sette şart tutmazsa kod geri alınır, rapor verilir.
- Y1'de beklenen "bulunamadı". Hedefin 1. sıraya çıkması modelin SS27 öncesi tabloyu SS27 sonrası diye vermesini kolaylaştırabilir; Y1 koşularında uyarısız yanlış ayrıca sayılır.
---

## Rafa kalkan: ad eşleştirici (2026-12-12, ürün sahibi kararı)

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

## Teşhis notları (2026-12-12, kod yok; ayrıntı `~/Downloads/va-denetim/v3/teshis-20261212-*`)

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
