# Kararlar

Bugüne kadar alınmış kararlar konusuna göre ayrı dosyalarda. Bir görevde yalnız dokunduğun konunun dosyasını oku; hepsini okuma.

| Dosya | Konu | Numaralı kararlar |
|---|---|---|
| [arama.md](arama.md) | Arama | 0071 |
| [parcalama-ve-donusturme.md](parcalama-ve-donusturme.md) | Parçalama ve dönüştürme | 0029, 0048, 0050, 0064, 0066 |
| [okuma-ocr.md](okuma-ocr.md) | Okuma ve OCR | 0005, 0006, 0007, 0010, 0011, 0012, 0013, 0015, 0018, 0024, 0025, 0028, 0030, 0034, 0035, 0047, 0049 |
| [cevap-modeli.md](cevap-modeli.md) | Cevap modeli ve istem | 0002, 0016, 0055, 0072 |
| [dogrulama.md](dogrulama.md) | Doğrulama | 0021, 0032, 0041, 0045, 0046, 0052, 0054, 0056, 0063, 0068, 0069, 0073 |
| [dogrulama-niteleyici.md](dogrulama-niteleyici.md) | Doğrulama: niteleyici denetimi | 0019, 0076 |
| [hakem.md](hakem.md) | Hakem | 0057, 0058, 0059, 0060, 0061, 0075 |
| [netlestirme-ve-sohbet.md](netlestirme-ve-sohbet.md) | Netleştirme ve sohbet | 0020, 0070, 0074 |
| [altyapi.md](altyapi.md) | Altyapı | 0001, 0003, 0004, 0017, 0036 |
| [arayuz.md](arayuz.md) | Arayüz | (numaralı karar yok) |
| [ses.md](ses.md) | Ses | 0023 |
| [olcum.md](olcum.md) | Ölçüm | 0008, 0009, 0014, 0022, 0026, 0027, 0039, 0043, 0051, 0062, 0065 |
| [surec-ve-turlar.md](surec-ve-turlar.md) | Süreç ve turlar | 0031, 0033, 0037, 0038, 0040, 0042, 0044, 0053 |

- Numaralı kararın çapası her dosyada `karar-NNNN`: `grep -rn 'id="karar-0042"' docs/kararlar`.
- Yerini başka bir kararın aldığı kayıtların eski metni [../_archive/kararlar-eski.md](../_archive/kararlar-eski.md)'de; yerinde tek satır durur. "Geri alındı", "yapılmayacak", "elendi", "reddedildi" kararları canlı dosyada kalır.
- Durum burada tutulmaz: [../00_durum.md](../00_durum.md).

**Bir şeyi önermeden önce kapanmış mı diye ara:**

```
grep -rniE "yapılmayacak|geri alındı|geri çekildi|elendi|çıkarıldı|reddedildi|kapandı|denenmez|kullanılmıyor|eklenmedi|kaldırıldı" docs/kararlar docs/_archive docs/acik-notlar.md
```

Konuya daraltmak için komutun sonuna `| grep -iF '<sözcük>' | cut -c1-240` ekle (ör. `'reranker'`, `'"$"'`).

**Kural:** Burada "çıkarıldı", "eklenmedi" ya da "reddedildi" yazan bir şeyi yeniden önermek
için yeni bir kanıt gerekir: yeni ölçüm, yeni belge türü ya da değişen gereksinim.
"Eklemeye değer olabilir" yeterli değil.

**Kaynaklar ve okuma notları**

- `#abc1234`: bu repodaki commit. `PR #n`: bu repodaki birleşmiş PR.
- **Eski pilot:** `visual_agent` reposu (bu bilgisayarda `Desktop/visual_agent`). Yollar o
  reponun içinden; ölçüm dosyaları `Pilot/eval/bench/` altında. Eski pilot kodu bu repoya
  taşınmadı (bir kopyası `v1/` altında duruyordu, hiçbir yerden kullanılmıyordu; 2026-12-04'te
  silindi, [0042](surec-ve-turlar.md#karar-0042); git geçmişinde durur). Oradaki ölçümler başka bir hatta, başka bir belge setiyle alındı; burada
  yalnız kararın gerekçesi olarak geçerli, bugünkü hattın sonucu değil.
- Eski pilotun 36 soruluk arama ölçümlerinde 5–8 puanın altındaki farklar gürültüdür
  (`Pilot/eval/bench/README.md`). 160 soruluk ölçümler onaylanmamış bir setten ve aşırı
  uyum uyarısı taşır (`b4/ozet_dondurulan_aday_2026-11-03.md`).
- **Neden bilinmiyor:** gerekçesi hiçbir yerde yazılmamış karar. Tahmin edilmedi.
- PR açıklamaları bu bilgisayardan okunamadı (`gh` yok, repo özel). Gerekçeler commit
  mesajlarından ve belgelerden alındı.
