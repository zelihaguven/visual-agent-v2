# Aktif görev: Doğrulamada kaybolan cevapların tanısı (kod yok)

**Durum: plan** (ürün sahibinin isteği, 2026-12-09; [00](00_durum.md), "Mac oturumundan sonraki ilk iş"). Onay bekliyor.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya en alttaki şablona döner.

## Görev

Doğru parça modele gittiği hâlde cevabı doğrulamada kaybolan soruların günlükteki gerçek tanısı: iki koşu yan yana, kümeler ve her kümeye tek satır kök neden. Kod değişmez, API çağrısı yok, yeniden işleme yok.

**Kapsam (10 günlük vakası):**
- 8 Aralık tabanında kayıp yeri "model alıntısı → doğrulama" olanlar: F8, F13, F15, R3, B1. B3 de kapsamda (tabanda kayıp yeri "parça bağlamı (şekil) + model alıntısı"; ürün sahibi ekledi).
- 9 Aralık'ta düşenler: F14, F18.
- Hakemin süre aşımına uğradığı iki vaka: günlük 2738 (B3 arayüz, 1. koşu) ve 2754 (B6 arayüz, 2. koşu).

## Ön koşul (eksik)

- **8 Aralık koşusunun günlüğü Mac'te yok.** Taban Windows'ta koşuldu (`main` `9c07460`, günlük 2701–2734). Mac'teki günlükte 8 Aralık kaydı yok ve **numaralar çakışıyor**: Mac'teki 2697–2768, 9 Aralık koşusu. Taban dosyası yalnız özet taşıyor (sorun türü, doğru parçanın sırası); modelin alıntısı, `problem_details` ve kaynak listesi yok.
- Ürün sahibi Windows'ta repo kökünde şunu koşar ve çıkan dosyayı Mac'te `~/va-denetim/v2/gunluk-20261208.json`'a koyar (repo dışı, kural 7):
  `uv run python -c "import sqlite3,json; c=sqlite3.connect('data/visual_agent.db'); c.row_factory=sqlite3.Row; json.dump([dict(r) for r in c.execute('select id,created_at,question,result_kind,verification_status,problems,problem_details,diagnosis from question_log where id between 2701 and 2734')], open('gunluk-20261208.json','w',encoding='utf-8'), ensure_ascii=False)"`
- Dosya gelmezse tanı yalnız 9 Aralık günlüğüyle yapılır; 8 Aralık sütununa taban dosyasındaki özet yazılır, "iki koşu yan yana" ölçütü tutmamış sayılır.
- Günlük numaraları belgede makineyle yazılır: W2714 (Windows, 8 Aralık), M2709 (Mac, 9 Aralık). 0062'deki W/M kullanımıyla aynı.

## Bitti ölçütü

- Her vaka için iki koşu yan yana (8 Aralık W, 9 Aralık M; hakem vakalarında aynı soru öbür koşularla):
  - modelin seçtiği alıntı (günlükteki ham çıktıdan);
  - doğrulamanın gizleme gerekçesi (`problem_details`);
  - doğru hücrenin parçası modele gitti mi, sırası kaç, parça hücreyi tam taşıyor muydu (parça metni `data/` dizininden; kaynak listesindeki `text_sha256` ile aynı parça olduğu denetlenir);
  - iki koşuda neyin farklı olduğu.
- Kümeler: her vaka tek kümede ("alıntı kesik ya da eksik hücre", "alıntı başka parçadan", "cümlede alıntıda olmayan sayı", "hakem süre aşımı" ve gerekirse başka); her kümeye vaka sayısı ve tek satır kök neden.
- Öneri yazılabilir, uygulanmaz. Çözümü cevap istemine dokunan küme "ekip kararı" diye işaretlenir.
- Çıktı tek sayfa, [0065](kararlar/olcum.md#karar-0065)'in altına "Tanı" bölümü olarak eklenir. Gerçek belge metni yalnız tanı için gereken hücre kadar alıntılanır.
- Rapor [02](02_calisma_kurallari.md), "Rapor biçimi"; en sonda karar gerektirenler numaralı.

## Girdiler

- `docs/02_calisma_kurallari.md`
- `docs/kararlar/olcum.md` (0065), `docs/kararlar/dogrulama.md` (yalnız günlükte geçen gizleme gerekçelerinin kararları, aramayla), `docs/kararlar/hakem.md` (0061, süre sınırı)
- Repo dışı: `~/va-denetim/v2/taban-20261208.json`, `~/va-denetim/v2/gunluk-20261208.json` (ön koşul), `data/visual_agent.db` (Mac günlüğü M2697–M2768 ve parçalar)

## Okunmayacaklar

- `docs/_archive/` (yalnız aramayla)
- Görevin dokunmadığı karar dosyaları: `arama.md`, `arayuz.md`, `ses.md`, `altyapi.md`, `netlestirme-ve-sohbet.md`, `okuma-ocr.md`, `parcalama-ve-donusturme.md`, `surec-ve-turlar.md`, `dogrulama-niteleyici.md`
- `docs/acik-notlar.md`'nin bütünü

## Adımlar

1. Ön koşul dosyası gelince 34 kaydın taban dosyasındaki günlük numaralarıyla eşleştiği denetlenir (soru metni aynı).
2. On vakanın iki koşusu repo dışı tek seferlik betikle (scratchpad) yan yana dökülür.
3. Kümeleme ve kök nedenler; öneriler, ekip kararı işaretiyle.
4. 0065'in altına "Tanı" bölümü; 00'a tek satır; 01 şablona döner. Tek PR.

## Kontrol

- `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest`
- `python -I ~/.claude/skills/icm-architect/scripts/links.py .`
- API çağrısı yok: OpenRouter kullanımı başta ve sonda aynı.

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
