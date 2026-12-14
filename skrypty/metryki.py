"""Metryki. Literatura: Vidal i in. 2023 (bWER, kolejnosc czytania), Levchenko 2025 (HCPR, AIR), Liu i Peng 2020 (bootstrap blokowy)."""
import re, sys, unicodedata, random
sys.stdout.reconfigure(encoding="utf-8")  # konsola Windows cp1250
from collections import Counter
MYSLNIKI = str.maketrans({c: '-' for c in '‐‑‒–—―−¬='}); CUDZ = str.maketrans({c: '"' for c in '„”“«»‟″'} | {c: "'" for c in '’‘‚`´'})
SOBOWTORY = str.maketrans('iIïaAeEoOpPcCxXyKMTHB', 'іІіаАеЕоОрРсСхХуКМТНВ')
HIST_RU = set('ѣіѳѵѢІѲѴ'); OBCE_RU = set('ѡꙍѧѩѫѭѯѱꙋѻѕꙗѥ')
def czysc(t):
    """Wspolne dla wszystkich poziomow: NFC, biale znaki, znaczniki niepewnosci/nieczytelnosci."""
    t = unicodedata.normalize('NFC', t).replace('­', '')
    t = re.sub(r'\[(?:nieczytelne|неразборчиво|\.\.\.|…|\?)\]', ' ', t)
    if len(re.findall('[а-яѣі]', t.lower())) > len(re.findall('[a-z]', t.lower())):   # tekst rosyjski: lacinskie sobowtory liter -> cyrylica (wolontariusze wpisuja lacinskie i)
        t = re.sub(r'\w+', lambda m: m[0].translate(SOBOWTORY) if re.search('[а-яѣіѳѵ]', m[0].lower()) or len(m[0]) == 1 else m[0], t)
    return re.sub(r'[ \t  -​ ]+', ' ', t)
def lacz_wiersze(t):
    t = re.sub(r'(?<=\w)\s?[-‐‑–—=¬:„"″]{1,2}[ ]*\n\s*(?=[a-ząćęłńóśźżа-яёѣіѳѵ])', '', t)  # przeniesienie wyrazu oznaczone znakiem
    return re.sub(r'\s+', ' ', t).strip()
def poziom(t, p):
    """scisly: pisownia+wielkosc liter+interpunkcja; glowny: bez wielkosci liter i interpunkcji, PISOWNIA HISTORYCZNA ZACHOWANA; modern: po modernizacji."""
    t = lacz_wiersze(czysc(t)).translate(MYSLNIKI).translate(CUDZ)
    if p == 'scisly': return t
    t = re.sub(r'\s+', ' ', re.sub(r'[^\w\s]|_', ' ', t.lower())).strip()
    return t if p == 'glowny' else ' '.join(modern(w) for w in t.split())
def modern(w):
    if re.search('[а-яёѣіѳѵ]', w):
        return re.sub('ъ$', '', w).replace('ѣ', 'е').replace('і', 'и').replace('ѳ', 'ф').replace('ѵ', 'и').replace('ё', 'е')
    w = w.replace('é', 'e'); w = re.sub(r'^i(?=[aeouąęó])', 'j', w); w = re.sub(r'(?<=[aeou])y(?=$|[^aeiouąęóy])', 'j', w)
    return re.sub(r'(?<=[aeou])i(?=[aeouąęó])', 'j', re.sub(r'(?<=[cszr])y(?=[iaąeę]$)', 'j', w))
def lev(a, b):
    """Odleglosc Levenshteina, algorytm bitowy Myersa (1999) / Hyyro (2003)."""
    if not a or not b: return len(a) + len(b)
    n = len(a); pelna = (1 << n) - 1; gora = 1 << (n - 1); wz = {}
    for i, x in enumerate(a): wz[x] = wz.get(x, 0) | (1 << i)
    P, M, d = pelna, 0, n
    for y in b:
        e = wz.get(y, 0); X = e | M; H = (((e & P) + P) ^ P) | e
        Hp = M | (~(H | P) & pelna); Hm = P & H
        d += bool(Hp & gora) - bool(Hm & gora)
        Hp = ((Hp << 1) | 1) & pelna; Hm = (Hm << 1) & pelna
        P = Hm | (~(X | Hp) & pelna); M = Hp & X
    return d
def wyrownaj(r, h):
    """Wyrownanie sekwencji -> lista (ref|None, hip|None)."""
    n, m = len(r), len(h); D = [list(range(m + 1))]
    for i in range(1, n + 1):
        w = [i]
        for j in range(1, m + 1): w.append(min(D[i-1][j] + 1, w[-1] + 1, D[i-1][j-1] + (r[i-1] != h[j-1])))
        D.append(w)
    i, j, o = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (r[i-1] != h[j-1]): o.append((r[i-1], h[j-1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i-1][j] + 1: o.append((r[i-1], None)); i -= 1
        else: o.append((None, h[j-1])); j -= 1
    return o[::-1]
def bledy_slow(r, h):
    """WER tolerujacy podzial/zlaczenie wyrazu (wzorce niekonsekwentnie oznaczaja przeniesienia)."""
    n, m = len(r), len(h); D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if not i or not j: D[i][j] = i + j; continue
            k = [D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (r[i-1] != h[j-1])]
            if i > 1 and r[i-2] + r[i-1] == h[j-1]: k.append(D[i-2][j-1])
            if j > 1 and h[j-2] + h[j-1] == r[i-1]: k.append(D[i-1][j-2])
            D[i][j] = min(k)
    return D[n][m]
def ocen(ref, hip, jezyk):
    w = {}
    for p in ('scisly', 'glowny', 'modern'):
        r, h = poziom(ref, p), poziom(hip, p); rz, hz = re.sub(r'\s|-', '', r), re.sub(r'\s|-', '', h)
        w[f'cer_{p}_e'], w[f'cer_{p}_n'] = lev(rz, hz), len(rz)          # CER bez odstepow: odporny na przeniesienia
        rs, hs = r.split(), h.split(); w[f'wer_{p}_e'], w[f'wer_{p}_n'] = bledy_slow(rs, hs), len(rs)
    r, h = poziom(ref, 'glowny').split(), poziom(hip, 'glowny').split(); a, b = Counter(r), Counter(h)
    w['bwer_e'] = (abs(len(r) - len(h)) + sum(abs(a[k] - b[k]) for k in a.keys() | b.keys())) / 2; w['bwer_n'] = len(r)
    ws = wyrownaj(r, h); w['modernizacje'] = sum(1 for x, y in ws if x and y and x != y and modern(x) != x and y == modern(x)); w['historyczne_slowa'] = sum(1 for x in r if modern(x) != x)
    if jezyk == 'ru':
        z = wyrownaj(list(''.join(r)), list(''.join(h)))
        w['hcpr_ok'] = sum(1 for x, y in z if x in HIST_RU and x == y) ; w['hcpr_n'] = sum(1 for x, _ in z if x in HIST_RU)
        w['nadarch_e'] = sum(1 for x, y in z if (x == 'е' and y == 'ѣ') or (y in OBCE_RU and x != y)); w['nadarch_n'] = sum(1 for x, _ in z if x == 'е')
    lr, lh = Counter(re.findall(r'\d+', ref)), Counter(re.findall(r'\d+', hip)); w['liczby_ok'], w['liczby_n'] = sum((lr & lh).values()), sum(lr.values())
    nz = lambda t: Counter(x.lower() for x in re.findall(r'(?<=[\w,;] )[A-ZĄĆĘŁŃÓŚŹŻА-ЯѢІѲ]\w{2,}', lacz_wiersze(czysc(t)))); nr = nz(ref); w['nazwy_ok'], w['nazwy_n'] = sum(min(v, b[k]) for k, v in nr.items()), sum(nr.values())
    w['dl_stosunek'] = len(''.join(h)) / max(1, len(''.join(r)))
    return w
def stosunek(wiersze, e, n): return sum(x[e] for x in wiersze) / max(1e-9, sum(x[n] for x in wiersze))
def makro(wiersze, e, n, kl='zbior'):
    g = {}
    for x in wiersze: g.setdefault(x[kl], []).append(x)
    return sum(stosunek(v, e, n) for v in g.values()) / len(g)
def bootstrap(wiersze, e, n, B=10000, ziarno=20261214, kl='zbior', makro=True, minus=None):
    """Dwustopniowy: losuje reke/dokument, potem strony w jej obrebie. Zwraca 95% CI. minus: pole bledow drugiego modelu (roznica sparowana)."""
    g = {}
    for x in wiersze: g.setdefault(x[kl], []).append((x[e] - (x[minus] if minus else 0), x[n]))
    g = list(g.values()); R = random.Random(ziarno); s = []
    for _ in range(B):
        pary = []
        for k in R.choices(range(len(g)), k=len(g)):
            v = R.choices(g[k], k=len(g[k])); pary.append((sum(a for a, _ in v), sum(b for _, b in v)))
        s.append(sum(a / max(1e-9, b) for a, b in pary) / len(pary) if makro else sum(a for a, _ in pary) / max(1e-9, sum(b for _, b in pary)))
    s.sort(); return s[int(.025 * B)], s[int(.975 * B) - 1]
