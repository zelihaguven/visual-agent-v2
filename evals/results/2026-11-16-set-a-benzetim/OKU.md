# Set A benzetimi ölçüm kaydı (karar 0010)

- `hat.py` uygulamanın belge işleme hattını çağırır. Karar 0011'den sonra uygulamanın hattı
  değişti: eski hattı ("mevcut hat" adayı) ölçmek için `c79e4ce` kullanılmalı. Bugünkü kodla
  çalıştırılırsa yeni hattı ölçer.
- Dört ölçüm betiği (`hat.py`, `paddle_calistir.py`, `tesseract.py`, `puanla.py`) ve set A'nın
  kendisi 2026-12-04'te silindi (kararlar 0043); git geçmişinde durur. `paddle/` kayıtlarını
  `tests/test_page_reader.py` okur.
- Set A'ya yeniden okuyucu çalıştırılmaz; yeni tasarım yeni tohumla üretilen set B ile ölçülür.
