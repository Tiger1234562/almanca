# Deutsch – Almanca öğren

Duolingo/Busuu tarzı dersler ve Anki tarzı kartlarla Almanca çalışma uygulaması. İnternetsiz çalışır (PWA).

- Aç: https://tiger1234562.github.io/almanca/
- Telefonda ana ekrana ekle (iPhone: Safari → Paylaş → Ana Ekrana Ekle · Android: Chrome menüsü → Uygulamayı yükle).
- Cihazlar arası senkron: Ayarlar → GitHub Gist senkronu (sadece `gist` izinli token).

Tek dosyalık uygulama: `index.html`. `sw.js` çevrimdışı önbellek, `manifest.webmanifest` kurulum bilgisi.

## Test

`python3 tests/kontrol.py` (Playwright ister): bütün kelimelerin soruları, Gist eşitlemesi, internetsiz açılış, yanlış şıkların gerçekten yanlış olması. `index.html` değişince `sw.js` içindeki `V`, dosyanın sha1 özetinin ilk 10 hanesi olmalı; test bunu da denetler.

`tests/webkit.py` uygulamayı iPhone’un motorunda (WebKit) dener; GitHub her yüklemede çalıştırır. Yerelde `MOTOR=chromium python3 tests/webkit.py`, daha uzun tarama için `TUR=12`.

## Kart zamanlaması

Kartlar FSRS-6 ile gelir. Her tekrar kartın geçmişine yazılır; 400 tekrardan sonra uygulama kendi içinde (internetsiz) unutma hızını öğrenir ve genel ayardan daha iyi tahmin ediyorsa onu kullanır. `pip install fsrs && python3 tests/zamanlayici.py` hesapları resmî py-fsrs ile karşılaştırır ve öğrenmeyi sanal öğrencilerle dener.
