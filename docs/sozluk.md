# visual-agent-v2 sözlüğü

Belgelerde ve raporlarda geçen proje terimlerinin tek anlamı. Yalnız terim tanımı tutar; karar `docs/kararlar/` altında, durum [00_durum.md](00_durum.md)'de.

## Ölçüm dili

**Taban**:
Bir karşılaştırmanın "önce" ölçümü: değişiklikten önce alınmış, sonraki ölçümün ona göre okunduğu sonuç.
_Kaçınılacak_: referans, baseline

**Taban 7**, **Taban 11**:
Üretilmiş iki cevap soru setinin özel adı. Ad, **taban** anlamını taşımaz; bu setlerin de ayrıca bir **tabanı** olur.
_Kaçınılacak_: "taban" sözcüğünü tek başına bu setler için kullanmak

**Gösterilen yanlış**:
Kullanıcıya gösterilmiş ve kaynağına göre yanlış olan değer ya da cümle.
_Kaçınılacak_: yanlış gösterilen

**Canlıda doğrulanmış yanlış**:
Uygulamada, ölçüm seti dışında görülmüş ve kaynağıyla elle karşılaştırılıp yanlışlığı kesinleşmiş **gösterilen yanlış**.

**Tablo kırpıntısı**, **Kırpıntı adayı**, **Satır yazısı**:
Yalnız "OCR değeri belirsiz" ile gizlenen cümlenin yerine gösterilen kaynak tablo görüntüsü; değeri kullanıcı okur, **gösterilen** sayılmaz. Aday: koşulu tutan, hakem kararı bekleyen gizli cümle. Satır yazısı: kırpıntının yanında, satırı tanıtan sayısız hücreler ([0067](kararlar/hakem.md#karar-0067)).

**Doğru gösterilen**:
Kullanıcıya gösterilmiş ve kaynağına göre doğru olan cevap; bir sorunun sonucu olarak sayılır.
