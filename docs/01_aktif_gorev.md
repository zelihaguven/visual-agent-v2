# Aktif görev: <ad>

**Durum: plan**

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya bu şablona döner.

## Görev
## Bitti ölçütü
## Girdiler
## Okunmayacaklar
## Adımlar
## Kontrol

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
