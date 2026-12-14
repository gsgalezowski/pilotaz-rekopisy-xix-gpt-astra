"""Rosyjskie rekopisy: Otczoty gubernatorow jenisejskich (FromThePage SFU), publiczne IIIF + eksport 'verbatim'.
Losowanie z ustalonym ziarnem: do 3 stron tekstu ciaglego z kazdego raportu 1823-1900."""
import sys, re, json, random, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tb import get
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT/'dane/surowe/ru'; OUT.mkdir(parents=True, exist_ok=True)
H = 'https://fromthepage.sfu-kras.ru'; rnd = random.Random(20261214); rows = []
for m in json.load(open(ROOT/'dokumentacja/sfu.json', encoding='utf8'))['manifests']:
    y = re.search(r'1[89]\d\d', m['label']); wid = re.search(r'/iiif/(\d+)/', m['@id'])[1]
    if not y or int(y[0]) > 1900 or m['service']['pctTranscribed'] < 90: continue
    try: cv = json.loads(get(m['@id']))['sequences'][0]['canvases']
    except Exception as e: print('manifest', wid, e); continue
    idx = list(range(len(cv))); rnd.shuffle(idx); ok = 0; proby = 0
    for i in idx:
        if ok == 3 or proby == 25: break
        proby += 1; c = cv[i]; pid = c['@id'].rsplit('/', 1)[1]
        t = get(f'{H}/iiif/{wid}/export/{pid}/plaintext/verbatim').decode('utf8', 'replace').strip()
        lit = len(re.findall(r'[А-Яа-яѢѣІіѲѳѴѵ]', t)); cyf = len(re.findall(r'\d', t))
        if not 350 <= lit <= 2200 or cyf > 0.12*lit or re.search(r'excel|exel|word|таблица выполн|неразборчив', t, re.I) or not re.search('[ѣі]', t): continue
        img = get(f'{H}/image-service/{pid}/full/full/0/default.jpg')
        if img[:2] != b'\xff\xd8': continue
        rid = f'ru_{y[0]}_{wid}_{pid}'; (OUT/(rid+'.jpg')).write_bytes(img); (OUT/(rid+'.txt')).write_text(t, encoding='utf8')
        rows.append(dict(id=rid, jezyk='ru', zbior=f'raport_{y[0]}_{wid}', rok=int(y[0]), strona=c['label'], page_id=pid, status=c['service']['pageStatus'],
            zrodlo=f'{H}/display/display_page?page_id={pid}', obraz_url=f'{H}/image-service/{pid}/full/full/0/default.jpg', tekst=t, sha256=hashlib.sha256(img).hexdigest())); ok += 1
    print(y[0], wid, len(cv), 'wybrane', ok, 'sprawdzone', proby, flush=True)
(OUT/'manifest.jsonl').write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows), encoding='utf8'); print('razem', len(rows))
