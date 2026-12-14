# GPT-6.3 Astra i GPT-6 Astra: odczyt polskich i rosyjskich rękopisów z XIX wieku

Pilotaż z 14 grudnia 2026 r. Oba modele przepisały te same 20 stron rękopisów, 10 polskich i 10 rosyjskich. Ich odczyty porównano z transkrypcjami dostępnymi w internecie, w większości przygotowanymi przez wolontariuszy.

## Wyniki

Odsetek znaków niezgodnych z transkrypcją (CER), średnia po autorach lub dokumentach:

| | GPT-6.3 Astra | GPT-6 Astra | p (korekta Holma) |
|---|---|---|---|
| polski, 10 stron, 8 autorów | 8,6% | 13,3% | 0,047 |
| rosyjski, 10 stron, 10 raportów | 11,7% | 15,8% | 0,49 |

Przed testem przyjęto, że o dużej różnicy można mówić przy co najmniej 30% mniej niezgodności i p < 0,05. Polski wynik spełnia ten warunek, choć p jest tuż pod progiem. Nowy model wypadł lepiej u 7 z 8 autorów.

Dla rosyjskiego różnicy nie wykazano. Średnie rozchodzą się głównie przez stronę `ru_1857_32_3623`, na której starszy model przepisał noty marginalne w innym miejscu niż wolontariusz. Bez niej oba modele mają po 12,6% (sprawdzone już po poznaniu wyników). Przy drugim odczycie tej samej strony podobnie zachował się nowy model, więc pojedynczy odczyt bywa zawodny.

Szczegóły: [tabele](wyniki/pilotaz/wynik_bez_audytu.md), [analizy dodatkowe](wyniki/pilotaz/analiza_dodatkowa.md), [dane dla każdej strony](wyniki/pilotaz/strony.csv).

## Jak czytać te liczby

CER mierzy tu zgodność z istniejącą transkrypcją, a w transkrypcjach zdarzają się pomyłki. W liście `pl_dzieduszycka_39417389` jest „Pan Bóg kule nosi”, w transkrypcji „czułe nosi”. Spornych miejsc nie rozstrzygał paleograf. Taka ocena była planowana, ale zrezygnowano z niej przed policzeniem wyników, bo zabrakło osoby czytającej oba rodzaje pisma.

Dwadzieścia stron to mało. Nie ma wśród nich metryk ani akt notarialnych, a cały materiał rosyjski to raporty z guberni jenisejskiej. Polskie i rosyjskie strony różnią się rodzajem tekstu i jakością skanów, dlatego nie należy porównywać wyników między językami.

Skany i transkrypcje były wcześniej w sieci, więc modele mogły je znać. Próba bez obrazu na 4 stronach tego nie wykazała, ale też nie wyklucza.

## Metoda

Strony wylosowano spośród skanów spełniających z góry ustalone warunki. Każdą odczytano w osobnej sesji Codex CLI 0.177.4, bez internetu i narzędzi, z tym samym poleceniem dla obu modeli. CER liczono bez wielkości liter, interpunkcji i odstępów, z zachowaniem dawnej pisowni.

Plan badania i późniejsze zmiany opisuje [PILOTAZ.md](PILOTAZ.md). Planu nie zarejestrowano w zewnętrznym serwisie. Literatura jest w [bibliografii](literatura/BIBLIOGRAFIA.md).

## Powtórzenie obliczeń

Wystarczy Python 3. Pierwszy skrypt pobiera transkrypcje ze źródeł, bo nie są dołączone do repozytorium.

```
python skrypty/00_pobierz_pilotaz.py
python skrypty/08_pilotaz.py ocen --bez-audytu
python skrypty/09_analiza_dodatkowa.py
```

Odpowiedzi modeli są w `wyniki/pilotaz`, polecenia w `prompty`, a adresy wszystkich stron w `dane/zrodla_pilotazu.json`.

## Źródła

Biblioteka Jagiellońska / [Europeana Transcribathon](https://europeana.transcribathon.eu/), [Wikiźródła](https://pl.wikisource.org/), [Syberyjski Uniwersytet Federalny](https://fromthepage.sfu-kras.ru/).

Przy przygotowaniu metody, skryptów i opisu korzystano z Claude (Anthropic). Odczyty uruchomiono w Codex (OpenAI).
