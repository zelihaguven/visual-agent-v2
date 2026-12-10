# Aktif görev: kaynak etiketine sayfa numarası ve ürün adı (V3 adım 6, ikinci parça)

**Durum: sürüyor** (ürün sahibi onayı 2026-12-10; nitelik adı nötr: `sayfa_bandı`)

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya bu şablona döner.

## Görev

Cevap modeline ve hakeme giden kaynak etiketine sayfa numarası ve ürün adı (sayfa bandı) eklenir. Dayanak: [0071](kararlar/arama.md#karar-0071) (18 B, V2 elle kapanış 1 ve 12: doğru parça modele gidiyor, model sayfayı ve ürünü bilmiyor). Dal `v3-kaynak-etiketi`. Yeniden işleme, yeniden vektörleme, yeniden okuma yok.

## Bitti ölçütü

- pytest, ruff, format, mypy geçer; günlük tekrarında gösterilen/gizlenen cümle listesi ana dalla aynı.
- Ölçüm: V3 seti 110 koşu ve V2 elle kapanış 1 ve 12 ikişer kez; bulut en çok 0,50 $.
- Birleştirme şartı: gösterilen uydurma 0, uyarısız yanlış 0, cevaba ulaşan 72'den geri gitmez, QM en az 27/28. 18 A, 18 B, V2 1 ve 12 önce/sonra ayrıca yazılır.
- Tutmazsa kod geri alınır, ölçüm karara yazılır; ikinci tur yok.

## Girdiler

`src/visual_agent/generation/sources.py` (`format_sources`), `generation/helpers.py` (`judge_message`), `catalog/identifiers.py`, `ask/steps.py` (`retrieve`), `domain/result.py` (`Hit`); `~/va-denetim/v3/test-seti.json`, `olcum-20261210-adim5/`.

## Okunmayacaklar

Doğrulama, okuma ve parçalama karar dosyaları; `_archive/`.

## Adımlar

1. `IdentifierIndex.page_band(doc_id)`: sayfaların en az %60'ında (en az 3 sayfa) aynen yinelenen, harf içeren tablo hücreleri; ilk istenişte hesaplanır, bellekte kalır. Parça kaydı değişmez.
2. `Hit.band` alanı ve `sources.label_fields(hit)`; `format_sources` ve `judge_message` aynı işlevi kullanır (`sayfa`, `sayfa_bandı`).
3. `retrieve` adımı modele gidecek parçalara bandı yazar.
4. Günlük tekrarı (ana dal / dal), ölçüm, karar 0072 ([cevap modeli](kararlar/cevap-modeli.md)) ve 00'da V3 satırı.

İstem dosyaları, şema, `verification/`, `ingest/`, `retrieval/` ve `PromptSource` değişmez.

## Kontrol

Tahmin: kod ≈ 35 satır, test ≈ 60 satır; yeni dosya yok.
