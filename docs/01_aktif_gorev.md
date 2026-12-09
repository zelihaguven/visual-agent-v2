# Aktif görev: Başlık onayı (tek soru B2)

**Durum: plan** (ürün sahibinin isteği, 2026-12-09; [00](00_durum.md), "V2 sırası" 3). Onay bekliyor; kod yazılmadı.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya en alttaki şablona döner.

## Görev

B2: "Bold 3 Stripes'ta 56mm 3S için 2 iğne arası mesafe ayarı nedir?" (doğrusu 10mm → 11mm, s.12). Doğru parça modele gidiyor (#29, 3. sıra; M2724) ama sütun adını taşımıyor: "2 NEEDLE DISTANCE | 8mm → 9mm | 10mm → 11mm | 12mm → 13mm | 14mm → 15mm". Hangi değerin 56mm'ye ait olduğu parçada yok; model "bulunamadı" diyor (M2724, M2750, M2763) ya da dört ayarı sayıyor (M2737, hakem vetosu).

## Neden başlık onaylanmıyor (önbellekten okundu, kod yok)

Bold s.12 tablosu iki okumada:

| | Başlık satırı | Değer satırı |
|---|---|---|
| Birincil (PaddleOCR-VL, HTML) | `TOTAL 3S WIDTH \| 48mm \| 56mm \| 64mm \| Applicable unit: FW26 \| 72mm` (6 hücre) | `2 NEEDLE DISTANCE \| 8mm → 9mm \| 10mm → 11mm \| 12mm → 13mm \| 14mm → 15mm \| ` (6, sonuncu boş) |
| İkinci (Qwen3-VL) | `TOTAL 3S WIDTH \| 48mm \| 56mm \| 64mm \| 72mm` (5) | `2 NEEDLE DISTANCE \| 8mm -> 9mm \| … \| 14mm -> 15mm` (5) |

İki engel var; ikisi de okumada (`src/visual_agent/ingest/page_reader.py`), doğrulamada değil:

1. **Yapıdan başlık kanıtı çıkmıyor.** `_first_row_is_header` başlık için en az bir sütunda "rakamsız başlık, altında sayılar" arıyor. Burada başlığın her hücresinde rakam var ("TOTAL 3S WIDTH", "48mm", …, "FW26"); kanıt yok, tablo başlıksız yazılıyor. Rakamlı başlık bu kodda yalnız sayı dizisi (aynı sözcük + ardışık sayı, (c)) ya da ikinci okumayla onaylı ızgara/sonraki satır yolunda kabul ediliyor; "48mm, 56mm, 64mm, 72mm" ikisine de girmiyor.
2. **Birincil okuma başlığa fazladan hücre sokmuş.** Tablonun altındaki not ("Applicable until FW26") başlığın 64mm ile 72mm arasına "Applicable unit: FW26" diye girmiş. Bu yüzden başlık satırı ikinci okumayla eşleşmiyor (parça #28'in bütün sözcükleri belirsiz işaretli). Başlık konumla kabul edilse **14mm → 15mm "Applicable unit: FW26" adını alır, 72mm boş kalır**: yanlış sütun adı, kural 1.

## Seçenekler

### A. Okumada başlık onayı (B2'yi açmanın tek yolu)

**Ne değişir:** yalnız okuma.
- `page_reader.py`:
  - (a) Birincil satırda tek fazla hücre: o hücre atılınca satır ikinci okumanın satırıyla hücre hücre aynıysa ve gövdede o sütun boşsa hücre atılır (tablo yapısı ikinci okumayla düzeltilir).
  - (b) Rakamlı başlık: başlık satırı ikinci okumayla hücre hücre aynı, gövdedeki sayılar başlıktaki sayılardan ayrı (başlık değerlerden biri değil) ve hiza doğrulanıyorsa ilk satır başlık sayılır.
- `ingest/formats.py`: kural sürümü PDF/Office 35 → 36 (görsel de okuyucudan geçtiği için 24 → 25).
- `tests/test_page_reader.py`: yeni yolların ret testleri.
- Doğrulama, cevap istemi, hakem değişmez.

**Kapanmış kararlarla ilişkisi (yeni kanıt gerekir; ekip kararı):**
- [0040](kararlar/surec-ve-turlar.md#karar-0040) (K4) "ilk satırdaki sayı dizisi başlığı"nı kaldırdı; (b) aynı türden bir yolu geri getirir.
- [0042](kararlar/surec-ve-turlar.md#karar-0042): "Kural B ve başlık yoluna dokunulmaz (… başlık yolundaki sayı). Yapılmayacak." Okumadaki başlık yolunu mu, doğrulamadaki başlık yolu sayısını mı kastettiği metinden kesin değil; ürün sahibi netleştirir.
- (a), açık notlarda "V2 dışı" madde 8'in ("okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak") aynası: ikinci okumadan yapı almak.
- "Bir giren bir çıkar" ([02](02_calisma_kurallari.md), "Kural değişiklikleri"): iki yeni yol girer; çıkacak kural adayı bu planda yok, çalışırken aranır, bulunamazsa dur ve sor.
- B2 yeni kanıt değil (soru 4 Aralık'tan beri biliniyor); yeni olan yalnız iki okumanın s.12'de yan yana dökümü.

**Gizlemeyi azaltıyor mu (kural 1): evet.** Başlık satırının belirsiz işaretleri kalkar; değer satırı sütun adı alır ve "56mm: 10mm → 11mm" gösterilebilir olur. Risk: (a) ya da (b) başka bir tabloda yanlış hücreyi atar ya da bir değer satırını başlık sayarsa değer yanlış sütun adıyla **doğrulanmış** gösterilir; doğrulayıcı hücre bağını parçadan okuduğu için bunu yakalamaz. Bu yüzden ölçüm setinden önce değişen her satıra bakılır (aşağıda).

**Yeniden işleme: gerekir.** Kural sürümü artınca bütün PDF ve Office belgeleri (28 PDF, 4 Word) ve görsel kural sürümü de artarsa 1 görsel: 32–33 belge. 0040'taki benzeri: 33 belge ≈ 13 dk, önbellekten, bulut isteği 0. Bilinen boşluk: Bold'un bir şekil okuması önbellekte yok; bulut kapalı işlenirse "bulut alınamadı" uyarısı verir (0040'ta parçalar aynı kaldı), açık işlenirse 1–2 Qwen çağrısı (≈ 0,01 $). Ardından cevap seti (oturum başına bir kez): taban 7 ve 11 (önbellekten, ≈ 0 $), 13 arayüz sorusu üçer kez ve B2 bir kez (≈ 0,05 $). Yeni Windows paketi ve sha256 (≈ 10 dk). Toplam ≈ 0,06 $; sınır 0,50 $.

**Ölçüm (önce ölçüm kopyasında, önbellekten, bulut kapalı; B2 + 313 değer):**
- Değişen bütün tablolar listelenir: (a) ile atılan her hücre ve (b) ile başlık olan her satır, belge ve sayfayla; her biri sayfa görüntüsüyle denetlenir (40'tan fazlaysa sabit tohumla 40, en az üç belgeden). Yanlış atılan hücre ya da yanlış başlık 1 bile olursa değişiklik birleşmez.
- **Kabul:** B2 sorusunun doğru satırı "56mm: 10mm → 11mm" taşır ya da taşımama nedeni yazılır; B2 setinde gösterilen yanlış 2'den artmaz, koruma ihlali 0, gerileme 0; 313 değerde değişen her değer listelenir; metinli sayfada doğru değer bozulmaz.
- Canlıda (yeniden işlemeden sonra) yanlış gösterilen 0; B2 sorusu bir kez.

**Değişmeden geçmesi gereken testler:**
- 0063: `test_cell_bound_mark_review_inputs_stay_hidden` (31 girdi).
- 0064: `test_side_by_side_tables_read_block_by_block_bind_no_value_to_a_neighbour_label` (6 girdi); `test_side_by_side_tables_are_split_at_their_own_label_column`.
- K3/K4 ve başlık işareti: `test_marks_of_a_header_not_aligned_with_the_second_reading_reach_the_rows`, `test_swapped_tolerance_signs_are_not_confirmed`, `test_a_header_whose_signs_the_readings_dispute_is_not_used`.
- 0050'nin form satırı testleri.
- **56mm anlam riski:** `test_known_gap_values_of_another_setting_shown_when_the_reading_is_certain` (xfail, strict) xfail kalır. "14 ve 7" s.6'nın şekil parçasından (#12) geliyor ve belirsiz işaretle gizli; s.12'deki değişiklik o parçaya dokunmaz. Ayrıca yeniden işlemeden sonra #12'nin belirsiz listesinde "14" ve "7" kaldığı denetlenir.
- Bütün test takımı değişmeden geçer (bugün 2471 geçti, 17 xfail).

**İnceleme:** tek düzeltme turu; ikinci kural 1 açığında geri alınır, açıklar koruma testi olur ([02](02_calisma_kurallari.md)). Bu oturumda okuma tarafındaki iki deneme (0063, 0064) ve 4 Aralık'taki K3 bu kuralla geri alındı.

**Kapsam büyüyor.** Tek soru için: iki kapanmış kararın açılması, "V2 dışı" bir maddeyle örtüşme, bir giren bir çıkar için çıkarılacak kural, 33 belgenin yeniden işlenmesi, cevap setinin yeniden koşulması ve yeni Windows paketi. Para düşük (≈ 0,06 $); asıl bedel süre (geliştirme, inceleme, yeniden işleme, paket) ve geri alınma olasılığı.

### B. V2 dışı (karşılaştırma)

- Değişiklik yok. B2 "bulunamadı" kalır (gizleme yönünde güvenli); 56mm "14 ve 7" riski bugünkü gibi s.6'nın belirsiz işaretiyle ve hakemle kapalı kalır (veto M2737 ve W3174).
- Açık notlarda "V2 dışı" madde 9'a (grafik ve şekil içeriği) ya da 8'e (ikinci okumadan tablo yapısı) bağlanır; yeniden açmak için ön koşul: başka belgelerde de aynı türden (birincilin fazla hücresi ya da rakamlı başlık) en az iki tablo.
- Yeniden işleme, paket, maliyet yok.

## Öneri

B. Tek soru için A'nın bedeli (iki kapanmış karar, yeni okuma yolu, yeniden işleme, paket) ve kural 1 riski orantısız; B'de yanlış gösterim riski artmıyor. A seçilirse önce (a)'nın ve (b)'nin bütün belgelerde kaç tabloyu değiştireceği ölçüm kopyasında sayılır; iki belgeden azsa (kural 2) dur ve sor.

## Girdiler

- `docs/02_calisma_kurallari.md`
- `docs/kararlar/okuma-ocr.md` ve `docs/kararlar/parcalama-ve-donusturme.md` (yalnız başlık yolu kararları), `docs/kararlar/surec-ve-turlar.md` (0040, 0042)
- Repo dışı: `data/okuma-onbellegi/` (Bold s.12'nin iki okuması), `~/va-olcum/b2-taban-20261205.json`, `~/va-olcum/okuma-kapanis-20261206.json`

## Okunmayacaklar

- `docs/_archive/` (yalnız aramayla)
- `arama.md`, `arayuz.md`, `ses.md`, `altyapi.md`, `netlestirme-ve-sohbet.md`, `cevap-modeli.md`, `hakem.md`, `dogrulama-niteleyici.md`
- `docs/acik-notlar.md`'nin bütünü

## Adımlar (A seçilirse)

1. Ölçüm kopyası; değişikliğin dokunacağı tablolar önce sayılır (kod dalda, kopyada; bulut kapalı).
2. Dal `baslik-onayi`: (a) ve (b), ret testleri, kural sürümü; çıkarılacak kural.
3. Ölçüm kopyasında B2 + 313 değer; değişen satırların görüntü denetimi.
4. İnceleme (tek düzeltme turu).
5. Kabul tutarsa: `data/` yedeği, tek yeniden işleme, cevap seti, Windows paketi.
6. 00, 01, kararlar; tek PR.

## Kontrol

- `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest`
- `uv run --no-sync python -m evals.b2_puan --cikti b2.json --taban ~/va-olcum/b2-taban-20261205.json`
- `uv run --no-sync python -m evals.okuma_puan --cikti okuma.json --taban ~/va-olcum/okuma-kapanis-20261206.json`
- `python -I ~/.claude/skills/icm-architect/scripts/links.py .`

---

## Şablon (görev bitince dosya buna döner)

```
# Aktif görev: <ad>

**Durum: plan**

## Görev
## Bitti ölçütü
## Girdiler
## Okunmayacaklar
## Adımlar
## Kontrol
```
