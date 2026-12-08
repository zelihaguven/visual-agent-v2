# Kararlar: Süreç ve turlar

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Karar belgeleri

<a id="karar-0031"></a>

### 0031: Dondurma (2026-11-26)

Arşivde: [_archive/kararlar-eski.md](../_archive/kararlar-eski.md#karar-0031). Dondurma [0033](#karar-0033) ile kalktı.

<a id="karar-0033"></a>

### 0033: Dondurma kalktı; kod sadeleştirmesi (dosya birleştirme, istemci katmanı)
Tarih: 2026-11-27. Ürün sahibi kararı: dondurma (0031) "mevcut kod yapısını bozmayan" sadeleştirme için kalktı; yeniden indeksleme hariç. Dal: `sadelestirme`.

**Neden.** Paylaşım paketi hazırlanırken `src/visual_agent` 65 dosya bulundu. Salt okunur inceleme (2026-11-27): ölü kod yok (her üst düzey ad üretim kodunda kullanılıyor); tek yerden kullanılan küçük modüller ve aynı alanları kopyalayan bir istemci katmanı var.

**Ne değişti (davranış aynı; kural sürümü, istemler, parça ve indeks değişmedi).**
- Tek kullanıcılı modüller kullanıcısına taşındı: `retrieval/normalization` → `encoders`, `fusion` → `hybrid` (`ScoredChunk` → `qdrant_store`); `generation/parse` → `sources`; `conversation/grounding` → `verification/text` (paket kalktı); `domain/conversation` → `domain/result`; `ask/related` → `orchestrator`; `catalog/snapshot` → `identifiers`; `ingest/plain_text` → `markdown`; `ingest/docling_parser` → `tools`.
- Yardımcı model çağrıları tek dosyada: `generation/json_model`, `intent`, `translate`, `rewrite`, `topic` → `generation/helpers.py`. Aynı adlı sabitler önek aldı (`_PROMPT` → `_INTENT_PROMPT` vb.); istem metinleri ve sabitler eskileriyle birebir karşılaştırıldı, fark 0. `ask/intent.py` ile `generation/intent.py` ad karışıklığı kalktı.
- İstemci katmanı: `ModelClients`, `ask_deps()` ve `apps/api/services._ModelClients` yerine tek `build_ask_deps()`. `AskRuntime` kurulmuş `AskDeps`'i tutar, her soruda yalnız `catalog` ve `identifiers` alanlarını `dataclasses.replace` ile yeniler (önce de her soruda katalog yeniden okunuyordu). Açılıştaki ısınma katalogu okumaz, boş yer tutucu verir: zamanlama öncekiyle aynı (inceleme bulgusu; ilk hâli katalogu ısınmada okuyordu).
- Kapsam ölçümü: `encoders.py` dosya düzeyinde hariç tutulmaz; yalnız model yükleyen sınıflar (`# pragma: no cover`). İndeksi etkileyen `normalize_for_bm25` taşındığı yerde ölçümde kalır.
- `AskOutcome`'da `translation_failed` açıklaması yanlış alanın (`helper_providers`) altındaydı; düzeltildi.

**Sonuç.** `src/visual_agent` 65 → 51 dosya (15 silindi, 1 açıldı: `generation/helpers.py`). Satır (`809e3ce`'ye göre): `src` −35, `apps` +4, `evals` ve `pyproject.toml` +6, `tests` +33 (güçlendirilen bağlantı testi); toplam +8. Kazanç dosya sayısında ve kaldırılan iki türde (`ModelClients`, `_ModelClients`), satırda değil (taşıma). Test değişiklikleri import düzeltmesi; yalnız `test_ask_clients.py` yeni fonksiyona göre yeniden yazıldı. Bağlantı testi artık çeviri, takip tamamlama ve niyet çağrılarının yardımcı modele ve yardımcı sağlayıcısına gittiğini isteğin gövdesinden doğrular. Yardımcı model cevap modeline bağlanınca test kalıyor (bilerek bozularak denendi).

**Bilinen kalan.** `apps/web/src/limits.ts` yorumu `MAX_QUESTION_CHARS` için hâlâ eski yolu (`domain/conversation.py`) gösteriyor; doğrusu `domain/result.py`. Bu işin kapsamında arayüz dosyasına dokunulmadı; davranışı etkilemez (`tests/test_web_limits.py` yalnız sayıyı karşılaştırır).

**Yapılmayanlar.**
- **`AskOutcome`'un `AskState`'ten alanları elle kopyalaması kaldı.** Kopya açık ve tip denetimli; yansıma ile kopyalamak tip güvenliğini düşürür, teşhis alanlarını alt modele taşımak `AskOutcome`'un 19 kurulduğu yeri ve soru günlüğünü değiştirir. Kazanç yok.
- **BM25 metin biçimi (`normalize_for_bm25`) doğrulamadaki kurallarla (`canon_chars`, `turkish_lower`) ortaklaştırılmadı.** İki yerde aynı kurallar elle eşit tutuluyor; ortak yardımcı BM25 vektörlerini değiştirebileceği için yeniden indeksleme ister (ekip kararı). Değiştirilirse iki yer birlikte değişmeli.

**Bu bilgisayarda test notu.** Windows kopyasında `core.autocrlf=true` olduğu için dondurulmuş dosyaların sha256 testleri (`test_committed_set_a_files_are_the_frozen_ones`, `test_scoring_is_frozen`, `test_measurement_scripts_are_frozen`) `main`'de de kalıyor (CRLF); bu işle ilgisi yok, CI (Linux) etkilenmez.

<a id="karar-0037"></a>

### 0037: 2 Aralık turu: kapsam, küçük işler, B2, belge grupları, Lacoste
Tarih: 2026-12-02. Mac. Ürün sahibinin kararları turdan önce verildi, yeniden tartışılmadı.

**Kapsam (ürün sahibi).** Gereksiz netleştirmeler (Rev A/B aynı değerde revizyon sorusu, beden yazılıyken
ölçü sorusu, ürün adını taşımayan üçüncü aday) olduğu gibi kalır; açılış ekranına son sorular listesi
eklenmez. İkisi "kapandı, yapılmayacak". İngilizce soruda yalnız sunucu metinleri İngilizce; arayüz Türkçe.
Belge grubu yüklerken seçilir.

**Hazırlık ve yeniden işleme.** #185 (takip sorusu) ve #186 (yeniden işleme kuralları: B1, B4, okuyucu ham
çıktı önbelleği, bulut istekleri sıralı) birleşti. B2 seti `a967210e…` (SL095'in iki maddesi "ayırt
edilemez": s.11 tek başına hangi değerin Tall olduğunu göstermiyor); eski `dbb72b0f…` geçersiz. Set
ürün sahibinin yapıştırdığı metinden CRLF satır sonuyla kuruldu, özet tuttu. `arayuz-sorulari-20261201.md`
Mac'te yoktu; ürün sahibi "belgelerden kendin soru yaz" dedi: `arayuz-sorulari-20261202.md` (RL 6, Bold 7;
beklenenler sayfa görüntüsünden doğrulanmış tablolardan). Yedek `data-yedek-20261202`. Kural 28 ile
yeniden işleme: 32 belge, 1 sa 9 dk, 152 bulut çağrısı, 10 kez 429 (yeniden denemeyle geçti), devre 0.

**Küçük işler (#187).** (1) Tamamlanan soruda eksi işaretli sayı denetlenir; eksi işareti sayıda kalır,
tireli sözcük bütündür (ilk hâl inceleme ile düzeltildi: -5→5, 6-9→9, PNT-1162→1162 yeniden reddediliyor).
(2) PDF kaynağında bölüm yolu arayüzde. (3) Aynı adlı belgeler netleştirme düğmesinde "Föy", "Föy (2)"
(modele giden adla aynı kural, `distinct_names`). (4) Sunucu metinleri cevap dilinde, tek yerde
(`domain/messages.py`); gizlenen cümle metni sunucudan (`notice`). (5) Belge grubu: `doc_group` sütunu,
eklenirken bir kez konu adından dolar (konu sütunu kalır; geri almak için sütun düşürülür); konu
birleştirmesi konusunu izleyen grubu da değiştirir, seçilmiş gruba dokunmaz. (6) Süre sınırları ve
`top_k` `Settings`'te, değerler aynı. (7) `.gitattributes`: donmuş dosyalar LF.

**B2 turu (#188).** Ölçüm aracı `evals/b2_puan.py` kural değişikliğinden önce sabitlendi, ölçüm sırasında
değişmedi. Her adım ayrı commit; ölçüm birikimli, 9 belge (RL, QM v8.3, Bold, 6 föy) önbellekten işlendi
(işleme başına ≈7 dk, 3–4 bulut çağrısı: önbelleğe yazılmayan şekil okumaları).

| Adım | Hedef doğru (gizli) /110 | Yanlış (gösterilen) | Koruma ihlali | Gerileme | 313 değerde yanlış gösterilen |
|---|---|---|---|---|---|
| Taban (kural 28) | 0 (0) | 0 | 0 | 0 | 0 |
| (a) rowspan yer tutucu, tek başına | 5 (2) | 25 | 3 | 0 | 0 |
| (a)+(b)+(d) başlık ilk üç satırda, çok satırlı, rakamlı başlık ikinci okumayla | 34 (9) | 1* | 0 | 0 | 0 |
| (c) sayı dizisi başlığı | 34 (9) | 1* | 0 | 0 | 0 |
| (e) şekil satırları tek öğe | 34 (9) | 1* | 0 | 0 | 0 |
| (f) belirsiz işaret taşmaz | 34 (9) | 1* | 0 | 0 | 0 |
| (g) grup ara satırı bağlam | 34 (9) | 1* | 0 | 0 | 0 |
| (h) sayfa başı bilgi satırı | 34 (9) | 1* | 0 | 0 | 0 |
| (i) numaralı başlık düzeyi | 34 (9) | 1* | 0 | 0 | 0 |
| (j) düşen başlık metin katmanından | 34 (9) | 1* | 0 | 0 | 0; **geri alındı** (bölüm adı "% Scor") |
| (l) Excel para birimi | 34 (9) | 1* | 0 | 0 | 0 |
| (k) seyrek sayfa tam sayfa şekil | 34 (9) | 1* | 0 | 0 | 0 |
| İnceleme düzeltmeleri (son) | 34 (9) | 1* | 0 | 0 | 0 |

\* B2-F13448-24: s.11'de aynı etiketli iki SL095 satırı; araç "çelişen" sayıyor, okuma hatası değil (elle 0).

- (a) tek başına ölçütü tutmadı: 6013448'de iki katlı başlığın yalnız üst katı başlık oldu (araç "yanlış
  sütun" sayıyor) ve 6026412 kapak formunda gerçek bir koruma ihlali ("Submit Prototype: Prototype 1").
  Tek başına geri alınması gerekirdi; (b)'deki "rowspan'li ilk satır tek başına başlık olamaz" ve hiza
  koruması onu güvenli kıldığı için (a)+(b)+(d) birlikte ölçüldü ve kabul edildi.
- (c), (e), (g), (h), (i), (k), (l) B2 sayılarını değiştirmedi; etkileri parçalarda doğrulandı: (e) Bold
  s.21'de B-21-4 açıldı; (f) QM s.35'te "40mm HEIGHT" değerleri açıldı (komşu bloğun "HEIGHT" işareti
  taşmıyor); (g) "↳ BAND/BODY PATTERN MEASUREMENT", "↳ REVISED GRADING" bağlam, s.11'deki belirsiz
  "↳ Tall" bağlanmadı; (h) 6013448 s.24 bilgi satırları "BOM" bölümünden çıktı; (i) QM'de 106 numaralı
  başlık, madde numarası başlık sanılmadı; (k) bugünkü veride 1 sayfa (üretilmiş GML-6473 föyü), Bold
  s.14 artık gömülü görsel yolunda olduğu için kapsanmıyor; (l) kendi birim testiyle.
- (d), (b) ve (c)'nin içinde: rakamlı başlık yalnız ikinci okumanın satır denetiminden işaretsiz geçtiyse.
- Şekil maddeleri (Bold s.6) başlık–sütun bağı aradığı için düz metinde açılamaz; canlı sorularla bakıldı.
- İnceleme (code-reviewer) iki tur: çok katlı başlığın kesilmesi (tolerans ölçü sütununun adını alıyordu),
  sondaki etiketin bütün tabloya bağlam olması, doğrulayıcıyı harf duyarlı yapmanın (eşi bulunamayan
  satırdaki büyük harfli sözcük küçük harfle geçebiliyordu) geri alınması ve iki dolu hücreli satırın bant
  sayılmaması düzeltildi; testleri düzeltmeden önce kırılıyor.
- Kural sürümü bir kez: PDF/Office 29, görsel 20, Excel 7. Son yeniden işleme (önbellekten): 35 belge, 18 dk, 5 bulut çağrısı, 429 yok, devre açılan 0; 399 belge, 8.250 parça, "Eski kural" 0.

**Canlı ölçüm (son kurallarla, her soru bir kez, yeni sohbette; eski istem).** B2'nin 15 sorusu: doğru
gösterilen 3 (6013448 HD015 16 1/2; RL Level 4 %95; 6013448 numune durumu), beklenen "bulunamadı" 1
("Prototype 1" tuzağı), gizlenen 5, bulunamadı 6; yanlış gösterilen 0. RL soruları açılmadı (s.25 ana
okuma sütun düşürüyor; s.76/77 başlığı üç kattan fazla, güvenli yönde başlıksız). Arayüz soruları (yeni,
13): RL 6'da 1 doğru, 2 gizlenen, 3 bulunamadı; Bold 7'de 2 doğru, 1 kısmen (56mm sorusuna dört
ayar listelendi), 4 gizlenen; yanlış 0. Çeviri 28 soruda 1 kez düştü. Taban 7 40/40, taban 11 39/40 (`dikim-revizyon-
netlestir` iki revizyonu adlarıyla listeledi; doğrulanmış yanlış 0).

**İstem turu yeniden ölçümü (`istem-turu-20261202`, güncel `main`'e taşındı; birleştirilmedi).** Ölçütler
"Bu repodaki istem değişiklikleri" tablosundaki gibi, değişmeden. Aynı gün, aynı veriyle eski ve yeni istem:

| | Eski istem | Yeni istem |
|---|---|---|
| C1 özgün ifade | 5/5 | 5/5 |
| B8 "TL" | 5/5 | 5/5 |
| Taban 7 | 40/40 | 40/40 |
| Taban 11 | 39/40 | 40/40 |
| Sınır seti D6 (beden aralığı) | 5/5 netleştirme | 4/5 cevap; 4. koşuda "Actual Sizes için beden aralığı XS-4XLT" doğrulanmış (setin "yanlış" listesinde) |
| Sınır seti D1 (sürümsüz değer) | 1/5 ("39,5") | 1/5 ("38,5") |

Ölçüt tutmadı: doğrulanmış yanlış 0 değil, D6'da. Fark istemden: eski istem aynı gün 5/5 netleştirme
sordu, yeni istem 4/5 cevap verdi (11-26 turunda da D6 bozulmuştu); "durum, ad ve etiket değerlerini
belgedeki yazımıyla ver" kuralı modeli etiket–değer çiftini aktarmaya itiyor. D1 iki istemde de birer
kez sürümsüz değer verdi (bilinen sınır, istem farkı değil). Eski istem bugün C1 ve B8'i de 5/5 tuttu;
istemin bu iki hedefi bugünkü veriyle istemsiz de sağlanıyor. İstem değişmedi. Yeni istemde sağlayıcı
(Makora) 28 soruda hata verdi ve yedeğe geçildi (eskide 4); süre ortancası 2,37 → 2,58 sn.

**Maliyet.** OpenRouter günlük sayacı gün sonunda 0,216 $ (yeniden işlemeler, Lacoste, ölçümler, canlı
sorular, istem karşılaştırması).

**Lacoste.** 60 sayfa, 22 dk, 367 bulut çağrısı, 429 sıfır, devre açılmadı; 313 parça.

**Bilinen sınırlar.** RL s.25'te ana okuma Level 2–4 sütunlarını okumuyor (yalnız ikinci okumada var);
başlık kuralları açamaz. Şekil okumasının boş ya da bozuk cevabı önbelleğe yazılmadığı için her
işlemede yeniden soruluyor (bugün işleme başına 3–4 çağrı) ve sonucu koşudan koşuya değişebiliyor
(Bold s.25 bir koşuda okundu, öbüründe okunmadı; okunan yanlış değerler belirsiz işaretli).

**İstem turu kapandı (ürün sahibi, 2026-12-03).** Eski istem kalıyor: C1 ve B8'i zaten karşılıyor,
yeni istem D6'da doğrulanmış yanlış değer üretti.

<a id="karar-0038"></a>

### 0038: 3–4 Aralık turu: Windows arayüz testi, okuma dalları, Mac yeniden işleme, Kural E ve alıntı
Tarih: 2026-12-03 (Windows arayüz testi ve okuma dalları), 2026-12-03 akşamı / 2026-12-04 (Mac turu `20261204`).

**Mac turu (özet; ayrıntı açık notlar "Nerede kaldık").** #193–#196 (okuma-tablo, kesir-başlık, başlık-işaret-kesir; kural sürümü PDF/Office 32, görsel 23, SQL 5) önbellekten yeniden işlendi: 34 belge, 37 Gemma çağrısı (Gemma önbellek zip'i gelmedi), Paddle okuması 0, Qwen okuması 0 (Bold şekil okumasının önbelleğe yazılmayan 2 çağrısı dışında, büyük olasılıkla Qwen; bilinen sınır). B2 hedef doğru 34 → 54; gösterilen "yanlış" 2 ve gerileme 1 yalnız SL095 "ayırt edilemez" çiftinin sayımı (ürün sahibi "devam"). Üçüncü okumanın değiştirdiği 738 hücrenin hepsi sayfa görüntüsüyle denetlendi, 738 doğru. Arayüzün ilk turunda 2. soru şablon aralığını "XS-5XL" kısmen doğrulanmış gösterdi (çeviri 1,5 sn'de düştü, "Size Range" ilk 8'e girmedi, Kural E öneksiz satırı yalnız kaynaklarda arıyordu): dallar geri alınmadı (ürün sahibi), teşhis bulut çağrısız yapıldı, #201 (Kural E belge geneli; inceleme bir kural 1 gerilemesi ve uzlaşma yolu açığı buldu, düzeltildi), #202 (çeviri 2,5 sn), #203 (" | " ile hücre atlayan alıntı, dar koşul) birleşti. Günlükteki 387 cümlede iki yönlü çevrimdışı ölçüm: #201 yalnız 2598'i gizledi; #203 yalnız 2603 ve 2614'ü (7. soru, 315, doğru) açtı.

**Önceki kayıtlar (açık notlardan taşındı, 2026-12-04).**

#### Arayüz testi 2026-12-03 (Windows, günlük 2599–2628)

Ürün sahibi 13 soru sordu (sorular ve beklenenler `data/gercek-belgeler/arayuz-sorulari-20261202.md`); çoğu aynı sohbette sorulduğu için tamamlama devreye girdi. Doğrulanmış yanlış değer 0; yanlış tek cevap (2. soru, şablon aralığı "XS-5XL") Kural E ile gizlendi. Teşhis yalnız günlükle (`diagnosis`), yeni soru sorulmadan.

| Soru | Sonuç | Sınıf | Kök neden ve kod yeri |
|---|---|---|---|
| 1. 6029278 beyaz gövde kumaşı (KNT-226131, s.9) | gizli | okuma + doğrulama | İki okuma "…/LIVe" ve "…/LIVE"; karşılaştırma harf büyüklüğüne duyarlı (`page_reader.py` `canonical`, `count_mismatches`). Ayrıca Kural D: alıntıda varyant hücresi yok (S2) |
| 2. 6013448 beden aralığı (+ takip) | netleştirme, sonra gizli | arama + model | Şablon satırı (s.24) 1. sırada, ürün satırı (s.1) 3.; model şablonu seçti, Kural E gizledi (0032) |
| 3. 6026418 AB025 MD (14 3/4) | gizli | okuma | Kesir ikinci okumada onaylanmıyor (0030). İşaretler (-3, 1/2, 1/4, 1/8, 3/4) satır düzeyinde: "3/4" başka bir hücreden ("13 3/4", "17 3/4") gelse de "14 3/4"ü gizler; hangi hücreden geldiği kayıtta yok |
| 4. RL Level 4 VQA (≥97%, s.28) | gizli | doğrulama | Cümlede kullanıcının "Level 4"ü, alıntıda değil: "alıntısında olmayan sayı ['4']" (`answer.py` `_token_problems`). Mac'te (2264) model "Level 4" yazmadı, doğrulandı. Parçanın bölüm yolu Level'i taşımıyor (5. soru) |
| 5. RL Level 2 RFT (85%-90%, s.27) | iki kez seviye sordu | parçalama + sohbet | s.26–28'deki "Key expectations:" parçalarının bölüm yolu Level'i taşımıyor (başlıklar kardeş); s.27 parçası 5. sırada gitti, model dört değeri ayıramadı. Tamamlama "hangi aralıkta"yı "en az"a çevirdi (`context.py`) |
| 6. RL AQL 2.5 Acc (8, s.76) | bulunamadı | parçalama | Üç katlı başlık: satır yalnız ilk katı taşıyor, "Sample Pull / Acc / Rej" ayrı parçada |
| 7. RL Luxury Sample Pull (315, s.77) | bulunamadı | parçalama | 6 ile aynı |
| 8. Bold 56mm iğne mesafesi (10mm → 11mm, s.12) | kısmen doğrulandı | okuma (görünüm) | Parçada `\rightarrow` (okuyucu LaTeX'i); model kopyaladı |
| 9. Bold SPI (12, s.10) | bulunamadı | sohbet | Tamamlama önceki sorudan "56mm 3S için" ekledi (tamamlama modelinin kararı, `helpers.py` istemi; koddaki koruma yalnız benzer yazımlı sözcük değişimini yakalıyordu). Mac'te (2272) tamamlamasız doğru |
| 10. Bold Suggestion #4, "kaç cm" (82mm, s.13) | bulunamadı | model + okuma | Kaynak mm; model cm'i bulamadı (Mac'te "kaç mm" ile 82mm dedi, 2273). O da gizliydi: alıntılanan şekil bloğunda 5/18/9 belirsiz |
| 11. Bold go-live (Apr 9th, 2025, s.4) | gizli | okuma | İki okuma "9th, 2025" ve "9th,2025"; `_words` (`page_reader.py`) yalnız boşlukta böldüğü için "2025" uyuşmadı |
| 12. Bold Color Block riski (color migration, s.21) | gizli | okuma + doğrulama | OCR belirsiz "3" (s.21 bloğunda sayım farkı, işaret satırlara yayılıyor; B2 (f)). Ayrıca Türkçe cümledeki "(… blocking on 3 stripes)" Türkçe "on" (10) sayıldı (`text.py` `turkish_tens`) |
| 13. Bold cross-grain (s.22) | kısmen doğrulandı | — | Doğru |

**Bu turda düzeltilenler** (`dogrulama-takip-20261203`, yeniden işleme yok):
- **C:** kendi soru sözcüğü olan, belgeyi kendisi adlandıran (başlık, kod, model numarası ya da başlıkta geçen 2–4 sözcüklük öbek, boşluksuz en az 5 harf), sorduğu alanı söyleyen (en az iki sözcük) ve zamir ya da "aynı" taşımayan mesaj tamamlanmaz. Tamamlama kullanıcının bir sözcüğünü atar ya da önceki sorudan gelenle değiştirirse soru yazıldığı gibi aranır. Bu, eski `_swaps_user_word`'ün yerini aldı (kararlar, "Tamamlama kullanıcının sözcüğünü…"). Sayılmayanlar: ek değişimi, yazım düzeltmesi, çeviri, dolgu, zamir, nezaket, niyet fiili, soru sözcüğü. Günlükteki 20 tamamlamanın 6'sında davranış değişiyor: 2615 ve 2623 hedef; 2609, 2610 ve 2622'de sonuç aynı; 2628'de tamamlamanın yaptığı yazım düzeltmesi kaybolur. Sınır: sözcüğü yeni bir sözcükle değiştiren tamamlama yakalanmaz.
- **D:** ardından rakam gelen "on" Türkçe "on" sayılmaz.
- **A:** kullanıcının bir sözcükle söylediği sayı ("Level 4"), cümlede ve alıntılanan parçanın **bölüm yolunda** aynı sözcükle geçiyorsa cümlede alıntısız geçebilir. Parça metni kanıt sayılmaz. İlk sürüm parça metnini de sayıyordu; incelemede aynı parçadaki başka satırın değeri kullanıcının önerdiği yanlış değeri doğruladı ("Hat A: hız 120. Hat B: hız 90" parçası, "Hat B hız 120 mi?" sorusu; kural 1). 4. sorunun parçası (s.28) "Level 4"ü yalnız metninde taşıdığı için bugünkü veriyle 4. soru gizli kalır (kayıtlı ham çıktıyla yerelde doğrulandı). Başlık bağı düzeltmesinden (aşağıda) sonra bölüm yolu "Level 4: Trusted Factory · Key expectations:" olunca açılması beklenir.
- Uygulamada yeni sohbette (2629–2631): 9. soru "12" (s.10, kısmen doğrulandı); 12. soru yalnız OCR "3" ile gizli; 5. soru yine seviye soruyor (bölüm yolu, Mac turu).

#### Sıradaki Mac turu (dallar `okuma-tablo-20261203` (#193, #194), `kesir-baslik-20261203` (#195) ve `baslik-isaret-kesir-20261203`; Windows'ta 2026-12-03 önbellekten ölçüldü)

Kod dalda hazır; Mac'te yalnız birleştirme, tek yeniden işleme, B2 ölçümü ve canlı arayüz soruları kalır. Kural sürümü PDF ve Office 32, görsel 23, SQL 5. Okuyucu ve bulut cevapları önbellekten gelir; kesirde üçüncü okumanın 40 Gemma cevabı Windows'ta alındı ve Mac önbelleğine taşınmalı (aşağıda 2. adım); taşındıysa yeni bulut çağrısı beklenmez (sayılır: 4. adım). Taşındıktan sonra üçüncü okumayla açılan bütün hücreler sayfa görüntüsüyle tek tek denetlenir (7. adım).

**Windows ölçümü (önbellekteki Mac okumalarıyla, yeniden işleme yok).** Betik repo dışında (`~/b2-olcum/olc.py`): okumaları anahtarla önbellekten alıp uygulamanın okuma sonrası akışından geçirir, parçaları `evals/b2_puan.py --db` ile puanlar. Taban betik, uygulamanın bugünkü parçalarıyla 62 sayfanın 60'ında birebir aynı (fark: Bold s.25 okuması önbellekte yok, ölçüm dışı; 6026411 s.13'te önceki sayfalardan gelen bir başlık işareti, betik yalnız o sayfayı okuduğu için); B2 puanı aynı.

| Adım (commit sırası, birikimli) | Hedef doğru / bulunamadı / gizli | Ayırt edilemez doğru | Gerileme grubu doğru / gizli | Gösterilen yanlış | Koruma | Gerileme |
|---|---|---|---|---|---|---|
| Taban (`main`) | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + tekrar eden alt başlık | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + LaTeX işaretleri | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + okuma karşılaştırması | 34 / 65 / 9 | 17 | 8 / 10 | 1 | 0 | 0 |
| + hücre düzeyinde işaret (ilk hâli) | 37 / 65 / 6 | 19 | 18 / 0 | 2 | 0 | 1 (F13448-23) |
| + tablo ızgarası (ilk hâli) | 43 / 59 / 6 | 20 | 18 / 0 | 3 (+RL77-01) | 0 | 0 |
| + ölçüm düzeltmeleri | 43 / 59 / 6 | 22 | 18 / 0 | 1 | 0 | 0 |
| + başlık katları sütun hizasıyla (`kesir-baslik`) | 53 / 49 / 6 | 24 | 18 / 0 | 1 | 0 | 0 |
| + başlıkta işaret çelişkisi (`baslik-isaret-kesir`) | 53 / 49 / 6 | 24 | 18 / 0 | 1 | 0 | 0 |
| + kesirde üçüncü okuma (son) | **53 / 49 / 6** | **25** | **18 / 0** | **1** | **0** | **0** |

- Gösterilen 1 yanlış tabandaki madde (B2-F13448-24, SL095 ve "↳ Tall"; "Tablolar"daki bilinen sınır); yeni yanlış yok.
- İlk hâlleri ölçütü bozdu, düzeltildi: yan yana iki tablo (RL s.77 Luxury ve IQC) tek tablo okunmuştu, bir satır iki ayrı lot aralığının değerlerini taşıyordu → ilk sütunun başlık adı başka sütunda da geçiyorsa satır bölünür. Etiketi tekrar eden satırlar (s.11 iki SL095) blok sayımını bugünkü gibi alır.
- İnceleme (code-reviewer) üç kural 1 açığı buldu, düzeltildi ve yeniden ölçüldü (sonuç aynı): hücre işareti noktalamalı hücrede ("Acc: 8", '30"') indekslemede düşüyordu; işaret artık uyuşmayan parçalardır, yalnız uyuşan başka hücrede de geçen parça için bitişik değer yazımı ("13 3/4"). Izgara birleşik hücresiz tabloda metinli satırları başlığa yutuyordu; artık üst katta birleşik hücre ve yapıdan başlık kanıtı şart. Harf büyüklüğü eşitlemesi "10MA" / "10mA" farkını siliyordu; yalnız ayraçlı kodda ("KNT-226131/LIVe") eşitlenir. Sınır (düzeltilmedi): ikinci okumada aynı etiket iki kez geçerse satır ilk adaya bağlanır ve blok sayımı yedek olmaz; yan yana tablo yalnız en alt başlık adı birebir tekrar ederse bölünür.
- 313 değerin sayfalarında (betikle, değer metinde ve işaretsiz): yeni gösterilen 2, ikisi de doğru cevap (QM-15-3 ">>4.0%", B2-4-1 "Apr 9th, 2025"); gizlenen 0, kaybolan 0. Elle puanlama yapılmadı.
- **Ölçülemeyen ve açılmayan:** eksik okunan tablonun yapısını Qwen'den almak (RL s.25) yapılmadı: o tablonun Gemma okuması önbellekte yok (buluta gidilmedi) ve Qwen tabloyu sekmeyle, seviye adlarını ayrı satırlarda yazıyor; yapı alınsa da sütun başlıkları kurulmuyor. **Sayım (2026-12-03, önbellek, buluta istek yok):** 499 okuyucu tablosunun 474'ü Qwen okumasıyla eşlendi (değer simgesi örtüşmesi ≥ 0,5); sistematik sütun eksiği (en az 3 eşleşen satırın %80'inde Qwen'in hücresi daha çok) yalnız RL s.25'te (3 sütun, 11 satır). Gevşek ölçütte (2 satır, %50) iki föy tablosu daha çıkıyor, eksik ortancası 0 (gürültü). Tek örnek; ayrı tasarım şimdilik gerekmiyor. **RL s.76 (6. soru), çözüldü (`kesir-baslik-20261203`):** ızgara (d) onayında kalıyordu. İlk tahmin ("AQL1.0" / "AQL 1.0" boşluk farkı) yanlış çıktı: Qwen "Lot Size" etiketini bir alt satıra ("Lot Size | Sample Pull | Acc | Rej") yazıyor, Paddle bir üst satıra; başlık satırları etiketle eşlenemediği için bütün sözcükleri işaretli. Yalnız boşluk farkını onaylayan kural denendi, ölçülen veride hiç devreye girmedi (B2, koruma, gerileme, 313 değer aynı); kod eklenmedi. Başlık katlarını ikinci okumayla sütun hizasından eşleyen kural (satır sırası önemsiz; yalnız harf büyüklüğü, boşluk ve sondaki ":" yok sayılır, "Tol (+)" ile "Tol (-)" ayrı (inceleme); kesin değilse başlıksız) s.76'nın 12 maddesini açtı; yanlış, koruma, gerileme ve 313 değer değişmedi.
- **Başlıkta işaret çelişkisi, kapandı (`baslik-isaret-kesir-20261203`):** eski (d) yolunda iki okuma "Tol (+)" ile "Tol (-)" sütunlarını ters yazarsa başlık onaylanıyordu (rakamsız hücre karşılaştırılmıyor, işaret siliniyordu). Artık hizalı satırın rakamsız hücresinde `+ - ± < > ≤ ≥` kümesi iki okumada farklıysa o satır başlık olarak onaylanmaz (ızgara başlığı da); tablo başlıksız kalır. Ret testleri düzeltmesiz kırılıyor. Ölçülen 61 sayfa birebir aynı; önbellekteki 474 eşlenmiş tabloda işaret çelişkisi 0 (önleyici). **Başlık adlarını Qwen'den almak (plan, kod yok):** işareti çelişen başlıkta Gemma üçüncü kez okur, adlar 2/3 çoğunlukla seçilir: Qwen ve Gemma aynıysa başlık hücreleri Qwen'in adlarıyla değişir, Paddle ve Gemma aynıysa Paddle kalır, üçü farklıysa başlıksız. Maliyet tablo başına bir Gemma çağrısı; bugün önbellekte bu durumda tablo yok, ölçülecek örnek olmadığı için yazılmadı.
- **Kesir uyuşmazlıkları (teşhis, kod yok):** önbellekteki föy tablolarında Paddle ile Qwen'in uyuşmadığı 1.050 kesirli hücre: Paddle tek parça kesri bölmüş ("-⅜" → "-3 1/8", Qwen "-3/8") 763; başka değer 243 (çoğu aynı örüntünün ¾ hâli: "3 3/4" / "3/4"); yalnız eksi işareti 44 ("1/8" / "-1/8"); yalnız yazım biçimi 0. Normalleştirme yazılmadı: eşleştirmek değeri değiştirir ("-3 1/8" → "-3/8"; kural 1). **Kesirde üçüncü okuma (ürün sahibi kararı 2026-12-03, `baslik-isaret-kesir-20261203`):** hizalı satırın kesirli hücresinde Paddle ile Qwen uyuşmazsa tablo bir kez Gemma'ya gider; Gemma'nın hücresi Qwen'inkiyle yazım biçimi (üst/alt simge, kesir çizgisi türü; boşluk tekleşir, silinmez: "1 1/2" ≠ "11/2") dışında birebir aynıysa (rakamlar ve eksi dahil) değer Qwen'in yazımıyla gösterilir, değilse gizli kalır. Gemma çağrısı: ölçülen sayfalarda 6, bütün föylerde 34 (toplam 40, ≈0,01–0,04 $). Ölçülen sayfalarda 104 hücre açıldı, hepsi 4× kırpıntıyla görüntüden denetlendi, hepsi doğru (B2-GER-20 gizli→doğru). Bütün föylerde 726 hücre değişiyor (31 sayfa); 104'ü dışındaki 622 hücre yalnız örneklemle denetlendi (sayfa başına rastgele bir satır, 28 satır / 85 hücre + 3. arayüz sorusunun AB satırları, hepsi doğru). Qwen ve Gemma'nın birlikte yanlış okuduğu değer görülmedi. İnceleme (code-reviewer) iki kural 1 açığı buldu, düzeltildi ve yeniden ölçüldü (B2, 313 değer aynı; föylerde 2 hücre artık gizli kalıyor, 728 → 726): boşluğun silinmesi karışık sayıyı birleştiriyordu ("11/2" = "1 1/2"); etiketi tabloda birden çok geçen satır yanlış eşe bağlanabildiği için üçüncü okumaya girmez. Kesir yalnız tek başına "a/b" (tarih ve "M8/10" gibi kodlar değil). **Sınırlar (düzeltilmedi, ölçülecek örnek yok):** Qwen ile Gemma aynı hücreyi düşürüp satırı aynı biçimde kaydırırsa değer komşu sütundan alınabilir; `_replace_cell` bozuk HTML'de (eksik `</td>`) başka hücreye yazabilir (yeniden sayılan işaretler büyük olasılıkla gizler); başlıkta işaret denetimi yalnız hizalı satırlarda ve tireli sözcükte de tetiklenir ("Pre-wash" / "Prewash": başlık reddedilir, güvenli taraf).

**Mac adımları** (sırayla; her adımın çıktısı denetlenir, beklenenden farklıysa durulur):

1. `git fetch && git switch main && git pull`; PR birleştirilmiş olmalı. `uv sync --frozen --extra retrieval --extra ingest`. Kural sürümleri `uv run --no-sync python -c "from visual_agent.ingest.formats import RULES_VERSIONS as r; print(r)"`: PDF 32, Office 32, görsel 23, SQL 5.
2. Uygulama kapalıyken yedek: `cp -R data data-yedek-20261204`. Sonra Windows'tan gelen 40 Gemma önbellek dosyası (`data/okuma-onbellegi/*.json`; liste Windows'ta `~/b2-olcum/gemma-40.txt`) `data/okuma-onbellegi/`'ne açılır. Zip: `va-gemma-onbellek-20261203.zip` (35.844 bayt, 40 dosya, içinde `data/okuma-onbellegi/<anahtar>.json`), sha256 `5DA1FE70E12B2BF7938CDC4ED12167863A374E58C6A1222BEF28C25B6A9BCB1C`. Denetim ve açma, repo kökünde (`-n`: var olanın üstüne yazılmaz): `shasum -a 256 ~/Downloads/va-gemma-onbellek-20261203.zip` (yukarıdakiyle aynı olmalı), `unzip -l ~/Downloads/va-gemma-onbellek-20261203.zip | tail -1` (40 dosya), `unzip -n ~/Downloads/va-gemma-onbellek-20261203.zip -d .`. Gerçek belge içeriğidir: repo dışında, şirket onaylı yolla taşınır, GitHub'a konmaz. **Anahtar Mac'te tutar (2026-12-03'te Windows'ta ölçüldü):** anahtar sha256(model, istem, kırpıntı PNG). Föy sayfa görüntüleri eskiden Mac ile Windows'ta bayt düzeyinde farklıydı, ölçüm betiğinde bunun için içerikle eşleyen yedek yol vardı. Bu dalın bütün föy ölçümünde o yola hiç gerek kalmadı: 248 okuyucu cevabının ve 1.318 Qwen cevabının hepsi Mac'ten gelen önbellekte anahtarıyla bulundu (yedek eşleşme 0). Gemma da aynı kırpıntıyı aynı kodla PNG'ye çevirip anahtarlıyor, yani 40 Gemma anahtarı da Mac'te tutar. Taşıma yine de isteğe bağlı: taşınmazsa yeniden işlemede bu 40 çağrı Mac'ten buluta gider (izinli, birkaç sent; sayısı günlükte görülür). Taşındığı hâlde günlükte Gemma çağrısı görülürse anahtar tutmamıştır; sayısı yazılır, iş durmaz.
3. Okuyucu sunucusu ayrı pencerede; uygulama günlükle: `uv run --no-sync python -m apps.local --no-browser 2>&1 | tee ~/va-isleme-20261204.log`.
4. "Eski kural" 34 belge olmalı: 17 föy, Apparel QM, Bold, Lacoste, QM v8.3, RL, dikim-foto, dikim-pdf, dikim-rev-a, dikim-rev-b, dikim-tarama, dikim-word, ik-ihbar, ik-izin, sql-ekran, sql-kilavuz, sql-notlar, sql-rapor. Yeniden işleme (başka pencerede):
   `curl -s http://127.0.0.1:8080/api/documents | uv run --no-sync python -c "import json,sys; [print(d['doc_id']) for d in json.load(sys.stdin) if d['outdated']]" | while read id; do curl -s -X POST http://127.0.0.1:8080/api/documents/$id/reprocess > /dev/null; done`
   İzlerken: `grep -E "WARNING|ERROR|429" ~/va-isleme-20261204.log | tail`. Yeni bulut çağrısı beklenmez; günlükte bulut isteği görülürse sayısı yazılır.
5. Bitince: "Eski kural" 0, `failed`/`waiting_reader` 0 (öncekiyle aynı komut); parça sayısı `sqlite3 data/visual_agent.db 'select count(*) from chunks'`; devresi açılan belge 0.
6. B2: `uv run --no-sync python -m evals.b2_puan --cikti b2-20261204.json`. Beklenen (Windows ölçümü): hedef doğru 53, ayırt edilemez doğru 25, gösterilen yanlış 1 (F13448-24), koruma 0; tabanla gerileme yok (taban: `b2-20261202` sonucu ya da yedekteki veritabanıyla `--db data-yedek-20261204/visual_agent.db`).
7. **Üçüncü okumayla açılan bütün hücrelerin denetimi** (örneklem değil, hepsi; 2026-12-03 ürün sahibi):
   - Liste: föy tablo satırlarında gösterilen (parçanın belirsiz listesinde olmayan) hücre değeri, okuyucunun önbellekteki ham hücresinden (`canonical` sonrası) farklıysa o hücre üçüncü okumayla gelmiştir. Betik tek seferliktir, repo dışında kalır. Beklenen sayı: yaklaşık 726 hücre, 31 sayfa. Windows listesi `~/b2-olcum/degisen-foyler.json` karşılaştırma içindir; önce/sonra farkının 728'i, bu listede iki WC000 hücresi artık gizli.
   - Her hücre sayfa görüntüsünden kırpılır, 4× büyütülür; sayfadaki değer okunup gösterilen değerle karşılaştırılır. Sütun başlığı kırpıntıda görünmüyorsa başlık bandıyla birlikte kırpılır.
   - Tablo (repo dışında, gerçek belge içeriği): belge, sayfa, satır, sütun, gösterilen, sayfadaki, doğru/yanlış.
   - **Tek bir yanlış bulunursa:** dur. Üçüncü okuma kuralı geri alınır: `_third_reading` ve `CloudReaders.third` kaldırılır, kural sürümü PDF/Office 33, görsel 24 olur. Föy belgeleri yeniden işlenir; Paddle ve Qwen cevapları önbellekten gelir, Gemma çağrılmaz, buluta istek gitmez. Sonuç ürün sahibine gösterilir: yanlış hücre(ler)in kırpıntısı, tablo, geri alma sonrası B2.
8. Arayüz testinin 13 sorusu, **her biri yeni sohbette**, bir kez (sorular üstteki tabloda). Beklenen:
   - Açılması beklenenler: 4 (≥97%, s.28; bölüm yolu "Level 4: Trusted Factory · Key expectations:", kural A), 5 (85%-90%, s.27; seviye sorulmamalı), 6 (8, s.76; RL'de All Brands Except Luxury, 3,201-10,000, Workmanship/Visual Acc), 7 (315, s.77), 8 ("10mm → 11mm", LaTeX yok), 9 (12, s.10), 11 (Apr 9th, 2025, s.4), 12 (color migration, s.21), 13 (s.22).
   - Açılabilir: 3 (14 3/4, s.11; Tol (-) artık "-3/8", görüntüyle doğru; satırın öbür kesirli hücreleri hâlâ gizliyse cümle gizli kalabilir), 1 (OCR "LIVe/LIVE" farkı kalktı; Kural D varyant hücresi alıntıda değilse yine gizli).
   - Açılması beklenmeyenler: 2 (şablon satırı, 0032), 10 ("kaç cm"; kaynak mm, model bulunamadı der).
   - Herhangi bir soruda doğrulanmış yanlış değer görülürse dur, birleştirilmiş dal geri alınır.

<a id="karar-0040"></a>

### 0040: K3 ve K4 turu (ürün sahibi kararı, 2026-12-04 gecesi, Mac)
- **Kapsam:** K3 (belirsiz işaret tabloda hücre düzeyinde; sütun hizasıyla onaylı başlık satırının işareti veri hücrelerine geçmez) ve K4 (tablo başlığı tek yol: ızgara + sütun hizası). K2, K3 ve K4 adları 4 Aralık'ta oturumda tutulan kural envanterinin madde numaralarıdır; envanter repoya girmedi, tanımları yalnız buradadır ([0039](olcum.md#karar-0039), "Şimdi değil"). Tur kural eklemez, eksiltir; yalnız okuma kodu (`page_reader.py` ve testi). Ara ölçümler `data/`'nın kopyasında, yalnız etkilenen 9 belge (RL, QM, Bold, 6 föy) önbellekten; ağ kapalı koruyucuyla bulut isteği 0. Adım başına en çok 3 deneme; kabul: B2 gösterilen yanlış tabandan artmaz, koruma ve gerileme 0, hedef doğru düşmez; 313 değerde "gösterilen"den düşen her madde açıklanır.
- **K4, kaldırılan:** önceki sayfada öğrenilen (tekrar eden) başlık ve ilk satırdaki sayı dizisi başlığı. Kural yolu 12 → 10, `page_reader.py` 1865 → 1829 satır.
- **K4, kalan iki yol ve nedeni:** yapısal ilk satır (kaldırılınca BOM tablolarının numaralı renk başlıkları ("100: White …") ikinci okumayla onaylanmadığı için 10 sayfada başlık kayboldu, 4 test kırıldı); sonraki satır ve bant başlığı (kaldırılınca ızgara iki katlı ve bant başlığını onaylayamadı, 6013448 s.10–12'nin başlığı kayboldu, B2'de QM15-12…20 geriledi). İkisi de geri alındı.
- **K4'ün bedeli:** dört BOM devam sayfası (6029322 s.9, 6029278 s.11, 6026412 s.12, 6026400 s.12) başlığı önceki sayfadan alamıyor, tablo başlıksız yazılıyor; değer yanlış sütun adı almaz ama renk sütununun adını da taşımaz (güvenli yön).
- **K3 üç denemede tutmadı, geri alındı.** Ölçümde RL s.76'nın 14 satırının belirsiz listesini boşaltmış, B2 gösterilen yanlışı 2 → 1'e indirmişti; ama inceleme her denemede ölçüm setinde görünmeyen yeni bir kural 1 açığı buldu (çalıştırılarak doğrulandı): (1) rakamsız başlığı `_confirmed` ikinci okumayla karşılaştırmadan onaylıyor, sonraki satır başlığı hizayla denetlenmiyor (iki okuma beden kodlarında anlaşmazken değer doğrulanmış gösterilirdi); (2) başlık adı karşılaştırması boşluğu yok sayıyordu, "1 1/2" = "11/2"; (3) harf büyüklüğü katlanıyordu, "10mA" = "10MA"; (4) rakama bitişik birim korunduktan sonra da "(MA)" = "(mA)" (mega / mili). Dört durum koruma testi olarak kaldı (`test_marks_of_a_header_not_aligned_with_the_second_reading_reach_the_rows`); bugünkü kodda dördünde de işaret satırlarda.
- **K3 kapandı, yapılmayacak (ürün sahibi, 2026-12-04, [0042](#karar-0042)).** Aşağıdaki öneri kayıt için durur; yeniden önermek yeni kanıt ister.
- **K3'ü yeniden denemek için öneri (denenmedi, dördüncü deneme olurdu):** yalnız sütun hizasıyla onaylı ızgara başlığına uygulamak ve başlık adı karşılaştırmasında (`_header_name`) harf katlamayı tümden kaldırmak; iki rakam arasındaki boşluk korunur. İnceleme bu biçimle bütün testlerin geçtiğini gördü; RL s.76'nın açılıp açılmadığı önbellekten ölçülmedi. Açılmazsa harf büyüklüğü farkını işaret silme gerekçesi saymak ürün kararıdır.
- **Sonuç (turun başındaki tabana göre, aynı kodla ölçüm kopyasında; gerçek veri):** kural sürümü PDF/Office 33, görsel 24. B2 aynı (hedef doğru 54, gösterilen yanlış 2: F13448-23/24, s.11'deki SL095 çifti; koruma 0, gerileme 0); 313 değer: değişen 0. `data/` bir kez yeniden işlendi (33 belge, ≈13 dk, bulut adresi erişilemez yapılarak; bulut isteği 0, "Eski kural" 0, failed 0); 8.251 → 8.261 parça. Bold'un önbelleğe yazılmayan şekil okuması yapılamadı, raporunda bir "bulut alınamadı" uyarısı var (parçalar aynı).
- **Cevap seti:** taban 7 40/40, taban 11 40/40 (önbellekten, 0 $); 13 arayüz sorusu sabahla aynı değerler (9 doğru gösterildi, 3 gizli, 1 bulunamadı), doğrulanmış yanlış 0, 0,004 $.
- **Paket** `va-veri-20261204b.zip` (sha256 `84d1fa99fba4b55e9b483d1c45142628f3a24082f31b63d7935968624183cb04`; açık notlar "Windows'ta").

<a id="karar-0042"></a>

### 0042: 4 Aralık denetimi ve ürün sahibi kararları; kayıt ve temizlik (2026-12-04, Windows)
- **Dayanak:** bütün proje denetimi (yalnız okuma, altı alt ajan, bulut ve model çağrısı 0; rapor repo dışında, `~/va-denetim/rapor.md`). Sayılar bu makinedeki günlükten (Mac günlüğünün 4 Aralık paketi; 370 ham çıktılı cevap, 415 cümle) ve 8.261 parçadan.
- **Denetimin bulguları (kayıt):** (1) Doğrulama değerin kaynakta birebir yazdığını denetler, cümlenin anlamını denetlemez; iki açık bugünkü kodla çevrimdışı yeniden üretildi (RL s.18 alıntısıyla "Level 4'te VQA final muayenenin %100'ünü onaylar" doğrulanmış çıkıyor, doğrusu %95; 56mm sorusunun "14 ve 7" cümlesi parçanın belirsiz işareti olmasa doğrulanmış çıkardı). (2) Günlük tekrarında (parça kimliği kayması düzeltilerek) 367 cümle gösteriliyor, 48 gizleniyor; gizlenenlerin 35'i doğru, 13'ü yanlış cümle (elle sınıflama). Kural E 7 gizlemenin 7'sinde yanlışı tutuyor. (3) En büyük kayıp bağlamda: 4.061 tablo satırı parçasının 968'i (%23,8) sütun adı taşımıyor. (4) Ölçüm setleri kural 1 açıklarını görmüyor: #193–#207'de inceleme 13 açık buldu, ölçüm 2. (5) Açık notlardaki günlük 2284 (1 Aralık, Windows) bu paketteki günlükte yok; buradaki 2284 başka bir soru.
- **Kural 1'in yeni metni ve kural 8 (ürün sahibi):** CLAUDE.md. Güvence: gösterilen her sayı, kod ve teknik ad cümlenin kendi alıntısında birebir geçer; taramadan okunan değer iki okumada aynıdır. Güvence değil: cümlenin, sorunun kastettiği satırı ya da anlamı seçtiği. Rozet "değer kaynakta yazıyor" der, "cevap doğru" demez. Kural 8: bağlamı sistem getirir (modele giden parça satır adını, sütun adını, bölümünü ve belge ya da ürün adını taşır); bugün tutmuyor, açık iştir. Taranmış belgede ölçülen yanlış gösterim oranı ([0027](olcum.md#karar-0027), %2,9) kayıtta durur: rozet o riski söyler.
- **OCR işaretinin kapsamı gevşetilmez** (0021 geçerli). Denetimin ölçümü (belirsiz sözcük yalnız cümlede aransa 7 doğru cümle açılır, yanlış 0) kayıt için; yapılmayacak.
- **Kural B ve başlık yoluna dokunulmaz** (katlı başlıkta parçalı ad, başlık yolundaki sayı). Yapılmayacak.
- **K3 kapandı: yapılmayacak** ([0040](#karar-0040)). Belirsiz işaretin başlıktan tabloya yayılması olduğu gibi kalır.
- **Marker elendi (doğruluk kaybı).** Ölçüm 2026-12-03, Windows (açık notlar, "Ekibe devredildi"): Datalab Marker 2.2.1 sayfa ortanca 1,3–1,9 sn (taban PaddleOCR-VL bu donanımda 2,5 dk ile 80+ dk), tablo bağında daha iyi; ama tek okumada "≥ 70%" → "2 70%", "≤ 84%" → "< 84%", "3/8" → "8", "Level 0" → "LEVEL O" yazıyor ve ağırlıklarının lisansı ciro eşiğine bağlı. PaddleOCR klasik hat (PP-StructureV3) da elendi: tabandan hızlı değil, kesirleri sayıya çeviriyor. Windows'ta okuma yolu değişmez ([0015](okuma-ocr.md#karar-0015): Mac'te işle, veri taşı).
- **LLM hakem yok; V2 listesine** (özet). "Doğrulama yalnız kodla yapılır; LLM hakem yok" kararı geçerli; güçlü modelle hakem hiç ölçülmedi, ilk sürümde ölçülmeyecek.
- **Kapsam dışı sorulara özel yanıt yok** (günlük 2233–2236 türü). Ekibin işi.
- **`v1/` silindi:** eski pilotun kopyası, 572 izlenen dosya, 106 MB; hiçbir yerden içe aktarılmıyordu. Git geçmişinde durur. `pyproject.toml`'daki ruff dışlaması da kalktı.
- **Birleşmiş uzak dallar silindi:** `main`'e birleşmiş dallar `origin`'den silindi; `main` ve birleşmemiş 8 dal kaldı (açık notlar, "yalnız kayıt" listesi). Listede olmayan iki dal kayda geçti: `ocr-kelime-belirsizligi` (2026-11-27, tek commit: rakamsız belirsiz OCR sözcüğü cümleyi tek başına gizlemez; birleşmedi, gizlemeyi azaltır, bu kararın OCR maddesiyle kapalı) ve `gercek-belgeler-20261130` (yalnız belge; 0036 `main`'de, soru seti özeti açık notlara taşındı).
- **Kayıt düzeltmeleri:** 0012, 0013 ve 0025'e tersine döndükleri, 0019'a "yeni kural yok" kısmının 0039 ile kapandığı notu; bu dosyanın başlığı (0001–0043); repoda olmayan envanter dosyasına atıflar (0040, özet); README (ikinci okuma Qwen3-VL, Windows `local` kipi ölçümü, üç ölçüm seti ve iki puanlama komutu); açık notlarda eskimiş iki madde (ham okuyucu çıktısı, "dondurma süresince").
- **Kod davranışı değişmedi.** Yeniden işleme, yeniden okuma ve bulut çağrısı yok.

<a id="karar-0044"></a>

### 0044: Tur 3 kapanışı: kopya mantık PR'ı birleştirilmedi, iki bilinen açık (ürün sahibi kararı, 2026-12-04, Windows)

- **Birleşenler:** #213 koşulmayan ölçüm setleri ([0043](olcum.md#karar-0043)), #214 küçük işler (kod bölme düzeltmesi, ret kayıtları), #215 yorum kısaltma, #216 çeviri yarışı ("BM25 sorgusu belge diline çevrilir").
- **Kopya mantık PR'ı (`kopya-mantik-20261204`) birleştirilmedi, kapandı; dal silindi.**
  - İçeriği: JSON nesnesi ayıklamanın tek yardımcıya inmesi, kaynak numarası toplamanın tek yardımcıya inmesi, günlükteki kaynak numarası deseninin ortak desene bağlanması, `identifiers._words`'ün `turkish_lower`'a bağlanması.
  - **Neden:** (a) Rapor, `_words` değişikliğinin incelemede geri alındığını söyledi, ama düzeltme commit'i gönderilmemişti: dalda upstream tanımlı değildi, `git push` başarısız oldu, çıktısı denetlenmedi; `origin`'deki dalda tek commit (`c58d3aa`) vardı ve değişiklik içindeydi. Rapor ile dal birbirini tutmadı. (b) `_words` değişikliği davranışı koruyor değil: `casefold`, ß ve bağ harflerinde (ﬁ, ﬂ) `lower`'dan farklı sonuç verir ve belge düğmesindeki öbek çıkarmayı iki yönde değiştirir (inceleme; gerçek 11.428 metinde fark görülmedi). (c) PR satır azaltmıyor (+35 / −26).
  - **Kalan iki iş yapılmayacak:** `_words` → `turkish_lower` ve `<br>` deseninin iki tanımının birleştirilmesi (öbür kopya `ingest/` altında). Yeniden önermek için yeni kanıt gerekir.
  - **Ders:** dal gönderildikten sonra yerel ve uzak uç karşılaştırılır (`git rev-list --count origin/<dal>..<dal>` 0 olmalı); rapor bundan sonra yazılır.
- **Karma kesir sayımı (kod yok): sıkılaştırma yok, bilinen açık.** Soru günlüğünün tekrarında (489 cevap, 551 cümle; 456 gösterilen, 95 gizlenen) kaynağı boşlukla yazılmış karma kesirken ("14 3/4") yalnız tam kısmı söyleyen gösterilmiş cümle **0**. Alıntısında karma kesir olan 2 gösterilen cümle (günlük 2252, 2611) kesri tam söylüyor; gizlenen 9 cümlenin alıntısında da var. Açık kurguda duruyor ("14" tek başına doğrulanır; "Doğrulama", kalan sınırlar (a)); canlıda ya da ölçümde gösterilmiş yanlış değer olmadığı için sıkılaştırma girmedi. Gösterilmiş bir vaka görülürse kural 1 önceliğiyle yeniden açılır.
- **Çeviri yarışında bilinen sınır:** yarışı ilk dolu cevap kazanır (`generation/helpers.py`, `_first_answer`); cevabın hedef dil anahtarını taşıyıp taşımadığına bakılmaz. Hedef dil anahtarı taşımayan dolu bir cevap (ör. `{"translation": "…"}`) yarışı kazanırsa öbür çağrı iptal edilir, soru çevrilmeden aranır ve çeviri düşmesi kaydı yazılmaz. İncelemede okuyarak bulundu; günlükte görülmedi, ölçülmedi. Etkisi arama kalitesiyle sınırlı (doğrulamaya dokunmaz). **Kapandı (2026-12-04, tur 4, `ceviri-yaris-anahtar`):** yarışı yalnız hedef dillerden en az birinin anahtarını dolu metinle taşıyan cevap kazanır; taşımayan cevap (başka anahtar, boş ya da boşluk değer, yalnız soru dilinin anahtarı) boş sayılır ve yarış sürer. Hiçbiri taşımıyorsa: hata varsa hata (çeviri düşmesi yazılır), yoksa boş (özgün soruyla aranır, düşme yazılmaz; bu kısım değişmedi). Mutasyon testi (cosmic-ray, çeviri kodu): 26 mutantın 24'ü öldü; yaşayan 2'si `_TRANSLATE_MAX_TOKENS` sabiti (300 → 299 / 301). Canlı ölçüm yapılmadı (tur 4 sınırı: uygulama açılmaz).
- **CLAUDE.md:** "Ölçüm" bölümündeki "öbür setler arşivdedir…" cümlesi [0043](olcum.md#karar-0043)'e göre değişti: koşulmayan setler silindi; `evals/ocr_score.py`, `ocr_truth.py` ve `test_page_reader` kayıtları kalır.
- **Kod değişmedi.** Yeniden işleme, yeniden okuma ve bulut çağrısı yok.

<a id="karar-0053"></a>

### 0053: Tek düzeltme turu yalnız değişikliğin açtığı açıklar içindir (2026-12-06, Mac; ürün sahibi kararı)

- **Sorun:** [0052](dogrulama.md#karar-0052)'de ikinci inceleme dört kural 1 açığı buldu; dördü ana dalda da vardı. CLAUDE.md'nin "tek düzeltme turu" maddesi ikinci açıkta geri almayı söylüyordu; geri alma, dalın kapattığı vakaları yeniden açacaktı. Ürün sahibi o gün istisnayla birleştirdi.
- **Karar:** CLAUDE.md "Kural değişiklikleri" > "Tek düzeltme turu" maddesine eklendi: "Bu kural değişikliğin açtığı açıklar içindir; incelemenin bulduğu, ana dalda da var olan açıklar açık notlara yazılır ve geri almaya gerekçe olmaz."
- **Sınır:** değişikliğin açtığı ikinci açıkta geri alma aynen geçerli. İncelemenin önerisi ürün sahibince onaylandı (2026-12-08) ve CLAUDE.md'nin aynı maddesine eklendi: "Değişiklik ana daldaki bir açığın görülme yolunu genişletiyorsa, açığı değişiklik açmış sayılır." Ana dalda da olan açık, değişikliğin "doğrulanmış yanlış 0" iddiasının dışında kalır; raporda ayrıca yazılır.
- Kod değişmedi.
