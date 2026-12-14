"""Pobiera polskie rękopisy XIX w. z publicznych stron Europeana Transcribathon (PDM 1.0).
Transkrypcja: publiczne wyniki wyszukiwania; skan: publiczny serwer IIIF PCSS. Wolne tempo, wznawialne."""
import sys, re, json, html, urllib.parse, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tb import get
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT/'dane/surowe/pl'; OUT.mkdir(parents=True, exist_ok=True)
STORIES = {'151938':'zaleski','152031':'libelt','152045':'kulikowska','151946':'dzieduszycki','152068':'zmichowska',
           '152307':'dzieduszycka','152087':'modrzejewska','152123':'recepty1806','152303':'smoluchowska'}
rows = []
def karty(sid, off, status=None):
    """Zwraca (item, obraz, tekst). UWAGA: w HTML obraz stoi PRZED naglowkiem karty, wiec kluczem laczenia jest numer item, nie <h4>."""
    f = {'Languages': 'polish/polski'}
    if status: f['CompletionStatusName'] = f'"{status}"'
    s = get('https://europeana.transcribathon.eu/documents/?' + urllib.parse.urlencode({'entity':'expanded','d_type':'Transcription','qe':sid,'offset':off,'filter_query':json.dumps(f)})).decode('utf8', 'replace')
    s = s[s.find('id="facets-results"'):]; img, txt, cur = {}, {}, None
    for m in re.finditer(r'(https://iiif[^"]+?IIIF=[^"]+?\.(?:tif|jpg|jp2|png))/|documents/item/(\d+)/|title="([^"]*)"\s*>\s*<span class="font-semibold">\s*Transcription:', s):
        if m[2]: cur = m[2]
        elif cur and m[1]: img.setdefault(cur, m[1])
        elif cur and m[3] is not None: txt.setdefault(cur, html.unescape(m[3]))
    return [(i, img[i], txt[i]) for i in txt if i in img]
for sid, slug in STORIES.items():
    st = {}
    for status in ('Completed', 'Review'):
        for off in range(1, 8):
            k = karty(sid, off, status)
            if not k or k[0][0] in st: break
            st.update({i: status for i, _, _ in k})
    seen = set()
    for off in range(1, 15):
        k = [x for x in karty(sid, off) if x[0] not in seen]
        if not k: break
        for i, im, t in k:
            seen.add(i); rows.append(dict(id=f'pl_{slug}_{i}', jezyk='pl', zbior=slug, story=sid, item=i, zrodlo=f'https://europeana.transcribathon.eu/documents/item/{i}/', obraz_url=im+'/full/full/0/default.jpg', tekst=t, status=st.get(i, 'Edit')))
    print(slug, len(seen), 'zweryfikowane:', len(st), flush=True)
for r in rows:
    f = OUT/(r['id']+'.jpg')
    if not f.exists():
        b = get(r['obraz_url'])
        if b[:2] == b'\xff\xd8': f.write_bytes(b)
        else: print('BRAK OBRAZU', r['id'], r['obraz_url'])
    if f.exists(): r['sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    (OUT/(r['id']+'.txt')).write_text(r['tekst'], encoding='utf8')
(OUT/'manifest.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows), encoding='utf8')
print('razem', len(rows))
