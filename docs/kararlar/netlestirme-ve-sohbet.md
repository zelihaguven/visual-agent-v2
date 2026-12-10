# Kararlar: Netleştirme ve sohbet

Bütün konular, okuma notları ve kapanmış kararı arama komutu: [CONTEXT.md](CONTEXT.md).

## Netleştirme ve sohbet

### Elle yazılmış netleştirme kuralları çıkarıldı
- **Ne zaman:**
  - Eski pilotta eklendiler (2026-10-10…16): soru öncesi netleştirme, sözlük, marka takma
    adları, K7 arama sonrası netleştirme, skor tabanı.
  - Kaldırıldılar (2026-11-03…06): `b34efc1`, `e23525e`, `3f4ad00`, `a6d3e03`. K7
    varsayılanda kapatıldı.
  - Bu repoda hiç yok (0001: belgeye özel kural yok).
- **Neden:**
  - Kurallar, 7B modelinin sormak yerine tahmin etmesi yüzünden eklenmişti.
  - Şema C kurallar kapalıyken de tabana yetişti.
  - K7 ölçümü (62 soru × 3 durum, `okuma_nihai_ara_2026-11-06.md` §14): K7 kapatılınca
    değer farklı netleştirme 12/15'ten 13/15'e çıktı, "bulunamadı" 17/18'den 18/18'e
    çıktı, değer aynı soruda 10/13'ten 8/13'e indi. Doğrulanmış yanlış her durumda 0.
  - Belge skoruna göre netleştirme yöntemi olumsuz sonuç verdi (10/5/0'dan 7/8/2'ye;
    `PILOT-RAPORU` §7).
- **Yeniden düşünülür:** Yalnız alandan bağımsız bir kural olarak.

### Netleştirmeyi model önerir; aynı cevabı veren adaylar sorulmaz
- **Ne zaman:** `#4d6b971` (PR #13).
- **Neden:** Model birden çok belge arasında netleştirme isterse, en üstteki adayla bir
  kez daha cevap istenir. Her alıntı (en az 3 kelime) diğer adaylarda da birebir geçiyorsa
  cevap verilir. Düğmeler yalnız 2–4 aday belgede gösterilir. Ölçüm: seed 7 ve 11'de
  37/40, yanlış 0, önce ve sonra aynı.
- **Taranmış aday (2026-11-22, dal `ortak-cevap-tarama-rozeti`; ürün sahibi kararı).** Diğer
  adayda eşleşen parça taramadan okunduysa (sayfa okuyucusu) cevap yine verilir ama "kısmen
  doğrulandı" kalır, rozeti "Taramadan okundu" olur; önceden "doğrulandı" çıkıyordu
  (`ask/agreement.py`, 0022'nin kod incelemesinde bulundu). Dijital adayla eşleşen cevap
  "doğrulandı" kalır; eski OCR yolundan okunan aday eşleşme sayılmazdı (0022; yol 0028 ile
  kaldırıldı). Alıntıdaki
  değeri taranmış adayda belirsiz okunmuşsa o aday da eşleşme sayılmaz, netleştirme kalır (tek
  belgede cümle gizlenirdi; kod incelemesinde bulundu, bu dalda kapatıldı). İlk aday
  taranmışsa eskisi gibi netleştirme sorulur (ilk adayın cevabı tam doğrulanmış olmalı).
  Bugünkü veride bu yoldan geçen cevap yok: Mac soru günlüğünde iki ve daha çok belgeye atıflı
  91 doğrulanmış cevabın hiçbiri taranmış belgeye atıf yapmıyor; taban 7 ve 11'de iki belgeye
  atıflı cevap yok. Ölçüm (Mac, bugünkü taban `eski-yol-2026-11-21`; önbellekten, ağa
  gitmeden): iki set 39/40, doğrulanmış yanlış 0, kırk sorunun kayıtları ve rozetleri
  öncekiyle aynı. Bilinen: diğer adayda alıntı hem taranmış hem dijital parçada geçiyorsa
  arama sırasında önde olan belirler (kısmen doğrulandı ya da doğrulandı; ikisi de güvenli).
- **Bilinen kalan:** Aynı adımı farklı menü yoluyla anlatan adaylar (açık notlar).

### Selam, envanter ve bekleme cümleleri sabit metin; modele gitmez
- **Ne zaman:** `#607714a`, `#de50e4c`, `#0791a80`, `#4d6b971`.
- **Neden:**
  - Gecikme yok ve ses önceden hazır.
  - Envanter 4'ten çok belge listelemez. Önceden soruya bakmadan "377 belge… Hangisini
    soruyorsunuz?" diyordu.

### Niyet sınıflandırıcı: selam, envanter ya da belge sorusu (yardımcı model)
- **Ne zaman:** `#607714a`, `#2ad898d` (`generation/intent.py`; sınır 1,5 sn).
- **Ne yapıyor:** Mesajın selam, hal hatır, teşekkür, veda, "soracağım" gibi bir giriş,
  envanter sorusu ya da belge sorusu olduğunu ayırıyor.
- **Neden:**
  - Commit mesajlarında yazan gerekçe: sabit cevaplar aramaya ve modele gitmeden, gecikmesiz
    verilsin; ses önceden hazır olsun.
  - Ölçümü yok.
- **Not:** Eski pilotun önerdiği "soru niyeti" sınıflandırması (makine ayarı / ürün
  gereksinimi / arıza / hata kodu; `PILOT-RAPORU` §8) bu değil. O hiç yapılmadı.

### Sohbet bağlamı ve takip soruları
- **Ne zaman:** `#fcab57c`, `#c41089d`, `#350c4c2`.
- **Ne yapılıyor:**
  - Takip sorusu önceki soruyla tamamlanıyor (yardımcı model, `generation/rewrite.py`).
  - Önceki cevap kaynak sayılmıyor.
  - Kullanıcının söylemediği kod, sayı ya da beden tamamlanmış soruya girerse soru geri
    soruluyor.
  - Takip sorusu son doğrulanmış cevabın belgesinde aranıyor. Yeni söylenen kod bu kapsamı
    kaldırıyor.
  - Bağlamın belgeleri silindiyse hangi belge olduğu soruluyor.
- **Neden:** Commit mesajlarında davranış yazılı; ölçülmüş bir gerekçe yok.
- **Ürün ya da model değişince beden taşınmaz; aynı ürünün sürümü değişince taşınır
  (2026-11-21, ürün sahibi kararı; dal `urun-degisince-beden`).** Takip sorusu başka bir
  ürünü ya da modeli adlandırıyorsa önceki turun bedeni tamamlanmış
  soruya girmez; sistem bedeni sorar. Eski "bilinen kalan" (`dikim-sohbet-1-t4`, 10 tekrarın
  hiçbirinde geçmedi) bununla kapandı: beklenti değişti, davranış değil.
  - **Teşhis.** Tamamlama yalnız bağlamdaki tek soruyu ve yeni mesajı görür
    (`ask/context.py`); cevap modeli önceki turları hiç görmez. Konuşma: "PNT-1126 M beden iç
    paça 74,0 cm miydi?", "Peki dış paça kaç?" (beden taşındı), "Peki kordon boyu kaç?"
    (bulunamadı; bağlam değişmedi), "Peki PNT-1162 modelinde iç paça kaç?". Dördüncü turda
    yardımcı modelin gördüğü önceki soru "PNT-1126 M beden dış paça kaç?" idi, yani beden
    önündeydi; araya giren tur bağlamı kesmiyordu. Aynı girdiyle 3 çağrının 3'ünde ve dört
    Türkçe değişkenin dördünde beden düştü; istemdeki örneğin Türkçesinde de. Beden yalnız
    istemdeki İngilizce örneğin kendisinde korundu. `is_grounded` yalnız uydurulan değeri
    yakalar, düşen sözcüğü fark etmez.
  - **Gerekçe.** Kural 1: taşınan beden sorulmamış bir bedenin değerini kendinden emin
    verdirir (kullanıcı yeni ürünün başka bir bedenini ya da hepsini kastetmiş olabilir).
    Davranış dile göre değişiyordu (İngilizcede taşıyor, Türkçede düşürüyordu). Taşımak hiç
    ölçülmüş bir karar değildi: ilk sürümden (`#fcab57c`) beri istemde yazılıydı.
  - **Değişen.** Tamamlama isteminden "ürün, model ya da sürüm değişince önceki sorunun
    bedenini koru" cümlesi ve örneği çıkarıldı (`generation/rewrite.py`); sonrasında İngilizce
    örnek de bedensiz tamamlandı (tek çağrıyla denendi; yardımcı model `gemma-4-26b`). Senaryo üreticisinde (`evals/scenarios/sewing.py`)
    `dikim-sohbet-1-t4`'ün beklentisi netleştirme oldu; taban 7 ve taban 11 yeniden üretildi,
    `gold.json` dosyalarında yalnız bu turun beş alanı değişti. Kod davranışı değişmedi.
  - **Bedeli.** Kullanıcı bir tur fazla yazar ve tek belgede netleştirme seçeneksizdir
    ("Hangi beden için?"; 0020). Ürün değişmeyen takiplerde beden taşınmaya devam eder
    ("L beden?" → "Etiketi ne?").
  - **Ölçüm (Mac, 2026-11-21; dalın koduyla, karşılaştırma `evals/output/mac-main-2026-11-21`).**
    Taban 7 ve taban 11: 39/40 (main 38/40), doğrulanmış yanlış 0, haksız ret 0; takip
    soruları 5/5 (main 4/5). Değişen tek soru `dikim-sohbet-1-t4`: cevap aynı (netleştirme),
    beklenti değişti. Öbür dokuz takip turunun tamamlanmış sorusu iki sette de main ile
    birebir aynı; konuşma dışı 30 sorunun cevabı da aynı (cevap modeli çağrıları önbellekten;
    yalnız tamamlama çağrıları canlı). Kalan tek soru iki sette de `sql-ekran-uzunluk` (ekran görüntüsünden okunan değer).
    Açık cümle eklendikten sonra yeniden ölçüldü: iki set yine 39/40, doğrulanmış yanlış 0.
    Takip turlarından birinin tamamlanmış sorusu sözcük düzeyinde değişti (`sql-sohbet-1-t2`:
    "yeni bir kolon eklerken" → "yeni kolon eklerken"); cevabı aynı komut, doğrulanmış.
    Öbür turların tamamlanmış sorusu main ile aynı. Daraltılmış cümleyle üçüncü ölçüm aynı
    sonucu verdi (39/40, doğrulanmış yanlış 0; tek fark yine `sql-sohbet-1-t2`'deki sözcük,
    kabul edildi).
  - **İsteme açık cümle (ürün sahibi kararıyla ek, tek düzeltme turunun dışında).** İnceleme
    bulgusu: cümle çıkınca davranış istemde yazılı kalmamıştı; kalan cümleler harfiyen
    okununca bedeni taşıtıyordu ve bedenin düşmesi yardımcı modelin eğilimine dayanıyordu.
    Eklendi: "When the new message names another product or model, do not carry over the size
    of the previous question" ve örneği.
  - **Sürüm: beden taşınır (karar daraltıldı, 2026-11-21).** İlk yazımda cümle sürümü de
    kapsıyordu ("product, model or version"). Yardımcı model sürümde uymadı: "SRT-4294 Rev B M
    beden iç paça kaç?" → "Peki Rev A?" Türkçe ve İngilizce 6 çağrının 6'sında "SRT-4294 Rev A
    M beden iç paça kaç?" oldu. Karar buna göre daraltıldı ve istemden "or version" çıkarıldı;
    istem davranışla aynı. Gerekçe: kullanıcı büyük olasılıkla aynı bedeni aynı ürünün başka
    revizyonunda soruyor; ürün aynı kaldığı için sorulmamış bir ürünün değeri verilmiyor ve
    "Anlaşılan soru" ekranda gösteriliyor. Bedeli: kullanıcı öbür revizyonun başka bir
    bedenini kastettiyse M'nin değeri verilir; ekrandaki tamamlanmış sorudan görür.
  - **Deneme (yardımcı model, her durum 3 çağrı; sürümü de kapsayan ilk cümleyle).**

    | Durum | Önceki soru → yeni mesaj | Çıktı (3/3) |
    | --- | --- | --- |
    | TR ürün değişti | "A-100 M beden genişlik kaç?" → "Peki B-200?" | "B-200 genişlik kaç?" |
    | EN ürün değişti | "What is the width of A-100 in size M?" → "And B-200?" | "What is the width of B-200?" |
    | TR ürün ve ölçü değişti | "PNT-1126 M beden dış paça kaç?" → "Peki PNT-1162 modelinde iç paça kaç?" | "PNT-1162 modelinde iç paça kaç?" |
    | TR sürüm değişti | "SRT-4294 Rev B M beden iç paça kaç?" → "Peki Rev A?" | "SRT-4294 Rev A M beden iç paça kaç?" |
    | EN sürüm değişti | "What is the inseam of SRT-4294 Rev B in size M?" → "And Rev A?" | "What is the inseam of SRT-4294 Rev A in size M?" |
    | TR ürün aynı | "A-100 M beden genişlik kaç?" → "Peki dış paça?" | "A-100 M beden dış paça kaç?" |
    | EN ürün aynı | "What is the width of A-100 in size M?" → "And the height?" | "What is the height of A-100 in size M?" |
    | TR yalnız beden değişti | "CKT-7308 S beden bel kaç?" → "L beden?" | "CKT-7308 L beden bel kaç?" |

    Daraltılmış cümleyle aynı sekiz durum üçer kez yeniden denendi: çıktılar tablodakilerle
    birebir aynı (24 çağrının 24'ü). Ürün değişince beden düşüyor, sürüm değişince ve ürün
    aynıyken taşınıyor; istem ile davranış artık aynı.
  - **Bilinen sınırlar (inceleme turu).** (1) Bu tur artık her netleştirmeyle geçer;
    tamamlama hatasından gelen netleştirme de ("soruyu birleştiremedim") geçer sayılır.
    Ölçümde tamamlanmış soru elle doğrulandı: iki sette de model var, beden yok. (2)
    `evals/baselines/taban` altındaki eski özetler (2026-11-23'te silindi; git geçmişinde) bu
    turu hâlâ kalan soru sayıyordu; 38 → 39
    iyileşme değil, beklenti değişikliğidir.
- **Tamamlama kullanıcının sözcüğünü önceki sorununkiyle değiştirirse kullanıcının sorusu
  aranır (2026-12-01, dal `sohbet-takip-duzeltme`; kod, istem değişmedi).** RL arayüz testinde
  (Windows günlüğü 2260) "Kalibrasyon geçmezse QCI'ya ne yazılır?" ardından "Paketlemede MD
  makinesi kalibrasyondan geçmezse ne yapılır?" "…QCI'ya ne yazılır?" diye tamamlandı;
  "Tüm belgelerde ara" düğmesi de tamamlanmış soruyu gönderdi (`TurnView`, tasarım gereği).
  - **Kural (`_swaps_user_word`):** kullanıcının 4+ harfli bir sözcüğü tamamlamada yoksa ve
    yerine önceki soruda geçen, yazımı benzeyen (benzerlik ≥ 0,75) ama kökü farklı (ortak ön ek
    < 4 harf; Türkçe ek sondadır) bir sözcük geldiyse soru takip sayılmaz: kullanıcının yazdığı
    soru, konunun belgelerinde aranır (yeni kod söylendiyse kapsam devralınmaz). Kapsamda
    yoksa mevcut "Tüm belgelerde ara" düğmesi çıkar.
  - **Neden dar:** ilk sürüm (kullanıcının sözcüğü atılırsa takip değil) incelemede gerçek
    takipleri bozdu ("What about XL?", "Peki bunun yüksekliği?", "İkincisi", ek ve dil
    değişimi; bunlar kapsamsız aranıyordu). Bu kalıplar testte (`test_ordinary_follow_ups_still_follow`).
    Yeni sözcüğün yazım düzeltmesi ("kalabailr" → "kalabilir") tetiklemez. Bilinen sınır:
    önceki soruda geçen sözcük ilk harflerinde yanlış yazılırsa ("yazlım" → "yazılım")
    tetikleyebilir; soru yine konunun belgelerinde, yazıldığı gibi aranır.
  - **Bilinen sınır:** benzemeyen sözcükle değiştirme yakalanmaz (3S testi, günlük 2275:
    "Görünür 3S alanında…" → "Standart 3S alanında…"; cevap yine doğruydu).
  - **2026-12-03'te genişletildi (ürün sahibi kararı, dal `dogrulama-takip-20261203`):**
    `_swaps_user_word` yerine `_drops_user_word`. Yeni kanıt (Windows günlüğü 2615, 2623):
    "hangi aralıkta" → "en az" ve "kaç olmalı" → "56mm 3S için … nedir" benzer yazımlı
    değildi. Sözcük atma artık kısa sözcüklerle de sayılır. İlk sürümü bozan kalıplar şu
    yollarla korunuyor: dolgu, zamir, nezaket ve niyet fiili listesi; ek değişimi; ve
    tamamlamanın iki sorudan da gelmeyen bir sözcük getirmesi (çeviri, yazım düzeltmesi).
    Ayrıca kendi soru sözcüğü, belge adı ve alanı olan ve zamir taşımayan mesaj tamamlanmaz.
  - **Aynı dalda:** `marked_tokens` iki işaretli parça arasındaki uzun ya da boşluklu tireyi `_words` gibi
    okur; "6–9" iki sayı sayılıp tamamlama "kullanıcının söylemediği değer" diye
    reddediliyordu (günlük 2263, 2264).

### Gizlenen cevabın turunda da kullanıcının sorusu bağlama girer (değiştirildi)
- **Ne zaman:** 2026-11-12, `sohbet-baglami` dalı, `ask/context.py` (`next_context`).
- **Kural:**
  - Takip sorusu kullanıcının önceki sorularından tamamlanır.
  - Gizlenen ya da doğrulanmamış cevap bağlama girmez. Cevabın kendisi zaten hiç girmiyor;
    belgeler yalnız doğrulanmış cümlelerin kaynaklarından gelir.
  - Cevap gizlense de kullanıcının o turdaki (tamamlanmış) sorusu bağlama girer. Belgeler o
    turda gerçekten aranan belgelerdir: tur yeni bir kodla arandıysa kodun belgeleri
    (aşağıdaki "Sorudaki kod aramayı kodun belgelerine daraltır"), kod çok belgede geçtiği için
    bütün belgelerde arandıysa kapsam boştur.
  - Önce, tümü gizlenen cevapta bağlam bir önceki turda kalıyordu.
  - **Düzeltme (`kapsam-mesaji` dalı, 2026-11-12):** İlk sürümde gizlenen turda belgeler
    önceki bağlamdan kalıyordu. Ürün sahibinin denemesinde şu oldu:
    - "PNT-1126 M beden iç paça kaç?" ve ardından "PNT-1162 S beden bel kaç?" (cevap
      gizlendi, ama tüm belgelerde arandı).
    - "peki l beden?" sorusu PNT-1126'nın belgesine (dikim-excel) sınırlandı.
    - Sonuç "PNT-1162 belgelerde geçmiyor" oldu; kod aslında dikim-pdf'te var.
  - **Mesaj kuralı:**
    - "X belgelerde geçmiyor" yalnız kod hiçbir görünür belgede yoksa çıkar.
    - Kapsam önceki sohbetten miras alındıysa ve kod başka belgede varsa sebep metni boş
      kalır. Arayüz "Bu bilgi bu belgede yok" der ve "Tüm belgelerde ara" düğmesini gösterir.
    - Kullanıcı belge seçtiyse ve kod başka belgede varsa "seçilen belgelerde geçmiyor"
      çıkar.
- **Neden:** Sadakat turu ölçümünde (`main`, PR #24) `dikim-sohbet-2` sohbetinde şu oldu:
  - "S beden bel?" sorusunun ardından "L beden?" sorusunun cevabı birim kuralıyla gizlendi.
  - Bağlam S bedende kaldı. "Etiketi ne?" sorusu "S beden etiketi" diye tamamlandı.
  - Kullanıcı L bedeni sorarken S bedenin etiketi doğrulanmış gösterildi (seed 7,
    doğrulanmış yanlış 1).
- **Ölçüm** (bugünkü `main` üzerine; doğrulama ve istem değişmediği için ilk turlar
  önbellekten):
  - `dikim-sohbet-2-t3` iki sette de L bedenle tamamlandı ve doğru.
  - Doğrulanmış yanlış 0.
  - `main`e göre kötüleşen soru yok; iyileşen takip sorusu seed 7'de 1, seed 11'de 3.
- **Yeniden düşünülür:** Gizlenen turun sorusu yanlış tamamlanmışsa, sonraki tur bu yanlışı
  taşır. Böyle bir durum görülürse yeniden ele alınır.

### Sorudaki kod aramayı kodun belgelerine daraltır
- **Ne zaman:** 2026-11-20, `kod-kapsami` dalı; ekip kararı (tasarım onaylı).
- **Kural:**
  - Belge seçilmemiş, soruda belge adı geçmiyor ve önceki turdan kapsam gelmiyorsa, sorudaki
    kodların geçtiği belgeler kapsam olur (`resolve_scope`, `_code_documents`).
  - En çok 4 belgede geçen kod daraltır: netleştirme düğmesi sınırıyla aynı
    (`_MAX_CLARIFY_DOCUMENTS`), kapsam netleştirilebilir kalır. Daha çok belgede geçen kod
    (ortak bileşen kodu, ör. bütün tech pack'lerdeki iplik) daraltmaz.
  - Birden çok kodda daraltan kodların belgeleri birleşir; birleşim 4'ü aşarsa daraltma yok.
    Hiçbir belgede olmayan kodun davranışı aynı ("X belgelerde geçmiyor").
  - Daraltma önceki turdan miras değildir (`scope_inherited` değişmez); sonuç
    `scope_narrowed` taşır.
  - Kodla daraltılan turda "bulunamadı" çıkarsa arayüz mevcut "Tüm belgelerde ara" düğmesini
    gösterir. Düğme `all_documents` işaretiyle gönderilir; o soruda kod daraltmaz. Kendiliğinden
    yeniden arama yok.
- **Neden:** 20 Kasım teşhisi: "GML-6473 modelinde M beden bel kaç" sorusunda kod yalnız
  dikim-tarama'da geçtiği hâlde arama bütün belgelerde yapıldı; ilk 8 parçaya PNT-1126'nın bel
  satırı girdi ve model iki ürünün değerini "çelişki" diye birlikte yazdı.
- **Ölçüm (2026-11-20):**
  - n11 önbelleğinden çevrimdışı: kapsamı değişen yalnız SQL soruları (set başına 7; kolon
    adları SQL belgelerine daraltıyor). Kumaş, dikim ve FastReact soruları değişmedi.
  - Canlı: taban 39/40 ve 39/40 (yalnız bilinen `dikim-sohbet-1-t4`), FastReact 17 sorunun
    cevabı n11 ile aynı, doğrulanmış yanlış 0; `sql-netlestir` iki sette de netleştirme.
  - "GML-6473 modelinde M beden bel kaç?" 5/5 yalnız dikim-tarama'dan, 38,0, çelişki notu yok.
  - Sınır seti 24 × 5: D2 (MNT-8598, fotoğraf) "bulunamadı"dan 5/5 doğru değere (40,0); A4 bir
    gizlenen koşudan 5/5 doğruya. Diğer sorular n12 ile aynı sınıfta.
  - D1 ("SRT-4294 M beden bel kaç?"), sınır setinde 3/5 netleştirme, 2/5 yalnız Rev B'nin
    değeri (revizyon adı yok). Aynı soru sırayla 10'ar kez: daraltmalı 9 netleştirme, 1 iki
    revizyon birlikte (Rev B cümlesi revizyon adı taşımıyordu); "tüm belgelerde" 3 netleştirme,
    6 iki revizyon birlikte, 1 servis hatası. İki kipte de tek revizyon 0. Sonuç: daraltma D1'i
    kötüleştirmiyor; sınır setindeki atlama model değişkenliği.
  - Maliyet: canlı ölçümler toplamı ~0,038 $.
- **Bilinen sınırlar:**
  - Revizyon belirtilmeyen soruda netleştirme bazen atlanıyor (PR öncesinde de var): model
    tek revizyonun değerini revizyon adı olmadan verebiliyor (D1, sınır setinde 2/5).
  - Kod bir belgede, cevap başka bir belgedeyse ilk tur "bulunamadı" der; kullanıcı "Tüm
    belgelerde ara"ya basmalıdır.
  - Kod sayılan her ad daraltır: SQL kolon adları (`MUSTERI_KODU`), küçük harfli alt çizgili
    adlar, "A4", "UTF-8" gibi terimler de.

### Gerekçesiz "bulunamadı"da en yakın başlıklar gösterilir
- **Ne zaman:** `#0e60352` (PR #14), `ask/related.py`.
- **Ne yapılıyor:** Aramada en yakın çıkan en fazla 4 başlık (bölüm ya da belge adı)
  gösteriliyor; parça içeriği aktarılmıyor.
- **Neden:** Commit mesajında davranış yazılı. Ayrı ölçümü yok; aynı commit'in ölçümü (seed 7
  ve 11 37/40, yanlış 0) istem değişikliğiyle birlikte alındı.

### Kapsam: ilk sürüm yalnız yazılı cevap verir; görsel gösterme ve şekil yorumlama yok
- **Ne zaman:** Ekip kararı, 2026-11-12.
- **Karar:**
  - Cevapta görsel yok. Şekil yorumlamak kapsam dışında; ürün hedefinde
    ("gerektiğinde görsel gösterme") var.
  - Pilottaki şekil açıklaması modeli taşınmadı; nedeni bilinmiyor (aşağıda).
  - Tasarım, pilot biriminin belgeleri görülünce sıfırdan yapılacak.
- **Beklenen davranış:** Şekildeki bilgi sorulursa cevap "bulunamadı" olur ya da yalnız
  metinde yazan söylenir. Değer uydurulmaz.
- **Yeniden düşünülür:** Pilot biriminin belgeleri görülünce.

### Şekil açıklaması modeli taşınmadı
- **Ne zaman:** Eski pilotta görselden şekil açıklaması bir VLM ile üretiliyordu
  (qwen2.5vl:3b, `figures.py`). Bu repoya taşınmadı.
- **Neden:** Neden bilinmiyor.
- **Durum:** Alanı dolduran kod yoktu. İstemin 10. kuralı, `PromptSource` ve `Element`
  içindeki `generated` alanı, doğrulamadaki ilgili dal ve `Chunk.generated` tanımı kaldırıldı
  (`#676e9e0`, `#301b76a`, PR #24).
  - Kayıtlı parçalar ve indeks bu alanı taşısa da model onu yok sayıyor.
  - Veri değişmedi; indeks yeniden işlenmedi.

## Karar belgeleri

<a id="karar-0020"></a>

### 0020: Tek belge varyantlarını listeleme (A yolu) denendi, geri çekildi
Tarih: 2026-11-20 (karar), 2026-11-21 (deneme ve geri çekme). Ürün sahibi kararı. Dal: `varyant-listeleme` (`d6109d6`; birleştirilmedi, referans olarak `origin`'de duruyor).

**Sorun.** Soru bir varyantı (beden, renk yolu, kıdem dilimi) söylemediğinde model netleştirme soruyor. İki belge arasında seçenekler belge adıyla düğme oluyor; tek belgenin içinde seçenekler bir satırın sütunları ya da aynı bölümün satırları olduğu için düğme üretilemiyor ve kullanıcı seçeneksiz bir soruyla kalıyor ("Hangi beden için?"; sınır setinde D4, D6).

**Denenen (A yolu, yalnız istem).** Aday belge tekse ve en çok 3 varyant görünüyorsa her varyant kaynaktaki adıyla, ayrı cümlede, kendi alıntısıyla listelenir; fazlaysa ya da iki ve daha çok belge varsa netleştirme sorulur; tamlık iddiası yok. İstemin 7. kuralı yeniden yazıldı, 9. kurala istisna cümlesi eklendi. Yanında: aynı adlı belgelerin modele ayrı gösterilmesi ve puanlayıcıda tek belgede listelemenin geçmesi (`listed_variants`).

**Ölçüm (Mac, 2026-11-21; taban 7 ve taban 11, kırkar soru, canlı; karşılaştırma `evals/output/mac-main-2026-11-21`).**

| Set | main | dal, ilk istem | dal, düzeltilmiş istem |
| --- | --- | --- | --- |
| Taban 7 | 38/40, doğrulanmış yanlış 0 | 38/40, doğrulanmış yanlış 1 | 38/40, doğrulanmış yanlış 0 |
| Taban 11 | 38/40, doğrulanmış yanlış 0 | 37/40, doğrulanmış yanlış 1 | 38/40, doğrulanmış yanlış 1 |

- Hedef soru `dikim-excel-netlestir`: ilk istemde iki sette de listeledi (taban 7'de üç ayrı cümle, geçti; taban 11'de üç bedeni tek cümlede, kaldı). Düzeltilmiş istemde ("değerleri tek cümlede birleştirme", "seçenek sorudaysa kısa ver") iki sette de yeniden netleştirme sordu. `ik-netlestir` hiçbir ölçümde listelemedi.
- İki belgeli netleştirme soruları (`dikim-revizyon-netlestir`, `sql-netlestir`) üç ölçümde de netleştirme sordu.
- "Doğrulanmış yanlış" sayılan tek soru `dikim-sohbet-1-t4` (takip sorusu; beklenen yalnız M bedenin değeri). Dal üç bedeni adlarıyla listeledi; değerler ve bedenler kaynakta doğru, ekranda yanlış değer yok. Puanlayıcı beklenmeyen iki değeri yabancı saydı. Kök neden cevap isteminde değil (açık notlar).
- Tek değerli cevapların biçimi bozuldu: çıplak değer ("103,0") tam cümleye döndü ("PNT-1126 modelinde S beden dış paça 103,0."). Düzeltilmiş istemde iki sette 25 cevap `main`'dekinden belirgin uzundu (taban 7'de 11, taban 11'de 14); ilk istemde de görüldü, sayılmadı. Hepsi doğru ve geçiyordu.
- FastReact ve sınır seti ölçülmedi; kabul koşulları taban setlerinde tutmayınca ölçüm durduruldu. Harcanan toplam 0,027 USD. "Aynı belgede farklı ürün" cümlesini sınayan soru ölçüm setlerinde yoktu.

**Gerekçe.** Aynı istemle hedef sorularda kararsız davranış (bir ölçümde listeledi, diğerinde sordu); tek değerli cevapların biçimi bozuldu (25+ cevap uzadı); listeleme yalnız istemle güvenilir değil. İstem üçüncü kez değiştirilip ölçülmedi.

**Karar.** A yolu geri çekildi; `varyant-listeleme` birleştirilmedi. Düğme etiketli netleştirme de reddedilmişti (2026-11-20: kaynaktan türetilen etiketler kullanıcıya bir şey söylemiyordu, plan büyüktü, her tıklama ikinci bir model çağrısı istiyordu). Netleştirme bugünkü hâliyle kalır: iki ve daha çok belgede düğmeli, tek belgede seçeneksiz soru. `#a2eaf46` ve `#2ad898d`'nin kuralları geçerli.

**Dalda kalan, ileride işe yarayabilecekler.** Aynı adlı belgeleri modele ayrı gösteren `format_sources` değişikliği ("Ad (2)"; `ayni-adli-belgeler` dalında yapıldı); puanlayıcıdaki `listed_variants`; istem metni.

<a id="karar-0070"></a>

### 0070: Seçenekleri tek belgeye düşen netleştirme gösterilmez; bir kez cevap istenir
Tarih: 2026-12-10. Ürün sahibi kararı (V3 adım 5). Dal: `v3-netlestirme`.

**Sorun.** Model netleştirme isteyip seçenekleri tek belgenin parçalarından verince düğme çıkmıyordu (düğme belgedir); kullanıcı düğmesiz bir soruyla kalıyordu. V3 setinde 110 koşunun 10'u (adım 4 ölçümü, günlük 2841–2928); elle kapanışta 4. ve 7. sorular. On koşunun hiçbirinde iki belge farklı değer vermiyordu; dokuzunda cevabı taşıyan parça 1. sıradaydı.

**Karar.** Seçenekler ikiden az belgeye düşerse soru gösterilmez. Aynı kaynaklarla, şemasında netleştirme türü olmayan istemciye bir kez daha sorulur (`_answer_without_asking`, `ask/steps.py`; `without_clarify`, `ask/clients.py`). Cevap herkesinki gibi doğrulanır ve hakemden geçer. Model yine sorarsa, "bulunamadı" derse, çıktı okunamazsa ya da servis düşerse sonuç "bulunamadı" ve en yakın başlıklardır. Sistem istemi değişmedi. İki ve daha çok belgeli netleştirme düğmeleriyle aynen kalır.

**Kapsam (ürün sahibi).** Kullanıcının elle seçtiği tek belgede (netleştirme düğmesine basınca da) ikinci çağrı yapılır. Kapsam dışı: sistemin kendi sorduğu düğmesiz sorular (takip sorusu birleştirilemeyince, bağlamın belgeleri silinince). Bilinen sınır: iki ve daha çok belge elle seçiliyken model aralarında sorarsa soru eskisi gibi düğmesiz gösterilir (`_clarification`).

**Yeniden açılan kararlar ve fark.**
- 0020 (A yolu): orada sistem isteminin 7. ve 9. kuralı bütün sorular için yeniden yazılmıştı; tek değerli cevapların biçimi bozulmuş, davranış kararsız çıkmıştı. Burada istem aynı, ilk çağrı aynı; ikinci çağrı yalnız çıkmaza girmiş soruda çalışır ve kararsızlığın sonucu kodda "bulunamadı"dır. Düğme etiketli netleştirme yine önerilmedi.
- 2 Aralık "gereksiz netleştirmeler olduğu gibi kalır": yalnız ikinci madde (beden yazılıyken tek belgede "Hangi Inseam ölçüsü için?") açıldı. Rev A / Rev B (iki belge) ve ürün adını taşımayan üçüncü aday aynen kalır.
- Ürün değişince beden taşınmaz kararının bedeli ("tek belgede 'Hangi beden için?' sorulur") artık şöyle: soru gösterilmez, cevap ya da "bulunamadı" gelir.

**Ölçüm (Windows, `va-veri-20261205`, hakem açık; `~/va-denetim/v3/olcum-20261210-adim5/`, günlük 2937–3046).** Aynı 110 koşu, önce = adım 4.

| | önce | sonra |
|---|---|---|
| netleştirme | 10 | 0 |
| seçeneksiz netleştirme | 10 | 0 |
| bulunamadı | 15 | 19 |
| bir cümlesi gösterilen koşu | 73 | 76 |
| cevaba ulaşan (doğru ya da uyarılı) | 69 | 72 |
| uyarısız yanlış, gösterilen uydurma | 0 | 0 |
| QM gösterilen | 28/28 | **27/28** |

- Eski on netleştirme koşusu: 3 doğru cevap (8 A1 ve 8 B2: üç marka grubunun değeri adlarıyla; 24 A2: 26), 2 gizli (11 B iki koşu: model 80/3/4 dedi, s.76 başlığı belirsiz işaretli ve hücre bağı), 5 "bulunamadı" (8 A2, 9 A iki koşu, 13 B2, 24 A1: cevap kaynaktayken ikinci çağrı "bulunamadı" dedi).
- İkinci çağrıların hiçbirinde model yeniden sormadı ve tek bir varyantı seçmedi.
- QM 27/28: 5 B1 (günlük 2946) doğru cümlesi hakem süre aşımıyla gizlendi; bu koşu yeni yoldan geçmedi (netleştirme yok). 12 A1 de aynı nedenle gizlendi (2959). Yeniden sorulmadı.
- Öbür değişimler koşudan koşuya model ve hakem farkı: 10 A iki koşu ve 24 B1 açıldı; 11 A2'nin "numune 32" cümlesi gizlendi.
- Taban 7 ve 11 (bu bilgisayarın önceki kaydına göre): 37/40 → 35/40 ve 37/40 → 35/40, doğrulanmış yanlış 0. Düşen ikişer soru `dikim-excel-netlestir` ve `ik-netlestir`: netleştirme bekleniyor, ikinci çağrı ikisinde de "bulunamadı" dedi (listeleme yok, tek seçim yok). `dikim-sohbet-1-t4` önce de kalıyordu; o da netleştirmeden "bulunamadı"ya döndü. İki belgeli `sql-netlestir` ve `dikim-revizyon-netlestir` değişmedi. Beklentiler değiştirilmedi (ürün sahibi).
- Bulut: 110 koşu 0,232 $, taban 7 ve 11 0,071 $; toplam 0,303 $.

**Bilinen sınırlar.** (1) İkinci çağrı 16 denemenin 11'inde "bulunamadı" dedi; şema `strict: false`, istem hâlâ "sor" diyor. İstemle tur atılmadı. (2) Bedeni söylenmemiş soruda kullanıcı artık "Hangi beden?" yerine "bulunamadı" ve başlıkları görür; bedeni yazarak yeniden sormalıdır. (3) Tutmazsa: ikinci çağrı silinir, seçeneksiz netleştirme doğrudan "bulunamadı" olur.

**Yönlendirme (ürün sahibi, 2026-12-10, aynı dal).** İkinci çağrı cevap çıkaramadığında sonuç artık "bulunamadı" değil yönlendirmedir (`Redirect`, günlükte `redirect`): "Bu soruya net bir cevap çıkaramadım. Sorunuzu ürün, beden ya da bölüm belirterek yeniden sorun." ve en yakın bölüm başlıkları (metin bilginin belgede olduğunu iddia etmez: netleştirmeye düşen bir "belgede yok" sorusunda da doğru kalır); arayüze düğmesiz netleştirme olarak gider, soru sohbet bağlamında kalır. Modelin ilk çağrıda verdiği gerçek "bulunamadı" aynen kalır. Taban 7 ve 11'de `dikim-excel-netlestir`, `ik-netlestir` ve `dikim-sohbet-1-t4` beklentisi yönlendirme oldu (senaryolar; yerel `gold.json` üreticiden yeniden kuruldu, eski dosyadan farkı yalnız bu üç soru: bu bilgisayarda `dikim-sohbet-1-t4` 21 Kasım'dan beri eski beklentiyle, cevap bekleyerek duruyordu). Önbellekten yeniden puanlama (bulut 0 $): 38/40 ve 38/40, doğrulanmış yanlış 0; taban 7'de `ik-netlestir`'in ikinci çağrısı önbellekte yoktu, yönlendirmeye servis hatası yolundan düştü. Kalanlar bu değişiklikten değil: taban 7'de `dikim-tarama-etiket` ve `dikim-foto-olcu`, taban 11'de `dikim-foto-olcu` ve `dikim-revizyon-netlestir` (iki revizyonu listeledi). Yukarıdaki tabloda "bulunamadı 19"un 5'i bu kodla yönlendirme olur; 110 koşu yeniden koşulmadı. 110 koşuda Y soruları netleştirmeye düşmedi.

**İncelemeden (code-reviewer) bilinen sınırlar.** İkinci çağrı akış olayı üretmez: sesli modda bu yoldan gelen doğru cevap okunmaz, yalnız ekranda görünür (ortak cevap yolunda da böyle). Günlükte bu soruların `raw_output` alanı iki satırdır (ilk ve ikinci çıktı); ikinci çağrının sağlayıcı bilgisi kayda girmez. Model iki belge arasında sorup soru adayı bire indirirse ikinci çağrı bütün kaynaklarla yapılır; ölçülmedi.

<a id="karar-0074"></a>

### 0074: İkinci çağrıya "sorma, koşuluyla yaz" talimatı; iki ölçümde QM şartı tutmadı ve geri alındı, hakem 4 sn ile yeniden ölçülüp birleşti (2026-12-10, Mac, `v3-ikinci-cagri`, `v3-ikinci-cagri-4sn`; ürün sahibi kararı, V3 6i)

- **Sorun (gerçek tanı, adım 5 günlüğü):** [0070](#karar-0070)'in ikinci çağrısında (`_answer_without_asking`) istem "değerler farklıysa listeleme, sor" diyor, şema sormaya izin vermiyor; model `bulunamadi` seçiyordu: 8 A2, 9 A (iki koşu), 13 B2, 24 A1.
- **Denenen (dalda `e03ea3b`, geri alındı `4af45d3`; `src/` ana dalla aynı; sonra hakem 4 sn ile yeniden ölçülüp birleşti, aşağıda):** yalnız ikinci çağrıda kullanıcı mesajının sonuna tek not: "Bu çağrıda netleştirme sorulamaz. Değerler koşula göre (ürün, marka grubu, seviye, sayfa) farklıysa her değeri kendi koşuluyla birlikte ayrı bir cümlede yaz. Kaynakta olmayanı yazma." İstem dosyası, ilk çağrı, doğrulayıcı ve hakem değişmedi; günlük tekrarı bu yüzden yapıya göre aynı (`verification/` ve `generation/` farkı boş).
- **Ölçüm (Mac, `va-veri-20261205` aynı veri, uygulama yolundan, hakem açık, günlük 2769–2878, bulut 0,256 $; önce = adım 5, Windows; kayıt `~/Downloads/va-denetim/v3/olcum-20261210-6i/`):**

  | | önce | sonra | şart |
  |---|---|---|---|
  | cevaba ulaşan (doğru ya da uyarılı) | 72 | 74 | ≥ 72: tuttu |
  | uyarısız yanlış | 0 | 0 | 0: tuttu |
  | gösterilen uydurma | 0 | 0 | 0: tuttu |
  | QM gösterilen | 27/28 | 26/28 | ≥ 27/28: **tutmadı** |
  | bulunamadı | 19 | 16 | |
  | bir cümlesi gösterilen koşu | 76 | 78 | |
  | hakem: geçti / veto / süre aşımı | 99 / 9 / 2 | 97 / 7 / 9 | |
  | hakem süresi, ortalama | 1,58 sn | 1,93 sn | |

  - *Hedef 5 koşu:* beşi de cevap. 8 A2: "çoğu ürün AQL 2.5", "Polo Refined Footwear (811) AQL 1.0", "lüks markalar AQL 0.65", her biri Tightened Level I ve ayrı cümlede; 9 A1 ve 9 A2: lüks markalarda ölçüm 0.65 TL I (9 A2 ayrıca işçilik 0.65 TL II); 13 B2: %50 ya da altı; 24 A1: SM 26 (s.15 doğrulanmış, s.16 uyarılı).
  - *Her değer kendi koşuluyla mı:* ikinci çağrıya 11 koşu gitti (8 ×4, 9 A ×2, 11 B1, 13 B ×2, 24 A ×2); 10'u cevaba ulaştı, 11 B1 gizli kaldı (belirsiz okuma ve hücre bağı). Listelenen her değer kendi koşuluyla ve ayrı cümlede; RL s.74 ve s.77 sayfa görüntüsüyle karşılaştırıldı, yanlış 0. Hiçbir cümle sayfa numarası yazmadı. 8 B2'nin dördüncü cümlesini hakem veto etti.
  - *QM kayıpları:* 4 B1 ve 5 A1, ikisi de hakem süre aşımı; ikisi de ikinci çağrıya girmedi (ilk çağrıdan cevap).
  - *Değişikliğe bağlı olmayan oynama:* 10 A ikisi de düştü (A1: s.74 cümlesi "belgede olmayan bilgi", s.90 cümlesi süre aşımı; A2 bulunamadı); 24 B iki koşuda birleşik alıntıyla gizli. 11 A2 ve 12, 13 birer koşuda açıldı. Hakem süre aşımı 2 → 9: ölçüm bu kez Mac'ten; hakemin ortalama süresi 1,58 → 1,93 sn, 2,5 sn sınırı aynı.
- **İnceleme (code-reviewer, tek tur):** değişikliğin açtığı kural 1 açığı 0 (not yalnız ikinci çağrının kullanıcı mesajına gidiyor; doğrulayıcı ve hakem aynı girdiyle). Ana dalda da açık, notun sıklığını artırabileceği yol: iki değer tek cümlede yer değiştirince hücre bağı denetimi geçiriyor ("S beden için 40,0, M beden için 38,0", kaynak `S: 38,0 | M: 40,0`); koşul varyant sütunu değilse (bölüm başlığı, marka grubu) bağ denetlenmiyor ([açık notlar](../acik-notlar.md)). Notun "sayfa" örneği modelin görmediği bir bilgi ([0072](cevap-modeli.md#karar-0072) geri alındı); bu ölçümde sayfa yazan cümle yok.
- **Karar (görevin kuralı):** QM şartı tutmadı, kod geri alındı; ikinci tur yok.
- **Yeniden açmak için:** kayıplar ikinci çağrıya girmeyen koşularda hakem süre aşımı; değişikliğin payı yok. Aynı notu yeniden ölçmek ya da QM şartını süre aşımından ayırmak ürün sahibinin kararıdır ([02](../02_calisma_kurallari.md), "Kapanan karar").
- Yeniden işleme, yeniden okuma yok; istem dosyası değişmedi.
- **Yeniden ölçüm (ürün sahibinin isteği, 2026-12-10, Mac, dal `v3-ikinci-cagri-olcum` = ana dal + `e03ea3b`, günlük 2906–3015, bulut 0,216 $; kayıt `~/Downloads/va-denetim/v3/olcum-20261210-0074-yeniden/`):** şart yine tutmadı, kod geri alındı (`0d94c9e`). Cevaba ulaşan **63** (≥ 72), QM **22/28** (≥ 27), uyarısız yanlış 0, uydurma 0; hakem geçti / veto / süre aşımı 84 / 8 / **22**, ortalama 2,01 sn. QM kayıpları 3A1, 3A2, 3B2, 4B1, 4B2, 7A1: altısı hakem süre aşımı, hiçbiri ikinci çağrıya girmedi; 6B2 yalnız RL s.169 kurallarını gösterdi (hedef dışı). İkinci çağrıya giden 10 koşunun 8'i cevaba ulaştı (8 ×4, 9A ×2, 24A ×2), 11B iki koşuda gizli; her değer kendi koşuluyla ayrı cümlede, yanlış 0. Aynı kod aynı gün Mac'ten 9 ve 22 süre aşımı verdi: bu düzende QM şartı değişikliği değil hakemin yanıt süresini ölçüyor.
- **Hakem 4 sn ile yeniden ölçüldü, birleşti (ürün sahibinin isteği, 2026-12-10, Mac, dal `v3-ikinci-cagri-4sn` = `b2e01da` + `4cda342` (yama `e03ea3b` ile bayt bayt aynı; `b2e01da`'nın ağacı ana dal `5bd5b5b` ile aynı), günlük 3126–3235, bulut 0,213 $; kayıt `~/Downloads/va-denetim/v3/olcum-20261210-0074-4sn/`):** taban [0075](hakem.md#karar-0075)'in ölçümü (aynı gün, Mac, ana dal, 4 sn: cevaba ulaşan 74, QM 26/28); şart uydurma 0, uyarısız yanlış 0, cevaba ulaşan ≥ 74, QM ≥ 26/28. Sonuç: cevaba ulaşan **75**, QM cevaba ulaşan 26/28 (gösterilen 27/28), uyarısız yanlış 0, uydurma 0; hakem geçti / veto / süre aşımı 105 / 11 / 5, hakem p50 / p95 1,98 / 3,71 sn, ilk doğrulanmış cümle p50 / p95 5,46 / 7,40 sn. İkinci çağrıya giden 10 koşunun 9'u cevaba ulaştı (8A ve 9A tabanda netleştirme soruyordu, 13B netleştirme ve bulunamadıydı); her değer kendi koşuluyla ayrı cümlede, yanlış 0; 11B2 gizli. Tabana göre kayıpların hiçbiri ikinci çağrıya girmedi: 3A1, 15A1, 17A2 hakem süre aşımı (15A1 ayrıca alıntı birebir değil); 6B2 yalnız RL kuralları (hedef dışı); 11A2 ve 14B1 model bulunamadı dedi; 10A iki koşuda model doğru cevabı yazdığı hâlde sonuç sorun kaydı olmadan "bulunamadı" (6i ve önceki yeniden ölçümde de vardı; nedeni incelenmedi, [açık notlar](../acik-notlar.md)). *İnceleme (code-reviewer):* değişikliğin açtığı kural 1 açığı 0 (not doğrulayıcıya ve hakeme gitmiyor). Not koşul olarak "marka grubu, seviye" saydığı için koşulu varyant sütunu olmayan cümlelerin sıklığını artırır; bunların bağı denetlenmez, yalnız hakem korur ([açık notlar](../acik-notlar.md), "Cevap ve doğrulama"). Ölçülen ≈10 ikinci çağrı koşusunda yanlış 0, örnek dar. Notun "sayfa" örneği modelin görmediği bir bilgi (kaynak etiketinde sayfa yok, [0072](cevap-modeli.md#karar-0072)); bilinçli kaldı: cümleye sayfa yazılırsa sayı alıntıda olmadığı için cümle gizlenir, kural 1 yönünde güvenli; değiştirmek istem değişikliği ve yeni ölçüm ister.
