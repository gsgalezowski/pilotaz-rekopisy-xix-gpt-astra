import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from metryki import *
c = lambda r, h, j='pl', p='glowny': (lambda w: w[f'cer_{p}_e'] / w[f'cer_{p}_n'])(ocen(r, h, j))
assert lev('kule', 'czułe') == 3 and c('Pan Bóg kule nosi', 'Pan Bóg kule nosi') == 0
assert c('wielką słu-\nszność mówiąc', 'wielką słuszność mówiąc') == 0                       # przeniesienie ze znakiem
assert ocen('ogól\n\nna rozmowa', 'ogól-\nna rozmowa', 'pl')['wer_glowny_e'] == 0              # przeniesienie bez znaku
assert c('iuż więcey', 'już więcej') > 0 and c('iuż więcey', 'już więcej', p='modern') == 0    # modernizacja jest bledem
assert ocen('iuż więcey', 'już więcej', 'pl')['modernizacje'] == 2
w = ocen('сдѣлано распоряженіе', 'сделано распоряжение', 'ru'); assert w['hcpr_n'] == 2 and w['hcpr_ok'] == 0 and w['cer_glowny_e'] == 2 and w['cer_modern_e'] == 0
assert ocen('село', 'сѣло', 'ru')['nadarch_e'] == 1
w = ocen('a b c d', 'c d a b', 'pl'); assert w['bwer_e'] == 0 and w['wer_glowny_e'] > 0        # zla kolejnosc, dobre slowa
w = ocen('w roku 1842 i 1843', 'w roku 1842 i 1848', 'pl'); assert (w['liczby_ok'], w['liczby_n']) == (1, 2)
assert ocen('abc', '', 'pl')['cer_glowny_e'] == 3                                              # pusta odpowiedz = 100% bledu
W = [dict(zbior=i // 2, e=i % 3, n=10) for i in range(12)]; lo, hi = bootstrap(W, 'e', 'n', B=500, makro=False); assert lo <= stosunek(W, 'e', 'n') <= hi
assert ocen('въ губерн\u0069и', 'въ губерн\u0456и', 'ru')['cer_scisly_e'] == 0 and ocen('въ губерн\u0069и', 'въ губерн\u0456и', 'ru')['hcpr_ok'] == 1   # lacinskie i = cyrylickie і
assert poziom('i co innego', 'glowny') == 'i co innego'
print('Wszystkie testy metryk OK')
