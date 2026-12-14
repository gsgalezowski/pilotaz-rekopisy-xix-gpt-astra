"""Wybor probek (ziarno stale), czyszczenie wzorca z uwag wolontariuszy, usuniecie metadanych obrazow, wariant z maska."""
import json, random, re, hashlib
from pathlib import Path
from PIL import Image, ImageDraw
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent)); from metryki import czysc
ROOT = Path(__file__).resolve().parents[1]; S = ROOT/'dane/surowe'; C = ROOT/'dane/korpus'; G = ROOT/'dane/wzorzec_surowy'; M = ROOT/'dane/kontrola_maska'
for d in (C, G, M): d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.iterdir()]
R = random.Random(20261214); czytaj = lambda p: [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
WYKLUCZ = set(json.loads((ROOT/'dokumentacja/wykluczone.json').read_text(encoding='utf8'))) if (ROOT/'dokumentacja/wykluczone.json').exists() else set()
def wzor(t):
    w = [x.strip() for x in czysc(t).split('\n')]
    w = [x for x in w if x and not re.match(r'(?i)^(numer karty|lewa strona|prawa strona|karta nr|\[?pieczęć|bibl\. ?jag)', x)]
    while w and re.fullmatch(r'\d{1,3}\.?', w[0]): w.pop(0)          # wspolczesna foliacja
    return '\n'.join(w)
PL = [r for r in czytaj(S/'pl/manifest.jsonl') if len(re.sub(r'\s', '', wzor(r['tekst']))) >= 300 and r['id'] not in WYKLUCZ]
PL.append(dict(id='pl_tarnowski_ws1', jezyk='pl', zbior='tarnowski', status='Wikizrodla: uwierzytelniona (2 osoby)', zrodlo='https://pl.wikisource.org/wiki/Strona:Władysław_Tarnowski_-_Widzenie,_1869.jpg', tekst=(S/'pl/pl_tarnowski_ws1.txt').read_text(encoding='utf8')))
RU = [r for r in czytaj(S/'ru/manifest.jsonl') if r['id'] not in WYKLUCZ]
g = {}
for r in PL: g.setdefault(r['zbior'], []).append(r)
def typ(im):
    h = im.convert('L').resize((200, 280)).histogram(); s = im.convert('HSV').split()[1].resize((50, 70)).histogram(); n = sum(h)
    return 'kopia czarno-biala' if sum(s[30:]) < .02 * sum(s) and (sum(h[:70]) + sum(h[190:])) / n > .8 else 'kolor/szary'
test, pilot = [], []
for z, v in sorted(g.items()): R.shuffle(v); test += v[:13]; pilot += v[13:16] if z == 'zaleski' else []
g = {}
for r in RU: g.setdefault(r['zbior'], []).append(r)
kol = sorted(g); R.shuffle(kol)
for z in kol: R.shuffle(g[z])
test += [g[z][0] for z in kol[:40]]; pilot += [g[z][1] for z in kol[:3] if len(g[z]) > 1]
pod = set()
for j in ('pl', 'ru'):                                                 # podproba kontroli: 10 stron/jezyk, najpierw rozne rece
    X = [r for r in test if r['jezyk'] == j]; R.shuffle(X); ile = {}
    X.sort(key=lambda r: ile.setdefault(r['zbior'], []).append(r) or len(ile[r['zbior']])); pod |= {r['id'] for r in X[:10]}
o = []
for nr, r in enumerate(test + pilot):
    im = Image.open(S/r['jezyk']/(r['id'] + '.jpg')).convert('RGB'); im.save(C/(r['id'] + '.jpg'), quality=95)   # bez EXIF
    (G/(r['id'] + '.txt')).write_text(wzor(r['tekst']), encoding='utf8'); k = {x: r[x] for x in ('id', 'jezyk', 'zbior', 'zrodlo', 'status') if x in r}
    k.update(rok=r.get('rok'), podzial='test' if nr < len(test) else 'pilot', podproba=r['id'] in pod, obraz=f"dane/korpus/{r['id']}.jpg", wzorzec=f"dane/wzorzec_surowy/{r['id']}.txt", typ_skanu=typ(im), szer=im.width, wys=im.height, sha256=hashlib.sha256((C/(r['id'] + '.jpg')).read_bytes()).hexdigest())
    if k['podproba']:
        d = ImageDraw.Draw(im); d.rectangle([0, int(im.height * .35), im.width, int(im.height * .62)], fill=(245, 245, 245)); im.save(M/(r['id'] + '.jpg'), quality=95); k['obraz_maska'] = f"dane/kontrola_maska/{r['id']}.jpg"
    o.append(k)
(ROOT/'dane/korpus.jsonl').write_text('\n'.join(json.dumps(k, ensure_ascii=False) for k in o), encoding='utf8')
for j in ('pl', 'ru'): X = [k for k in o if k['jezyk'] == j and k['podzial'] == 'test']; print(j, 'test', len(X), 'zbiorow', len({k['zbior'] for k in X}), 'podproba', sum(k['podproba'] for k in X), 'pilot', sum(k['jezyk'] == j and k['podzial'] == 'pilot' for k in o), 'lat', sorted({k['rok'] for k in X if k['rok']})[:1], sorted({k['rok'] for k in X if k['rok']})[-1:])
