"""Elif-Ba seslerini Türkçe erkek sesiyle (Piper/Fahrettin, sherpa-onnx) üretir: araclar/elifba_tts.tsv -> ses/elifba/<id>.mp3.
Aynı adlı dosya varsa (örn. hocanın kaydı) ÜZERİNE YAZILMAZ."""
import os, subprocess, sys, wave
import numpy as np
import sherpa_onnx

import traceback

def ana():
    D = sys.argv[1]
    cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=[os.path.join(D, f) for f in os.listdir(D) if f.endswith('.onnx')][0],
                tokens=os.path.join(D, 'tokens.txt'),
                data_dir=os.path.join(D, 'espeak-ng-data'),
            ),
            num_threads=2,
        )
    )
    tts = sherpa_onnx.OfflineTts(cfg)
    os.makedirs('ses/elifba', exist_ok=True)
    hiz = float(os.environ.get('HIZ', '0.85'))
    n = 0
    print('::notice::model dizini: ' + ', '.join(sorted(os.listdir(D))) + ' | tts.sr=' + str(tts.sample_rate))
    try:
        print('::notice::surum=' + str(getattr(sherpa_onnx, '__version__', '?')) + ' espeak=' + ', '.join(sorted(os.listdir(os.path.join(D, 'espeak-ng-data')))[:25]))
    except Exception as e:
        print('::notice::espeak listesi alinamadi ' + repr(e))
    for t in ['Elif', 'merhaba', 'Merhaba dünya.', 'be', 'a b c']:
        for h in (1.0, 0.85):
            g = tts.generate(t, sid=0, speed=h)
            print(f'::notice::deneme {t!r} hiz={h} ornek={len(g.samples)}')
    for satir in open(os.environ.get('TSV','araclar/elifba_tts.tsv'), encoding='utf-8'):
        id_, metin = satir.rstrip('\n').split('\t')
        hedef = f'ses/elifba/{id_}.mp3'
        if os.path.exists(hedef) and not os.environ.get('ZORLA'):
            continue
        a = tts.generate(metin + ('' if os.environ.get('TSV') else '.'), sid=0, speed=hiz)
        sr = int(getattr(a, 'sample_rate', 0) or tts.sample_rate or 22050)
        x = np.array(a.samples, dtype=np.float32)
        if n == 0:
            print(f'::notice::ilk ses: metin={metin!r} ornek={len(x)} sr={sr} genlik={float(abs(x).max()) if len(x) else 0}')
        if len(x) < 2000:
            raise RuntimeError(f'bos ses: {id_} {metin!r} ornek={len(x)}')
        # başa/sona kısa sessizlik
        x = np.concatenate([np.zeros(int(0.08 * sr), np.float32), x, np.zeros(int(0.15 * sr), np.float32)])
        pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
        wav = f'/tmp/{id_}.wav'
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-b:a', '48k', hedef], check=True)
        os.remove(wav)
        n += 1
    print('üretilen:', n)


try:
    ana()
except Exception:
    m = traceback.format_exc().strip().splitlines()
    print('::error::' + ' | '.join(m[-4:]).replace('\n', ' '))
    sys.exit(1)
