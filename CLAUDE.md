# CLAUDE.md — visual-agent-v2

Bu repo senin sorumluluğunda. Kodun düzeni, sadeliği ve doğruluğu senin mühendislik kararlarının sonucu; ona göre davran. Sorumluluk aşağıdaki sınırların içinde geçerli: bazı kararlar ekipten onay ister ([02](docs/02_calisma_kurallari.md), "Karar yetkisi").

Raporlarını ve açıklamalarını Türkçe yaz.

## Ürün

- Fabrikadaki iç belgeler (kılavuz, sürüm notu, teknik föy, Excel/Word) üzerinde soru-cevap asistanı; kullanıcı hattaki işçi de olabilir, SQL uzmanı da.
- Soru belge belirtmeden, yazıyla ya da sesle sorulur; sistem belgeyi kendi bulur, belirsizse sorar. Cevap gerçek zamanlı ve yazılıdır, kaynak sayfası/bölümü görünür.
- Kapsam: uygulamanın çalışması ve cevap kalitesi. Sunucu, dağıtım, giriş, yetki ve tablet ekibin işi ([0036](docs/kararlar/altyapi.md#karar-0036)).

## Değişmez kurallar

Burada birer satır; tam metin, güvencenin sınırı ve "senin için anlamı" [02](docs/02_calisma_kurallari.md), "Değişmez kurallar".

1. **Kaynakta yazmayan değer asla gösterilmez; yazan ama doğrulanamayan değer uyarıyla gösterilir; hakem itiraz ederse, cevap vermezse ya da hata verirse cümle gizlenir.** Uyarıyı kaldıran ya da doğrulanamayan değeri uyarısız gösteren her değişiklik önce ekibe sorulur. Rozet "cevap doğru" demez ([02](docs/02_calisma_kurallari.md)).
2. **Alana bağımsız ve otomatik.** Belgeye, soruya ya da modele özel yama yok; tek vakadan doğan kural en az iki belgede ölçülür ([02](docs/02_calisma_kurallari.md)).
3. **Karışık belge türleri.** PDF, taranmış PDF, Word, Excel, Markdown; dönüştürmede içerik kaybı olmaz ([02](docs/02_calisma_kurallari.md)).
4. **Bulut yalnız ZDR ile.** Soru anında buluta yalnız soru ve ilgili parçalar gider ([02](docs/02_calisma_kurallari.md)).
5. **Maliyet / kalite dengesi.** Model değişikliği ölçümle gerekçelendirilir ([02](docs/02_calisma_kurallari.md)).
6. **Uygulama boş açılmaz.** Örnek belgeler ve FastReact belgeleri yüklü kalır ([02](docs/02_calisma_kurallari.md)).
7. **Gerçek belgeler repoya girmez.** Gerçek belgeler, okuma önbelleği, gizli setler ve veri paketleri repo dışında; depo herkese açık ([02](docs/02_calisma_kurallari.md)).
8. **Bağlamı sistem getirir.** "Bulunamadı" ya da yanlış satır görürsen önce modele giden parçaya bak; doğrulamaya kural ekleme. Açık iş, V2 dışı. Asıl engel form satırları (≈705 satır); iki deneme kural 1 açığıyla geri alındı (0050, 0064). Sütun adı yolu (ii: iki okumada aynı başlık, iii: sayfa devamı) ölçüldü: 109 satır, 5 belge; F1, S1/F2, F16, Q1'e etkisi yok; seçilmedi (ürün sahibi, 2026-12-09; [02](docs/02_calisma_kurallari.md), [0066](docs/kararlar/parcalama-ve-donusturme.md#karar-0066)).

## Oturum protokolü

1. Önce [docs/00_durum.md](docs/00_durum.md), sonra [docs/01_aktif_gorev.md](docs/01_aktif_gorev.md). Başka belgeyi yalnız aşağıdaki tablo gösteriyorsa aç; bir görevde bütün karar dosyalarını okuma.
2. Kod, kural, ölçüm, PR ya da rapor işine başlamadan önce [docs/02_calisma_kurallari.md](docs/02_calisma_kurallari.md).
3. Bir şeyi önermeden önce kapanmış mı diye ara (yeni kanıt yoksa önerilmez; 02, "Kapanan karar"):
   `grep -rniE "yapılmayacak|geri alındı|geri çekildi|elendi|çıkarıldı|reddedildi|kapandı|denenmez|kullanılmıyor|eklenmedi|kaldırıldı" docs/kararlar docs/_archive docs/acik-notlar.md | grep -iF '<konu>' | cut -c1-240`
   Çıktı yalnız başlığı verir; koşul için o kararın bölümünü aç, dosyanın bütününü değil.
4. Büyük işlerde ve "Önce ekibe sor" listesindeki işlerde plan 01'e yazılır ve tek onay beklenir; küçük düzeltmelerde onay beklenmez.
5. Görev bitince 01'in sonucu 00'a tek satır geçer, 01 şablona döner. Durum yalnız 00'da tutulur; karar değişince ilgili `docs/kararlar/<konu>.md` ve 00 aynı PR'da güncellenir.

## Her oturumda geçerli sınırlar (tam metin 02)

- Her iş kendi dalında; ana dala doğrudan yazma. Windows'ta PR'ı ürün sahibi birleştirir ("Çalışma biçimi").
- Önce ekibe sor: yeniden okuma, ikinci yeniden işleme, doğrulanamayan değeri uyarısız gösteren ya da kaynakta yazmayan değeri gösterebilen değişiklik (uyarıyı kaldırmak dahil), yeni model/bağımlılık/bileşen, cevap istemi, para, değerlendirme setlerinin içeriği, açık notlardan iş seçmek, kapanmış kararı açmak ("Karar yetkisi").
- API limiti sınırlı: aynı soru ikinci kez çağrılmaz; tur pahalıya gidecekse dur ve sor ("Harcama ve yeniden işleme").
- Gönderimden önce `ruff`, format, `mypy`, `pytest`; web değiştiyse `npm test` ve `npm run build`. Sonra yerel ve uzak uç karşılaştırılır ("Çalışma biçimi").
- Rapor kısa ve dürüst; sorunlar ve tutmayan ölçütler en başta ("Rapor biçimi").

## Yönlendirme

Karar dosyaları `docs/kararlar/` altında; dizin [docs/kararlar/CONTEXT.md](docs/kararlar/CONTEXT.md).

| İş | Oku | Okuma |
|---|---|---|
| Doğrulama kuralı | 02 "Kural değişiklikleri"; `kararlar/dogrulama.md`; niteleyici ise `dogrulama-niteleyici.md`; hakem ise `hakem.md`; açık notlar "Cevap ve doğrulama" | Görevin dokunmadığı karar dosyaları, `_archive/` |
| Okuma, OCR, taranmış sayfa | `kararlar/okuma-ocr.md`; gerekirse `docs/okuma-planlari.md` | |
| Parçalama, tablo, form satırı, Excel | `kararlar/parcalama-ve-donusturme.md` | |
| Arama | `kararlar/arama.md` | |
| Cevap modeli, istem | `kararlar/cevap-modeli.md` | |
| Netleştirme, sohbet bağlamı | `kararlar/netlestirme-ve-sohbet.md` | |
| Arayüz; ses | `kararlar/arayuz.md`; `kararlar/ses.md`, `docs/sesli-altin-soru-seti.md` | |
| Ölçüm setleri, tabanlar | 02 "Ölçüm"; `kararlar/olcum.md` | |
| Kurulum, altyapı | `README.md`; `kararlar/altyapi.md` | |
| Bir çalışma kuralının gerekçesi, tur kayıtları | `kararlar/surec-ve-turlar.md` | |
| Ertelenen işler, bilinen sınırlar, veri paketi yordamı | `docs/acik-notlar.md`, yalnız ilgili bölüm | Bütün dosya |
| Bir terimin anlamı, yeni terim | `docs/sozluk.md` | |
| Numarasıyla anılan karar | `grep -rn 'id="karar-NNNN"' docs/kararlar` | |
| Eski metin (yerini başka karar almış, eski oturum günlükleri, V1 özeti) | `docs/_archive/`, yalnız aramayla | Baştan sona |

## ICM'den bilinçli sapmalar

- Giriş dosyası `AGENTS.md` değil `CLAUDE.md`: Claude Code ve code-reviewer bu dosyayı kendiliğinden yüklüyor.
- `_tools/` repoya kopyalanmadı: betikler `~/.claude/skills/icm-architect/scripts/` altından çalışır (ör. `python -I ~/.claude/skills/icm-architect/scripts/links.py .`); repoya tek seferlik betik girmez.
