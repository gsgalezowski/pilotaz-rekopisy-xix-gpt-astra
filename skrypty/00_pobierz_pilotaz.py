"""Pobiera ze zrodel transkrypcje wzorcowe 20 stron pilotazu (z --skany takze obrazy; wymaga Pillow) i sprawdza sumy SHA-256."""
import sys, re, json, html, hashlib, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from tb import get; from metryki import czysc
ROOT = Path(__file__).resolve().parents[1]; Z = json.loads((ROOT/'dane/zrodla_pilotazu.json').read_text(encoding='utf8')); G = ROOT/'dane/wzorzec_surowy'; C = ROOT/'dane/korpus'; G.mkdir(parents=True, exist_ok=True)
def wzor(t):                                                           # identyczne czyszczenie jak w 03_przygotuj_korpus.py
    w = [x.strip() for x in czysc(t).split('\n')]
    w = [x for x in w if x and not re.match(r'(?i)^(numer karty|lewa strona|prawa strona|karta nr|\[?pieczęć|bibl\. ?jag)', x)]
    while w and re.fullmatch(r'\d{1,3}\.?', w[0]): w.pop(0)
    return '\n'.join(w)
def polskie(sid):
    o = {}
    for off in range(1, 15):
        s = get('https://europeana.transcribathon.eu/documents/?' + urllib.parse.urlencode({'entity': 'expanded', 'd_type': 'Transcription', 'qe': sid, 'offset': off, 'filter_query': json.dumps({'Languages': 'polish/polski'})})).decode('utf8', 'replace'); s = s[s.find('id="facets-results"'):]; cur = None; n = len(o)
        for m in re.finditer(r'documents/item/(\d+)/|title="([^"]*)"\s*>\s*<span class="font-semibold">\s*Transcription:', s):
            if m[1]: cur = m[1]
            elif cur: o.setdefault(cur, html.unescape(m[2]))
        if len(o) == n: break
    return o
H = {}; zle = 0
for z in Z:
    if z.get('tekst'): t = z['tekst']
    elif z['id'].startswith('ru_'): t = get(z['tekst_url']).decode('utf8', 'replace').strip()
    else: H.setdefault(z['story'], None); H[z['story']] = H[z['story']] or polskie(z['story']); t = H[z['story']].get(z['item'], '')
    b = wzor(t); ok = hashlib.sha256(b.encode()).hexdigest() == z['sha256_tekst']; zle += not ok; (G/(z['id'] + '.txt')).write_text(b, encoding='utf8'); print(z['id'], 'OK' if ok else 'INNY TEKST NIZ W BADANIU (zrodlo moglo sie zmienic)', flush=True)
    if '--skany' in sys.argv:
        from PIL import Image; import io; C.mkdir(parents=True, exist_ok=True); Image.open(io.BytesIO(get(z['obraz_url']))).convert('RGB').save(C/(z['id'] + '.jpg'), quality=95)
print('Niezgodnych tekstow:', zle)
