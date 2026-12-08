# Aktif görev: Mac oturumu (V2)

**Durum: plan** (adımların sırasını ürün sahibi 2026-12-08'de verdi; plan henüz onaylanmadı, Mac oturumunun başında tek onay beklenir). Windows'ta açılan oturum bu göreve başlamaz.

Durum değerleri: plan | onaylandı | sürüyor | bitti. Görev bitince sonucu [00_durum.md](00_durum.md)'ye tek satır geçer ve bu dosya en alttaki şablona döner.

## Görev

Mac'te tek oturum: hakemli cevap seti tabanını kurmak, iki okuma denemesini yapmak, tek yeniden işlemeyi koşmak, hakem açıkken değerlendirmek ve Windows paketini üretmek.

## Bitti ölçütü

- Kabul ölçütü tutar ([02](02_calisma_kurallari.md), "Ölçüm"): gösterilen yanlış tabandan artmaz; koruma ihlali 0, gerileme 0; metinli sayfada doğru değer bozulmaz; canlıda doğrulanmış yanlış 0.
- Taban 7 ve 11: çevrimiçi koşu ile `--offline` koşu aynı sonucu verir; yanlış gösterilen 0; hakemin gizlediği doğru cümle vaka vaka, 40/40'tan düşen her soru tek satır yazılır ([0062](kararlar/olcum.md#karar-0062)).
- Önce/sonra karşılaştırması yazılır: 33 V2 sorusu 8 Aralık tabanına göre (doğru gösterilen 9, yanlış 0), 13 arayüz sorusu `hakem-ac` ölçümüne göre (doğru gösterilen 8, yanlış 0) ([00](00_durum.md), "Son ölçüm").
- Adım 2 ve 3'ün her biri kendi dalında; inceleme ikinci kez kural 1 açığı bulursa değişiklik geri alınır, açıklar koruma testi kalır ([02](02_calisma_kurallari.md), "Kural değişiklikleri").
- Windows paketi üretilir; adı ve sha256'sı 00'a yazılır.
- **Sınırlar** (ürün sahibinin 2026-12-08 Mac planı): bulut toplam ≤ 1,50 $; yeniden işleme 0,50 $'ı aşarsa dur. Cevap istemi ve hakem istemi değişmez.
- **Bütçe, adım 5'ten önce** (ürün sahibi, 2026-12-08): kalan bütçe ve adım 5'in tahmini yazılır. Yetmiyorsa yalnız 13 arayüz sorusu üç yerine bir kez koşulur; başka kırpma yok. Taban 7 ve 11 adım 5'te `--offline` koşulmaz (yeniden işlemeden sonra parçalar değişir, önbellek yeni parçaları ölçemez). Yine yetmiyorsa dur ve sor.
- **Birleştirme** (ürün sahibi, 2026-12-08; yalnız bu Mac oturumu ve yalnız adım 2 ile 3'ün dalları için, başka dala ya da oturuma taşınmaz): bu iki dal, code-reviewer'da Critical/Required kalmadıysa ve dalın kabul ölçütü tuttuysa birleştirilir ([02](02_calisma_kurallari.md), "Çalışma biçimi").
- **Adım 2 ve 3 bağımsız:** iki dal da `main`'den açılır, üst üste kurulmaz. Her dal ölçüm kopyasında tek başına ölçülür (B2 + 313 değer); yalnız kabulü tutan dal birleşir. Biri düşerse öbürü sürer; yeniden işleme yalnız birleşen dalın belgelerinde koşar. İkisi de düşerse adım 4 ve 6 atlanır, adım 5 hakemli tabanın kaydı olarak yine koşar.
- **Adım 5'te gösterilen yanlış çıkarsa:** `data/` yedeği geri yüklenir, iki dal da geri alınır, vaka koruma testi olarak kalır, Windows paketi üretilmez (eski paket geçerli kalır). Hangi dalın açtığı canlıda değil ölçüm kopyasında, önbellekten aranır; ayrıştırma dal başına ayrı bir yeniden işleme gerektiriyorsa yapılmaz: dur, nedenini ve alternatifini ürün sahibine yaz. "Oturum başına en çok bir yeniden işleme" bu oturumda da geçerli.
- Okuma değişiklikleri önce ölçüm kopyasında, önbellekten, bulut kapalı ölçülür (B2 + 313 değer); gerçek yeniden işleme yalnız 4. adımda.
- Adım 2 kabul: F3–F5 açılır, açılan her değer sayfa görüntüsüyle doğru; B2'de gösterilen yanlış artmaz; 313 değerde değişen her değer listelenir.
- Adım 3 örneği: kod değişmeden önce, sabit tohumla, en az üç belgeden ve yalnız eşlemenin değiştirdiği satırlardan seçilir; bu satırlar 40'tan azsa hepsine bakılır ve sayı rapora yazılır.
- Adım 3 kabul: 40 satırlık örnekte yanlış bağ 0 (sayfa görüntüsüyle); B2 ve 313 değer gerilemez; F1, F2, F16 için doğru satırın parçası ne taşıyor (önce/sonra) yazılır.
- Adım 5 kabul: yanlış gösterilen 0; doğru gösterilen gerilemez.

## Girdiler

- `docs/02_calisma_kurallari.md` (her adımda)
- Adım 1 ve 5: `docs/kararlar/olcum.md` (0062, 0039), `docs/kararlar/hakem.md` (0061)
- Adım 2: `docs/kararlar/dogrulama.md` (0054: doğrulayıcı yolu kapandı, kalan yol okumada), `docs/kararlar/okuma-ocr.md` (yalnız belirsiz işaretle ilgili kararlar)
- Adım 3: `docs/kararlar/parcalama-ve-donusturme.md` (0050), `docs/kararlar/dogrulama.md` (0052)
- Adım 5: `docs/acik-notlar.md`, "Gerçek belgelerde izlenecekler"
- Adım 6: `docs/acik-notlar.md`, "Windows'a veri gönderme"
- Repo dışı: okuma tabanları `~/va-olcum/okuma-kapanis-20261206.json` ve `~/va-olcum/b2-taban-20261205.json` (Mac); 13 arayüz sorusu `data/gercek-belgeler/`; 33 soruluk taban Windows'ta `~/va-denetim/v2/taban-20261208.json` ve `taban-20261208.duzeltme.md`. İkisini Mac oturumundan önce ürün sahibi taşır; Mac'teki yeri aynı yol, `~/va-denetim/v2/`. Dosya yoksa adım 5'te 33 soru yine ölçülür, rapora "önce/sonra yok" yazılır ve bitti ölçütü tutmamış sayılır
- Terimler: [sozluk.md](sozluk.md) ("taban" ile "Taban 7 / Taban 11" ayrımı)

## Okunmayacaklar

- `docs/_archive/` (yalnız aramayla)
- Görevin dokunmadığı karar dosyaları: `arama.md`, `arayuz.md`, `ses.md`, `altyapi.md`, `netlestirme-ve-sohbet.md`, `cevap-modeli.md`, `surec-ve-turlar.md`, `dogrulama-niteleyici.md`
- `docs/okuma-planlari.md` ve `docs/acik-notlar.md`'nin bütünü (yalnız yukarıda adı geçen bölümler)

## Adımlar

Ayrıntıların kaynağı: ürün sahibinin 2026-12-08 Mac planı.

1. **Hakemli taban 7 ve 11:** bir kez çevrimiçi (önbellek hakem cevaplarıyla yenilenir; tahmini 0,15–0,25 $), sonra bir kez `--offline` ([0062](kararlar/olcum.md#karar-0062)). Ölçümde hakem 30 sn sınırla önbellekten çalışır; her koşuda 2,5 sn'yi aşan hakem çağrısı sayısı ayrıca yazılır (uygulamada gizlenirdi).
2. **Belirsiz işaretin okumada hücreye bağlanması** (dal `isaret-hucre-okuma`): 0054'ün kalan yolu; doğrulayıcıda yeniden denenmez ([0054](kararlar/dogrulama.md#karar-0054)).
   - Okuma, tablo satırı parçasında belirsiz sözcüğü hücresiyle yazar (biçimi Claude Code seçer, gerekçesini yazar; kural sürümü artar).
   - Doğrulayıcı yalnız değerin hücresi ya da onun etiketi / satır adı belirsizse gizler; hücre bilgisi yoksa bugünkü gibi davranır.
   - Koruma: 0054'teki 45 vaka ve xfail'ler; DE141 ("3 3/4", görüntüde "¾") gizli kalır.
3. **Form satırları** (dal `form-satiri-2`): 0050'nin tek yeniden denemesi ([0050](kararlar/parcalama-ve-donusturme.md#karar-0050)). Oturum 2'deki yaklaşım (iki okumada aynı çifti veren satırlara etiket-değer eşlemesi), tek deneme; 0050'nin koruma testleri değişmeden geçer.
4. **Tek yeniden işleme:** oturumun sonunda, yalnız kural sürümü değişen belgelerde; önce okuma setiyle önbellekten ölçülür ([02](02_calisma_kurallari.md), "Harcama ve yeniden işleme"). Önce `data/` yedeği alınır; süre, belge sayısı, bulut isteği ve maliyet yazılır; "Eski kural" 0 olmalı.
5. **Değerlendirme, hakem açık** (önce 33 soruluk taban dosyası Windows'tan Mac'e taşınır): B2, 313 değer, taban 7 ve 11, 33 V2 sorusu birer kez, 13 arayüz sorusu üçer kez; önce/sonra yukarıdaki tabanlara göre. Yanlış gösterilen her cevap tek satır yazılır.
6. **Windows paketi** ([açık notlar](acik-notlar.md), "Windows'a veri gönderme"): yeni paket, sha256 ve açık notlar güncellenir; eski paket geçersiz.
7. **Başlık onayı:** tek soru B2, ürün sahibine sorulur (danışman önerisi, ürün sahibi kabulü, 2026-12-08; V2 bitiş çizgisinde ayrı madde değil, [00](00_durum.md), "V2 sırası").

## Kontrol

- Her daldan önce: `uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run pytest`
- Okuma seti (adım 2, 3 ve 5; ücretsiz): `uv run --no-sync python -m evals.b2_puan --cikti b2.json --taban ~/va-olcum/b2-taban-20261205.json` ve `uv run --no-sync python -m evals.okuma_puan --cikti okuma.json --taban ~/va-olcum/okuma-kapanis-20261206.json`
- Taban 7 ve 11: `uv run python -m evals.run_questions --set <set klasörü> --work <çalışma klasörü>` (Mac'teki taban klasörleriyle; komut README, "Ölçüm"), sonra aynı komut `--offline` ile; iki çıktı aynı olmalı
- Belgeler: `python -I ~/.claude/skills/icm-architect/scripts/links.py .`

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
