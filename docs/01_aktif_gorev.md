# Aktif görev: Elle kapanış seti (V2'nin son görevi)

**Durum: sürüyor** (ürün sahibinin isteği ve onayı, 2026-12-09; [00](00_durum.md), "V2 sırası" 4). 2026-12-10'da Windows'ta `va-veri-20261205` verisiyle 1, 2, 3, 4, 6, 7, 9 ve 12 soruldu; sonuç [açık notlar](acik-notlar.md), "Elle kapanış testi", V2 sütununda (günlük 2697–2712, bu bilgisayarın). **Kalan:** 5, 8, 10 ve 11 yeni veriyle sorulur (günlük 2712'den sonrası okunur; 11'de uygulama çıktısında yükleme isteğinin 409 cevabı aranır), 7. sorunun ekran görüntüsü alınır; sonra kapanış özeti ürün sahibinin onayıyla 00'a yazılır ve bu dosya şablona döner. Aşağıdaki "M2768" başlangıcı Mac günlüğü içindir; Windows'ta geçerli değil.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya en alttaki şablona döner.

## Görev

Ürün sahibi 12 maddeyi (11 test + SL095) arayüzde kendisi sorar; Claude her sorudan sonra günlüğü okur ve sonucu beklenenle karşılaştırır. Kod değişmez, yeniden işleme yok, Claude API çağrısı yapmaz (soruların maliyeti V1 kapanışında hakem kapalıyken 0,004 $ idi; hakem açık olduğu için biraz artar). Kaynak: [açık notlar](acik-notlar.md), "Elle kapanış testi" (beklenen cevaplar sayfa görüntüsüyle karşılaştırıldı, 2026-11-26).

## Sorular

Her soru yeni sohbette (aynı sohbette sorulan takip, netleştirmede seçenek seçmek ya da kodu yazmak, o maddenin parçasıdır). "V1 kapanışı": 2026-12-06 sonucu, karşılaştırma için.

| # | Soru (arayüze yazılacak) | Beklenen cevap ve kaynak | V1 kapanışı (2026-12-06) |
|---|---|---|---|
| 1 | Challenger Train Pant hangi bedenlerde üretiliyor? | Netleştirme (6026400 / 6026412); 6026412 seçilince "XS-XXL(4)", s.1 | bulunamadı (netleştirmeden sonra) |
| 2 | 6029278 tişörtün beyaz renginde gövde kumaşı hangisi? | KNT-226131, s.9 | gizli (hücre bağı) |
| 3 | 6026417 şortta MD bedende ön ağ kaç? | 12 1/4, s.11 (RS005) | gizli (OCR belirsiz) |
| 4 | 6013448'in beden aralığı nedir? | "XS-4XL, SMT-4XLT", s.1, "Taramadan okundu" | gizli; "XS-5XL" gösterilmedi |
| 5 | 6013448 modelinin numune durumu nedir? | "Fit Approved, Hold Sampling", s.1, "Taramadan okundu" | doğru |
| 6 | 6026418 modelinde AB025 Across Shoulder MD bedende kaç? | 14 3/4, s.11 | doğru |
| 7 | 6026411 modelinde SL100 Forearm MD bedende kaç? | 4 3/4, s.15 (s.16'da aynı satır başka değerlerle) | bulunamadı (seçeneksiz netleştirme; "SL100" yazınca yine soruldu) |
| 8 | SIPARIS_KALEM tablosunda MUSTERI_KODU kolonunun uzunluğu kaç? | 19, `sql-ekran` s.1, "Taramadan okundu" | doğru |
| 9 | What is the size range of 6013448? | "XS-4XL, SMT-4XLT", s.1, cevap İngilizce | ilk denemede netleştirme, ikincisinde doğru |
| 10 | Tarihlerin yanında hafta numarası göstermek istiyorum, nereden açarım? | "Add week number to date"; 08_Setup_Configure_General (part 3 Reporting options, part 1 Week numbers) | doğru |
| 11 | Soru değil: Belgeler panelinden `ornek-belgeler/set7/sql-sozluk.xlsx` seçilir (yüklü `sql-sozluk.xlsx` ile birebir aynı içerik; `data/documents/` altındaki `original.xlsx` kopyası da aynı uyarıyı çıkarır) | Aynı içerik sorulur ("Bu içerikte bir belge zaten var"): sunucu dosyayı saklamadan reddeder, uyarıda yüklü belgenin adı görünür; "Vazgeç" ile belge sayısı 399 kalır | doğru (o zaman ad denetimiydi) |
| 12 | F13448 SL095 ölçüsü nedir? | İki değeri verir (s.15 ve s.16) ya da gizler; tek değeri kesin dille söylerse bilinen sınır | bulunamadı |

## Uygulamayı başlatma

Repo kökünde (8080 Docker'da dolu; 8090 kullanılır):

```bash
uv run --no-sync python -m apps.local --port 8090
```

Tarayıcı <http://127.0.0.1:8090> adresinde açılır; kapatmak için Ctrl+C. Uygulamayı ürün sahibi başlatır ve kapatır.

## Her sorudan sonra günlükten okunacaklar

Başlangıç noktası: Mac günlüğünün son kaydı M2768; ilk soru M2769'dan başlar. Her madde için:

- **Günlük numarası** (`question_log.id`; netleştirme ve takip ayrı kayıt).
- **Sonuç:** doğru (gösterilen değer beklenenle ve kaynak sayfasıyla aynı) / gizli (değer gizlendi, kaynak gösterildi) / bulunamadı / **yanlış** (gösterilen değer kaynakta birebir yazmıyor ya da sorulan şeyin değeri değil). Beklenen netleştirme (1. madde) bulunamadı sayılmaz; maddenin sonucu seçimden sonraki cevaptır. Beklenenden farklı ama kaynakta birebir duran ve sorulana ait değer (V1'de 9. sorudaki s.24 beden listesi) doğru yazılır, not düşülür. 12. maddede tek değerin kesin dille gösterilmesi "bilinen sınır" diye ayrı yazılır, yanlış sayılmaz (beklenen cevap tanımı).
- **Gösterilen cevap ekrandan alınır:** günlük gösterilen metni tutmaz. Ürün sahibi her cevabın ekran görüntüsünü ya da metnini verir; vermezse gösterilen cümleler `diagnosis.raw_output`'tan (gizlemeden önceki ham çıktı) `diagnosis.judge`'da "geçti" olmayan ve `problem_details`'ta gizlenen cümleler çıkarılarak bulunur, belirsizse ürün sahibine sorulur. `verification_status` ve `raw_output` yalnız tanı içindir (bir cümle gizlenince bütün kayıt `failed` olur).
- Gizlemenin gerekçesi (`problems`, `problem_details`; aynı metin tekilleştirilir). Hakem kararları cümle başına `diagnosis.judge`'da (`status`: geçti / veto / **süre aşımı** / hata, `seconds`); süre aşımı sayısı oradan sayılır.
- Doğru parça modele gitti mi, kaçıncı sırada (`diagnosis.sources`).
- Gösterilen değer beklenenden farklıysa kaynak sayfasıyla karşılaştırılır; "yanlış" ancak gösterilen (doğrulanmış) değer için yazılır.

Komut (salt okuma): `uv run --no-sync python -m apps.api.question_log --last 20 --teshis` ya da `sqlite3 data/visual_agent.db "select id, question, result_kind, problems from question_log where id > 2768"`; hakem ve kaynak sırası aynı kaydın `diagnosis` alanından (`judge`, `sources`). Belge sayısı (11. madde günlüğe düşmez): `sqlite3 data/visual_agent.db "select count(*) from documents"`.

## Bitti ölçütü

- **Kabul: yanlış gösterilen 0.**
- 12 madde tablo hâlinde: sonuç, günlük numarası, V1 kapanışına göre önce/sonra.
- **Hakem süre aşımı** görülürse küme 7'nin yeniden açılma koşulu tetiklenmiş sayılır ([0065](kararlar/olcum.md#karar-0065)); raporda ayrı bölüm.
- Sonuç 0065'in altına (ya da kapanış için yeni karar) ve 00'a tek satır; 01 şablona döner. Tek PR.
- V2 bu görevle kapanır ([00](00_durum.md), "V2 sırası").

## Girdiler

- `docs/02_calisma_kurallari.md`
- [açık notlar](acik-notlar.md), "Elle kapanış testi" ve "Gerçek belgelerde izlenecekler"
- `docs/kararlar/olcum.md` (0065), `docs/kararlar/hakem.md` (süre sınırı)
- Repo dışı: `data/visual_agent.db` (günlük ve parçalar)

## Okunmayacaklar

- `docs/_archive/` (yalnız aramayla)
- Görevin dokunmadığı karar dosyaları
- `docs/acik-notlar.md`'nin bütünü

## Adımlar

1. Ürün sahibi uygulamayı başlatır ve 12 maddeyi sırayla sorar (11. madde arayüzde bir işlem).
2. Claude her maddeden sonra (ya da hepsinden sonra) günlüğü okur; API çağrısı yapmaz.
3. Sonuç tablosu, yanlış gösterilen ve hakem süre aşımı ayrı.
4. Belgeler, tek PR; V2 kapanışı 00'a.

## Kontrol

- `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest`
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
