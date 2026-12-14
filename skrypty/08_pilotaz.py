"""Pilotaz: GPT-6.3 Astra kontra poprzednik (gpt-6-astra) na tych samych 20 stronach. Opis: PILOTAZ.md
  proba   - 4 sesje techniczne na stronach spoza testu + prognoza zuzycia
  start   - 56 sesji, po 3 naraz, modele na przemian; wznawialne
  audyt   - slepe porownanie dwoch modeli (do 5 roznic ze strony) -> audyt/audyt_pilotaz.html
  ocen    - wynik; uzyc PO audycie (audyt/decyzje_pilotaz.json)"""
import sys, json, random, itertools, shutil, subprocess, importlib, difflib, statistics as S
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); from metryki import *
U = importlib.import_module('04_uruchom'); AUD = importlib.import_module('06_audyt')
ROOT = Path(__file__).resolve().parents[1]; W = ROOT/'wyniki/pilotaz'; AU = ROOT/'audyt'; PLAN = ROOT/'dane/pilotaz.json'
NOWY, STARY, WYS, ZIARNO = 'gpt-6.3-astra', 'gpt-6-astra', 'high', 20261214
MODELE = (NOWY, STARY); JEZ = {'pl': 'polski', 'ru': 'rosyjski'}
K = {k['id']: k for k in map(json.loads, (ROOT/'dane/korpus.jsonl').read_text(encoding='utf8').splitlines())}
def losuj():
    """Wykonane raz, przed badaniem. Kryteria: krotszy bok >= 1000 px, 400-3000 znakow wzorca. 10 stron/jezyk, najpierw kazda reka/dokument po jednej."""
    if PLAN.exists(): sys.exit('Plan juz istnieje - nie losuje ponownie.')
    R = random.Random(ZIARNO); plan = {'test': [], 'kontrola': [], 'proba': []}; dl = lambda k: len((ROOT/k['wzorzec']).read_text(encoding='utf8'))
    for j in JEZ:
        ok = sorted((k for k in K.values() if k['jezyk'] == j and min(k['szer'], k['wys']) >= 1000 and 400 <= dl(k) <= 3000), key=lambda k: k['id']); R.shuffle(ok); ile = Counter(); r = {}
        for k in ok:
            if k['podzial'] == 'test': r[k['id']] = ile[k['zbior']]; ile[k['zbior']] += 1
        t = sorted(r, key=r.get)[:10]; plan['test'] += t; plan['kontrola'] += t[:2]; plan['proba'].append(next(k['id'] for k in ok if k['podzial'] == 'pilot'))
    PLAN.write_text(json.dumps(plan, indent=1), encoding='utf8'); print(json.dumps(plan, indent=1))
def zadania(co):
    P = json.loads(PLAN.read_text(encoding='utf8'))
    if co == 'proba': return [(i, 'proba', m) for i in P['proba'] for m in MODELE]
    o = [(i, w, m) for w, ids in (('glowny', P['test']), ('powtorka2', P['kontrola']), ('pamiec', P['kontrola'])) for i in ids for m in MODELE]
    random.Random(ZIARNO).shuffle(o); return o
def plik(i, w, m): return W/m/w/(i + '.json')
def uruchom(co):
    Z = zadania(co); do = [z for z in Z if not plik(*z).exists()]
    if '--suche' in sys.argv: print(len(Z), 'sesji, do wykonania', len(do)); return
    codex = shutil.which('codex') or sys.exit('Brak codex w PATH'); wersja = subprocess.run([codex, '--version'], capture_output=True, text=True).stdout.strip(); stop = []
    def jedna(z):
        if stop: return
        i, w, m = z; c = plik(*z); c.parent.mkdir(parents=True, exist_ok=True)
        try: r = U.sesja(K[i], w, m, WYS, c, codex, wersja)
        except U.Stop as e: stop.append(str(e)); return
        print(m, w, i, f"{r['czas_s']} s", r['uzycie'] and r['uzycie']['output_tokens'], 'BLAD' if r['blad_techniczny'] else '', 'NARZEDZIA!' if r['uzyte_narzedzia'] else '', flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(jedna, do))
    if stop: sys.exit(f'ZATRZYMANO: {stop[0]}\nZostalo {sum(not plik(*z).exists() for z in Z)} sesji. Wznow tym samym poleceniem.')
    if co == 'proba':
        w = [json.loads(plik(*z).read_text(encoding='utf8')) for z in Z]
        if any(x['blad_techniczny'] or not x['transkrypcja'] or x['uzyte_narzedzia'] for x in w): sys.exit('Proba NIEUDANA - sprawdz pliki w wyniki/pilotaz/*/proba.')
        print(f"Proba OK. Prognoza calosci (56 sesji): wejscie ok. {56*S.mean(x['uzycie']['input_tokens'] for x in w)/1e3:.0f} tys., wyjscie ok. {56*S.mean(x['uzycie']['output_tokens'] for x in w)/1e3:.0f} tys. tokenow, czas ok. {56/3*S.mean(x['czas_s'] for x in w)/60:.0f} min.")
def wynik(i, w, m):
    f = plik(i, w, m)
    if not f.exists(): sys.exit(f'Brak {f.relative_to(ROOT)} - najpierw dokoncz `start`.')
    x = json.loads(f.read_text(encoding='utf8')); return None if x['blad_techniczny'] or x['uzyte_narzedzia'] else x['transkrypcja']
def pary():
    o = []
    for i in json.loads(PLAN.read_text(encoding='utf8'))['test']:
        a, b = (wynik(i, 'glowny', m) for m in MODELE)
        if a is None or b is None: print('wykluczono strone (blad techniczny lub narzedzie):', i)
        else: o.append((i, a, b))
    return o
def audyt():
    AU.mkdir(exist_ok=True); cel = AU/'klucz_pilotaz.json'
    if cel.exists(): sys.exit('Audyt juz utworzony.')
    R = random.Random(ZIARNO); poz, klucz, dlugie = [], {}, 0
    for i, a, b in pary():
        s = [(n, x) for n, x in enumerate(AUD.segmenty(a, b)) if x[0] != 'equal']; kr = [z for z in s if max(len(z[1][1].split()), len(z[1][2].split())) <= 8]; dlugie += len(s) - len(kr)
        for n, (_, x, y, l, p, gdzie) in sorted(R.sample(kr, min(5, len(kr)))):
            z = R.random() < .5; klucz[f'{i}#{n}'] = [STARY, NOWY] if z else [NOWY, STARY]; poz.append(dict(k=f'{i}#{n}', img='../' + K[i]['obraz'], l=l, p=p, w=[y, x] if z else [x, y], y=gdzie))
    cel.write_text(json.dumps(klucz), encoding='utf8'); (AU/'audyt_pilotaz.html').write_text(AUD.SZABLON.replace('__NR__', 'pilotaz').replace('__DANE__', json.dumps(poz, ensure_ascii=False).replace('</', '<\\/')), encoding='utf8')
    print(len(poz), 'porownan -> audyt/audyt_pilotaz.html | pominiete fragmenty dluzsze niz 8 slow:', dlugie)
def permutacja(d):
    """Dokladny dwustronny test zmiany znakow po rekach/dokumentach."""
    o = abs(sum(d)); return S.mean(abs(sum(s * x for s, x in zip(z, d))) >= o - 1e-12 for z in itertools.product((1, -1), repeat=len(d)))
def ocena():
    L = []; pisz = lambda s='': (print(s), L.append(s)); pr = lambda x: f'{100*x:.1f}%'.replace('.', ','); T, p = {}, {}
    f = AU/'decyzje_pilotaz.json'; D = json.loads(f.read_text(encoding='utf8'))['decyzje'] if f.exists() else None; KL = json.loads((AU/'klucz_pilotaz.json').read_text(encoding='utf8')) if D is not None else {}
    if D is None and '--bez-audytu' not in sys.argv: sys.exit('Brak audyt/decyzje_pilotaz.json. Najpierw audyt (oceniajacy nie powinien znac wyniku).')
    for i, a, b in pary():
        j = K[i]['jezyk']; r = (ROOT/K[i]['wzorzec']).read_text(encoding='utf8'); x, y = ocen(r, a, j), ocen(r, b, j)
        T.setdefault(j, []).append({'id': i, 'zbior': K[i]['zbior'], **x, **{'s_' + k: v for k, v in y.items()}})
    def rece(X):
        g = {}
        for x in X: g.setdefault(x['zbior'], []).append(x)
        return [stosunek(v, 'cer_glowny_e', 'cer_glowny_n') - stosunek(v, 's_cer_glowny_e', 'cer_glowny_n') for v in g.values()]
    for j, X in T.items(): p[j] = permutacja(rece(X))
    q = sorted(p, key=p.get); holm, m = {}, 0
    for n, j in enumerate(q): m = max(m, min(1, p[j] * (len(q) - n))); holm[j] = m
    pisz('# Wyniki pilotażu\n\nCER: odsetek znaków niezgodnych z transkrypcją.')
    for j, X in T.items():
        a, b = makro(X, 'cer_glowny_e', 'cer_glowny_n'), makro(X, 's_cer_glowny_e', 'cer_glowny_n'); lo, hi = bootstrap(X, 'cer_glowny_e', 'cer_glowny_n', minus='s_cer_glowny_e'); sp = 1 - a / max(b, 1e-9); d = rece(X)
        w = 'duża różnica na korzyść nowego modelu' if sp >= .3 and holm[j] < .05 else 'duża różnica na korzyść starszego modelu' if b <= .7 * a and holm[j] < .05 else 'różnica wykryta, ale poniżej progu dużej różnicy' if holm[j] < .05 else 'nierozstrzygnięte'
        pisz(f'\n## {JEZ[j]}: {len(X)} stron, {len(d)} autorów lub dokumentów\n\n| Miara | {NOWY} | {STARY} |\n|---|---|---|\n| CER główny | {pr(a)} | {pr(b)} |')
        for n, e in (('WER (niezgodne słowa)', 'wer_glowny'), ('CER ścisły', 'cer_scisly')): pisz(f"| {n} | {pr(makro(X, e+'_e', e+'_n'))} | {pr(makro(X, 's_'+e+'_e', e+'_n'))} |")
        for n, e, m_ in (('Modernizacja dawnych form', 'modernizacje', 'historyczne_slowa'), ('Zachowane liczby', 'liczby_ok', 'liczby_n')): pisz(f"| {n} (n={sum(x[m_] for x in X)}) | {pr(stosunek(X, e, m_))} | {pr(stosunek(X, 's_'+e, m_))} |")
        pisz(f'\nRóżnica CER: {100*(a-b):+.1f} p.p. (95% CI od {100*lo:+.1f} do {100*hi:+.1f}), względnie {-100*sp:+.0f}%. p = {p[j]:.3f}, po korekcie Holma {holm[j]:.3f}. Nowy model lepszy w {sum(x < 0 for x in d)} z {len(d)} przypadków.\n\nWynik według przyjętego progu: {w}.')
        if D is not None:
            c = Counter(); g = {}
            for s, kto in KL.items():
                i = s.split('#')[0]
                if K[i]['jezyk'] != j: continue
                v = D.get(s, {}).get('wybor', 'brak decyzji'); v = kto[int(v) - 1] if v in ('1', '2') else v; c[v] += 1; g.setdefault(K[i]['zbior'], []).append((v == NOWY) - (v == STARY))
            pisz(f"\nSlepe porownanie: racje mial {NOWY} {c[NOWY]} razy, {STARY} {c[STARY]} razy; oba dopuszczalne {c['oba']}, zaden {c['inne']}, nieczytelne {c['nieczytelne']}, brak decyzji {c['brak decyzji']}. p={permutacja([S.mean(v) for v in g.values()]) if g else 1:.3f} (po rekach/dokumentach).")
    P = json.loads(PLAN.read_text(encoding='utf8'))['kontrola']; n = lambda t: poziom(t, 'glowny').split(); pisz('\n## Kontrole\n')
    for m in MODELE:
        r = [(wynik(i, 'glowny', m), wynik(i, 'powtorka2', m)) for i in P]; r = [lev(''.join(n(x)), ''.join(n(y))) / max(1, len(''.join(n(x)))) for x, y in r if x is not None and y is not None]; z = []
        for i in P:
            y = wynik(i, 'pamiec', m); x = n(' '.join((ROOT/K[i]['wzorzec']).read_text(encoding='utf8').split()[25:]))
            if y is not None: y = n(y); z.append(difflib.SequenceMatcher(None, x, y, autojunk=False).find_longest_match(0, len(x), 0, len(y)).size)
        if r and z: pisz(f"- {m}: dwa odczyty tej samej strony różnią się średnio o {pr(S.mean(r))} znaków (n={len(r)}). Najdłuższy ciąg słów odtworzony bez obrazu: {max(z)}{' - możliwe zapamiętanie' if max(z) >= 5 else ''}.")
    u = [json.loads(plik(*z).read_text(encoding='utf8')) for z in zadania('start')]; u = [x for x in u if x['uzycie']]; pisz(f"- Zużycie: {len(u)} sesji, {sum(x['uzycie']['input_tokens'] for x in u)/1e3:.0f} tys. tokenów wejścia, {sum(x['uzycie']['output_tokens'] for x in u)/1e3:.0f} tys. wyjścia.")
    pisz('\n## Strony\n\n| Strona | GPT-6.3 Astra | GPT-6 Astra |\n|---|---|---|'); [pisz(f"| {x['id']} | {pr(x['cer_glowny_e']/x['cer_glowny_n'])} | {pr(x['s_cer_glowny_e']/x['cer_glowny_n'])} |") for X in T.values() for x in X]
    (W/('wynik.md' if D is not None else 'wynik_bez_audytu.md')).write_text('\n'.join(L), encoding='utf8')
if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else ''; {'losuj': losuj, 'proba': lambda: uruchom('proba'), 'start': lambda: uruchom('start'), 'audyt': audyt, 'ocen': ocena}.get(c, lambda: print(__doc__))()
