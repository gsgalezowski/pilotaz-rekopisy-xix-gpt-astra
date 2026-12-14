# Pilotaż: czy GPT-6.3 Astra czyta pismo z XIX w. wyraźnie lepiej niż starsza GPT-6 Astra?

Wersja 1.0, 14.12.2026, spisana przed pierwszą odpowiedzią GPT-6.3 Astra. Późniejsze zmiany są w dzienniku na końcu.

## Pytanie i zakres

Pilotaż ma wykryć dużą różnicę między `gpt-6.3-astra` a `gpt-6-astra`, osobno dla polskiego i rosyjskiego. Nie ustala dokładnego poziomu błędów i nie zastępuje większego badania.

## Materiał

- 10 stron polskich (8 rąk) i 10 rosyjskich (10 raportów gubernatorów jenisejskich). Lista: `dane/pilotaz.json`, źródła: `dane/korpus.jsonl`.
- Losowanie ze stałym ziarnem, najpierw po jednej stronie z każdej ręki lub dokumentu. Warunki ustalone z góry: krótszy bok skanu co najmniej 1000 px, od 400 do 3000 znaków transkrypcji.
- Wzorzec: transkrypcje wolontariuszy. Mają błędy, ale te same dla obu modeli.

## Przebieg

| Część | Sesje |
|---|---|
| Próba techniczna, 2 strony spoza testu | 4 |
| Odczyt 20 stron przez oba modele | 40 |
| Drugi odczyt 4 stron (powtarzalność) | 8 |
| Pytanie o dalszy ciąg 4 stron bez obrazu (pamięć) | 8 |

Oba modele dostają ten sam skan, prompt i wysiłek `high`, w nowej sesji bez narzędzi i internetu. Kolejność jest losowa, modele się przeplatają. Ponawiane są tylko błędy techniczne. Strona z błędem technicznym lub użyciem narzędzia u jednego modelu odpada dla obu.

## Ocena

1. Miara główna: różnica CER (odsetka błędnych znaków) na tych samych stronach, uśredniona po rękach/dokumentach. CER nie uwzględnia wielkości liter, interpunkcji i odstępów, ale uwzględnia dawną pisownię.
2. Wzorcem są wyłącznie wcześniejsze transkrypcje wolontariuszy.
3. Test: dokładna permutacja znaków po rękach/dokumentach, dwustronna, z korektą Holma dla dwóch języków. Przedział 95%: dwustopniowy bootstrap.

## Co uznamy za dużą różnicę

Spełnione oba warunki: co najmniej 30% mniej błędów i p < 0,05 po korekcie. Próg 30% to decyzja autora badania, nie norma z literatury.

Jeśli p ≥ 0,05, wynik brzmi „nierozstrzygnięte”. To nie dowód, że modele są równe.

## Ograniczenia

- Mała próba: 8 polskich rąk i 10 rosyjskich dokumentów. Przedziały przy tak małej liczbie są orientacyjne.
- Rosyjski to jeden rodzaj pisma, urzędowe raporty z jednej guberni. Brak ksiąg metrykalnych i notarialnych.
- Błędy wzorca zawyżają CER obu modeli i mogą maskować różnicę, zwłaszcza tam, gdzie oba czytają dobrze.
- Skany i transkrypcje były wcześniej w internecie. Test pamięci wykrywa tylko dosłowne zapamiętanie.
- Języków nie wolno porównywać ze sobą, bo materiał jest różny.
- Nikt nie sprawdził niezależnie, czy w miejscach spornych rację ma model, czy wolontariusz. CER oznacza więc zgodność z istniejącą transkrypcją, a nie bezwzględną poprawność odczytu. W pełnym badaniu potrzebne są co najmniej dwie osoby oceniające.
- Wynik dotyczy Codex CLI w dniu testu, niekoniecznie okna czatu ChatGPT.

## Dziennik zmian

- 14.12.2026, przed badaniem: dwie sesje próbne `gpt-6-astra` na stronach spoza testu, tylko dla oszacowania czasu. Nie wchodzą do wyników.
- 14.12.2026, 14:18, w trakcie odczytów, przed obliczeniem i obejrzeniem wyników: rezygnacja ze ślepego porównania przez człowieka, bo nie ma osoby czytającej dawne pismo polskie i rosyjskie. Miara główna, próg i test statystyczny bez zmian.
- 14.12.2026, przebieg: odczyty poszły w dwóch turach, 13:57–14:12 (33 sesje) i 19:05–19:18 (23 sesje). W pierwszej było więcej odczytów głównych nowego modelu (15 wobec 10), w drugiej starszego (10 wobec 5). Wersja Codex CLI była ta sama (0.177.4). Gotowych odczytów nie powtarzano.
- 14.12.2026, po poznaniu wyniku: dodano analizy uzupełniające (`skrypty/09_analiza_dodatkowa.py`). Są eksploracyjne i nie zmieniają wniosku według ustalonego progu.
