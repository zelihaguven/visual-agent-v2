# Aktif görev: Elle kapanış seti (V2'nin son görevi)

**Durum: onaylandı** (ürün sahibinin isteği ve onayı, 2026-12-09; [00](00_durum.md), "V2 sırası" 4). Sorular henüz sorulmadı; ürün sahibi daha sonra soracak. Yeni oturumda: ürün sahibi soruları sorduğunu söyleyince günlük M2768'den sonrası okunur (aradaki başka kayıtlar soru metniyle ayıklanır), sonuç aşağıdaki "Bitti ölçütü"ne göre yazılır.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya en alttaki şablona döner.

## Görev

Ürün sahibi 12 maddeyi (11 test + SL095) arayüzde kendisi sorar; Claude her sorudan sonra günlüğü okur ve sonucu beklenenle karşılaştırır. Kod değişmez, yeniden işleme yok, Claude API çağrısı yapmaz (soruların maliyeti V1 kapanışında 0,004 $ idi). Kaynak: [açık notlar](acik-notlar.md), "Elle kapanış testi" (beklenen cevaplar sayfa görüntüsüyle karşılaştırıldı, 2026-11-26).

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
| 11 | Soru değil: Belgeler panelinden yüklü bir belge yeniden seçilir (`data/`'daki `sql-sozluk.xlsx`) | Yüklemeden önce aynı adlı dosya sorulur; "Vazgeç" ile belge sayısı 399 kalır | doğru |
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
- **Sonuç:** doğru (gösterilen değer beklenenle ve kaynak sayfasıyla aynı) / gizli (değer gizlendi, kaynak gösterildi) / bulunamadı (netleştirme dahil, ayrı yazılır) / **yanlış** (gösterilen değer beklenenden farklı).
- Gizlemenin gerekçesi (`problems`, `problem_details`). Hakem kararları da burada: veto "hakem: değer sorulan şeyin değeri değil" (ya da başka veto gerekçesi), **"hakem: süre aşımı"**, "hakem: hata".
- Doğru parça modele gitti mi, kaçıncı sırada (`diagnosis.sources`).
- Gösterilen değer beklenenden farklıysa kaynak sayfasıyla karşılaştırılır; "yanlış" ancak gösterilen (doğrulanmış) değer için yazılır.

Komut (salt okuma): `sqlite3 data/visual_agent.db "select id, question, result_kind, verification_status, problems from question_log where id > 2768"`; gösterilen metin ve kaynak sırası aynı kaydın `diagnosis` alanından (`raw_output`, `sources`).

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
