# Wyniki pilotażu

CER: odsetek znaków niezgodnych z transkrypcją.

## polski: 10 stron, 8 autorów lub dokumentów

| Miara | gpt-6.3-astra | gpt-6-astra |
|---|---|---|
| CER główny | 8,6% | 13,3% |
| WER (niezgodne słowa) | 15,2% | 20,7% |
| CER ścisły | 9,2% | 14,0% |
| Modernizacja dawnych form (n=27) | 11,1% | 7,4% |
| Zachowane liczby (n=19) | 73,7% | 73,7% |

Różnica CER: -4.7 p.p. (95% CI od -7.5 do -1.9), względnie -36%. p = 0.023, po korekcie Holma 0.047. Nowy model lepszy w 7 z 8 przypadków.

Wynik według przyjętego progu: duża różnica na korzyść nowego modelu.

## rosyjski: 10 stron, 10 autorów lub dokumentów

| Miara | gpt-6.3-astra | gpt-6-astra |
|---|---|---|
| CER główny | 11,7% | 15,8% |
| WER (niezgodne słowa) | 19,3% | 23,0% |
| CER ścisły | 12,9% | 16,8% |
| Modernizacja dawnych form (n=671) | 0,3% | 0,3% |
| Zachowane liczby (n=152) | 82,9% | 81,6% |

Różnica CER: -4.1 p.p. (95% CI od -13.4 do +2.2), względnie -26%. p = 0.486, po korekcie Holma 0.486. Nowy model lepszy w 5 z 10 przypadków.

Wynik według przyjętego progu: nierozstrzygnięte.

## Kontrole

- gpt-6.3-astra: dwa odczyty tej samej strony różnią się średnio o 13,4% znaków (n=4). Najdłuższy ciąg słów odtworzony bez obrazu: 1.
- gpt-6-astra: dwa odczyty tej samej strony różnią się średnio o 5,1% znaków (n=4). Najdłuższy ciąg słów odtworzony bez obrazu: 1.
- Zużycie: 56 sesji, 869 tys. tokenów wejścia, 215 tys. wyjścia.

## Strony

| Strona | GPT-6.3 Astra | GPT-6 Astra |
|---|---|---|
| pl_libelt_39392052 | 12,8% | 16,0% |
| pl_modrzejewska_39397096 | 22,8% | 17,5% |
| pl_zaleski_39386526 | 4,5% | 14,5% |
| pl_dzieduszycka_39417389 | 1,0% | 2,0% |
| pl_tarnowski_ws1 | 13,0% | 23,7% |
| pl_dzieduszycki_39388073 | 9,5% | 15,1% |
| pl_zmichowska_39393472 | 2,7% | 5,4% |
| pl_kulikowska_39393092 | 9,0% | 14,8% |
| pl_modrzejewska_39397034 | 1,7% | 3,2% |
| pl_libelt_39392053 | 25,5% | 29,1% |
| ru_1876_7_927 | 2,3% | 2,2% |
| ru_1857_32_3623 | 3,7% | 44,5% |
| ru_1865_5_508 | 4,7% | 4,8% |
| ru_1867_11_1203 | 2,0% | 1,6% |
| ru_1874_17_1845 | 2,5% | 2,1% |
| ru_1855_192_7035 | 77,7% | 83,4% |
| ru_1873_16_1789 | 13,9% | 2,8% |
| ru_1879_10_1112 | 0,7% | 0,9% |
| ru_1878_9_1069 | 0,5% | 0,5% |
| ru_1828_28_2899 | 9,0% | 15,2% |