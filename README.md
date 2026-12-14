# Hafız Dünyası – ses deposu

Hafız Dünyası uygulamasının internetten dinlenen/indirilen ayet sesleri.
Düzen: `ses/<okuyucu>/<SSS>/<SSSAAA>.mp3` (SSS = sûre no, AAA = ayet no, 3 hane). `liste.json` dosya adlarını ve boyutlarını tutar.

## Okuyucular
`okuyucular.json` okuyucu listesini tutar; uygulama listeyi buradan okur. Yeni okuyucu: `python araclar/okuyucu_ekle.py <kimlik> "<Ad>" <zip-ya-da-klasör>`.
Elif-Ba sesleri: `ses/elifba/` (Türkçe erkek sesiyle üretilmiştir; hoca kaydıyla aynı adla değiştirilebilir).
