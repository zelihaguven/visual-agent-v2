# Durum

Son güncelleme: 2026-12-08 / `main` `3335ff1` üstünde `icm-belgeler` (bu dosyayı getiren PR).

Durumun tek yeri burası. Her satır kaynağına bağlı; ayrıntı kaynağında. Aktif görev: [01_aktif_gorev.md](01_aktif_gorev.md).

## Sürüm

- V1 2026-12-06'da kapandı; V2 sürüyor ([V1 özeti](_archive/v1-ozet.md)).
- Veri: 399 belge, 8.576 parça; kural sürümü PDF/Office 35; Windows paketi `va-veri-20261205.zip` ([V1 özeti](_archive/v1-ozet.md), "Uygulama ne yapıyor").
- Hakem açık: GPT-6.1 Terra (Azure, ZDR), süre sınırı 2,5 sn; cevap vermezse cümle gizlenir ([0061](kararlar/hakem.md#karar-0061)). Acil durumda `VA_JUDGE_MODEL` boş verilir ([açık notlar](acik-notlar.md), "Ekibe devredildi").
- Neyi güvence ediyor, neyi etmiyor: [02](02_calisma_kurallari.md), kural 1.
- Ekibe devredilenler: [açık notlar](acik-notlar.md), "Ekibe devredildi" ([0036](kararlar/altyapi.md#karar-0036)).

## Son ölçüm

- **Son ölçüm (2026-12-08, Windows, hakem açık):** 13 arayüz sorusu üçer kez: yanlış gösterilen 0, doğru gösterilen 8 soru, veto 1 (günlük 3174), süre aşımı 0 ([0061](kararlar/hakem.md#karar-0061)). Testler 2434 geçti, 17 xfail ([0062](kararlar/olcum.md#karar-0062)).
- Önce/sonra tabanları:
  - 33 V2 sorusu (2026-12-08): doğru gösterilen 9, yanlış gösterilen 0. **Dosyanın yeri repoda yazılı değildi**; Windows bilgisayarında `~/va-denetim/v2/taban-20261208.json` (ve `taban-20261208.duzeltme.md`), repo dışı. Mac'te olup olmadığı bilinmiyor.
  - 13 arayüz sorusu: yukarıdaki satır.
  - Okuma: 313 değerde gösterilen 273; B2 hedefte doğru 54, gösterilen yanlış 2, koruma ihlali 0, gerileme 0 ([V1 özeti](_archive/v1-ozet.md), "Son ölçümler"; taban dosyaları `~/va-olcum/` altında, Mac'te).
  - Taban 7 ve 11: 40/40 ve 40/40, hakemsiz ([V1 özeti](_archive/v1-ozet.md)); hakemli yenileme yapılmadı ([0062](kararlar/olcum.md#karar-0062)).

## V2 sırası

1. **Mac oturumu** (hakemli taban, iki okuma denemesi, tek yeniden işleme, değerlendirme, Windows paketi): [01_aktif_gorev.md](01_aktif_gorev.md).
2. **Başlık onayı:** V2 sonuna ertelendi, tek soru B2 (danışman önerisi, ürün sahibi kabulü, 2026-12-08).
3. **V2 listesinin kalanı, olduğu sırayla** (numaralar [V1 özeti](_archive/v1-ozet.md), "V2 listesi"):
   - 2: Kural 8'in kalanı. Form satırları Mac oturumunun 3. adımında; satırlara sütun adı kalır ([0050](kararlar/parcalama-ve-donusturme.md#karar-0050)).
   - 3: Para birimi "$"ın okuyucu parçasında kalması; deneme geri alındı, yeniden deneme koşulu kararda ([0048](kararlar/parcalama-ve-donusturme.md#karar-0048)).
   - 4: Beden açığı 3, "Bel 40 ve 42" ([0046](kararlar/dogrulama.md#karar-0046)).
   - 5: "…" ile birleştirilmiş alıntı ve 0052'nin öbür üç açığı ([0052](kararlar/dogrulama.md#karar-0052)).
   - 6: Bold s.11 sözcük düzeltmeleri (okuyucu istemi; ekip onayı).
   - 7: Notu okunmayan fark tabloları ([0029](kararlar/parcalama-ve-donusturme.md#karar-0029)). Şablon satırı (D6) ayrı iş değil: hakem ve Kural E birlikte kapatıyor ([0062](kararlar/olcum.md#karar-0062)).
   - 8: Okuyucunun düşürdüğü sütunları ikinci okumadan tamamlamak.
   - 9: Grafik ve şekil içeriği. 10: Sesli modda gerçek konuşmacı. 11: Görsel gösterme. 12: Belge sürüm yönetimi. 13: Okuma önbelleğinin sınırlanması. 14: Qwen3-VL için yedek ZDR okuyucu.
- Listenin 1. maddesi (anlam denetimi ve hakem) kapandı: hakem ölçüldü ve açıldı ([0057](kararlar/hakem.md#karar-0057)–[0061](kararlar/hakem.md#karar-0061), [0062](kararlar/olcum.md#karar-0062)); kalanı aşağıda izleme.

## İzleme

- Hakem: günlükte "hakem: süre aşımı" ve "hakem: hata" sayısı (gizlenen doğru cümle); Azure ZDR ucu listeden düşerse uygulama soru cevaplamaz ([açık notlar](acik-notlar.md), "Gerçek belgelerde izlenecekler").
- Hakemin kaçırdığı iki tür: günlük 2564, "250 karakter" ([0059](kararlar/hakem.md#karar-0059)) ve günlük 2598, şablon satırı XS-5XL ([0062](kararlar/olcum.md#karar-0062)).
- RL4, çeviri düşmesi, gizlenen ölçü oranı, WARNING satırları: [açık notlar](acik-notlar.md), "Gerçek belgelerde izlenecekler".

## Karar bekleyenler

0. Aktif görevin planı: oturum başında tek onay ([01](01_aktif_gorev.md)).
1. Qwen3-VL'in tek ZDR sağlayıcısı var; devre yeniden açılırsa seçenekler ([açık notlar](acik-notlar.md), "Okuma ve taranmış sayfalar").
2. Tolerans denetimi silinsin mi ([açık notlar](acik-notlar.md), "Cevap ve doğrulama").
3. Ses yüklemesi 1 MB üstünde geçici dosyaya düşebilir; yükleme bellekte mi tutulsun ([açık notlar](acik-notlar.md), "Uygulama").
4. Koruma testi olmayan geri alınmış kararlar: 0020, 0030, 0032, 0034 ([açık notlar](acik-notlar.md), "Cevap ve doğrulama").

Kapanan (2026-12-08): karar dosyaları daha da bölünsün mü (okuma-ocr, dogrulama, surec-ve-turlar, olcum, parcalama-ve-donusturme, dogrulama-niteleyici ve cevap-modeli ~10 bin token hedefini tutmuyor): şimdilik hayır (ürün sahibi, 2026-12-08). Ölçümde hakemin süre sınırı: 30 sn kalır ([0062](kararlar/olcum.md#karar-0062)).

## Açık kural 1 riskleri

Kaynak: [V1 özeti](_archive/v1-ozet.md), "Bilinen kural 1 açıkları" (tam metin orada) ve sonraki kararlar.

*Anlam (doğrulamanın güvencesi dışında; hakem bir kısmını durduruyor):*
- Şablon satırı: "Beden aralığı (Chart Size Range) XS-5XL'dir." biçimi; Kural E ve hakem birlikte kapatıyor, 2598 biçimi hakemden kaçıyor ([0032](kararlar/dogrulama.md#karar-0032), [0062](kararlar/olcum.md#karar-0062)).
- Notu okunmayan 4 fark tablosu: fark değeri ölçü diye gösterilebilir ([0029](kararlar/parcalama-ve-donusturme.md#karar-0029)).
- RL Level 4 "%100" (doğrusu %95; xfail) ve "en az %95" (günlük 2727; doğrusu ≥97%).
- FastReact "250 karakter" (günlük 2564; doğrusu 15): hakem de kaçırıyor ([0059](kararlar/hakem.md#karar-0059)).
- Bold 56mm: "14 ve 7" cümlesini yalnız OCR işareti gizliyor (xfail); başka satırın dört ayarını hakem veto etti (günlük 3174, [0061](kararlar/hakem.md#karar-0061)).
- Bold "48mm" (günlük 2965): kadın sorusuna çocuk bloğunun değeri.

*Doğrulayıcı (değer kaynakta var, bağı ya da birimi yanlış geçebilir; günlükte gösterilmiş cümle 0):*
- "…" ile birleştirilmiş alıntı tek hücre okunuyor; 0052'nin öbür üç açığı ([0052](kararlar/dogrulama.md#karar-0052)).
- Düz metin satırında etiketin birimi bütün sayılara gidiyor; harfle başlayan kod satır adı sanılıyor.
- Beden açığı 3, "Bel 40 ve 42" ([0046](kararlar/dogrulama.md#karar-0046), xfail).
- Bitişik kesir ("1¼" yazarken "11"; xfail) ve boşluklu karma kesirde tam kısım ([0056](kararlar/dogrulama.md#karar-0056)).
- Kesik alıntı: ham uzunluk kapısı boşlukla aşılabiliyor; listede olmayan sayı sözcükleri denetlenmiyor ([0045](kararlar/dogrulama.md#karar-0045)).

*Sayısız ya da biçim:*
- "$" okuyucu parçasında siliniyor, sayı doğru ([0048](kararlar/parcalama-ve-donusturme.md#karar-0048)).
- Bold s.11'de birincil okuma sözcükleri "düzeltiyor"; Lacoste s.5 "Hosiety".
- Seste boşlukla gruplanmış binlik ("1 500") yanlış okunuyor; aralık tiresi parçada boşluksuz "-".
- Kural 8: tablo satırlarının %23,8'i sütun adı taşımıyor ([02](02_calisma_kurallari.md), kural 8).

*Hakemden gelen:*
- Hakem sağlayıcısı çökerse ya da 2,5 sn'de cevap vermezse değer gösterilmez (yanlış değil, gizleme; [0061](kararlar/hakem.md#karar-0061)).
