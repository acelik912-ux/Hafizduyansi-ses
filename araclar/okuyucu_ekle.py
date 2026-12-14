"""Yeni okuyucu ekler.
Kullanım: python araclar/okuyucu_ekle.py <kimlik> "<Görünen ad>" <zip ya da klasör>
Kaynak içinde SSSAAA.mp3 adlı dosyalar (sûre 3 hane + ayet 3 hane, örn. 002255.mp3) aranır; ses/<kimlik>/SSS/SSSAAA.mp3 olarak yerleştirilir
ve okuyucular.json'a eklenir. Uygulama listeyi internetten okur, kullanıcılar Ayarlar → Ayet sesi'nde seçer."""
import json, os, re, shutil, sys, zipfile

kimlik, ad, kaynak = sys.argv[1], sys.argv[2], sys.argv[3]
assert re.fullmatch(r'[a-z0-9_]+', kimlik), 'kimlik küçük harf/rakam/_ olmalı'
hedef = f'ses/{kimlik}'
n = 0
def yaz(adi, veri_ac):
    global n
    m = re.search(r'(\d{3})(\d{3})\.mp3$', adi, re.I)
    if not m:
        return
    d = f'{hedef}/{m[1]}'
    os.makedirs(d, exist_ok=True)
    with open(f'{d}/{m[1]}{m[2]}.mp3', 'wb') as f:
        f.write(veri_ac())
    n += 1
if zipfile.is_zipfile(kaynak):
    z = zipfile.ZipFile(kaynak)
    for i in z.namelist():
        yaz(i, lambda i=i: z.read(i))
else:
    for k, _, fs in os.walk(kaynak):
        for f in fs:
            p = os.path.join(k, f)
            yaz(f, lambda p=p: open(p, 'rb').read())
print('yerleştirilen:', n)
l = json.load(open('okuyucular.json', encoding='utf-8'))
l = [e for e in l if e['id'] != kimlik] + [{'id': kimlik, 'ad': ad, 'klasor': hedef}]
json.dump(l, open('okuyucular.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
