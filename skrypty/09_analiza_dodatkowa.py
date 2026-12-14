"""Analizy uzupelniajace, wykonane PO poznaniu wyniku glownego (eksploracyjne). Zapisuje tez bledy kazdej strony do CSV."""
import sys, csv, importlib, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); M = importlib.import_module('08_pilotaz'); from metryki import *
P = json.loads(M.PLAN.read_text(encoding='utf8')); NAZ = ('nowy', 'stary'); L = []
def licz(w): return {i: [ocen((M.ROOT/M.K[i]['wzorzec']).read_text(encoding='utf8'), M.wynik(i, w, m), i[:2]) for m in M.MODELE] for i in (P['test'] if w == 'glowny' else P['kontrola'])}
A, B = licz('glowny'), licz('powtorka2')
def wiersz(nazwa, R, k):
    for j in ('pl', 'ru'):
        g = {}
        for i, (x, y) in R.items():
            if i[:2] == j: g.setdefault(M.K[i]['zbior'], []).append((x[k+'_e'], y[k+'_e'], x[k+'_n']))
        a, b = ([sum(t[n] for t in v) / sum(t[2] for t in v) for v in g.values()] for n in (0, 1)); d = [x - y for x, y in zip(a, b)]
        L.append(f'| {nazwa} | {M.JEZ[j]} | {100*sum(a)/len(a):.1f}% | {100*sum(b)/len(b):.1f}% | {sum(x < 0 for x in d)} z {len(d)} | {M.permutacja(d):.3f} |'.replace('.', ','))
bez = lambda *z: {i: v for i, v in A.items() if i not in z}
wiersz('CER, wynik główny', A, 'cer_glowny'); wiersz('bWER (bez kolejności słów)', A, 'bwer'); wiersz('CER, drugi odczyt 4 stron kontrolnych', {**A, **B}, 'cer_glowny')
wiersz('CER bez ru_1857_32_3623', bez('ru_1857_32_3623'), 'cer_glowny'); wiersz('CER bez ru_1857_32_3623 i ru_1855_192_7035', bez('ru_1857_32_3623', 'ru_1855_192_7035'), 'cer_glowny')
t = '# Analizy dodatkowe\n\nWykonane po poznaniu wyniku głównego. Wartości p bez korekty.\n\n| Analiza | Język | GPT-6.3 Astra | GPT-6 Astra | Nowy lepszy | p |\n|---|---|---|---|---|---|\n' + '\n'.join(L) + '\n'
(M.W/'analiza_dodatkowa.md').write_text(t, encoding='utf8'); print(t)
with open(M.W/'strony.csv', 'w', newline='', encoding='utf-8-sig') as f:
    c = csv.writer(f); pola = ['cer_glowny_e', 'cer_glowny_n', 'cer_scisly_e', 'cer_scisly_n', 'wer_glowny_e', 'wer_glowny_n', 'bwer_e', 'bwer_n', 'liczby_ok', 'liczby_n', 'modernizacje', 'historyczne_slowa']
    c.writerow(['strona', 'zbior', 'odczyt', 'model'] + pola)
    for w, R in (('glowny', A), ('powtorka2', B)):
        for i, v in R.items():
            for m, x in zip(M.MODELE, v): c.writerow([i, M.K[i]['zbior'], w, m] + [x[p] for p in pola])
