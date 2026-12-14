"""Uruchamia model przez Codex CLI (logowanie ChatGPT, bez klucza API). Kazda strona = nowa, odizolowana sesja.
Przyklad: python skrypty/04_uruchom.py --warunek glowny --model gpt-6.3-astra --wysilek high"""
import argparse, json, subprocess, tempfile, shutil, time, random, hashlib, re, sys
from datetime import datetime, timezone
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); ROOT = Path(__file__).resolve().parents[1]; P = ROOT/'prompty'
NAZWA = {'pl': 'polski', 'ru': 'rosyjski'}
PIS = {'pl': 'Dotyczy to np. form „iuż”, „więcey”, „missyi”, „jéj”.', 'ru': 'Użyj ortografii sprzed reformy 1918 r. tak, jak jest w rękopisie (ѣ, і, ѳ, ѵ, końcowe ъ), ale nie dodawaj tych liter tam, gdzie ich nie ma.'}
WYLACZ = 'shell_tool unified_exec view_image apps plugins browser_use browser_use_external computer_use image_generation in_app_browser multi_agent skill_search tool_suggest hooks goals sleep_tool memories'.split()
LIMIT = re.compile(r'usage limit|rate limit|limit reached|quota|too many requests|insufficient', re.I)
class Stop(Exception): pass
def przygotuj(k, warunek):
    pam = warunek == 'pamiec'; obraz = None if pam else ROOT/(k['obraz_maska'] if warunek == 'maska' else k['obraz'])
    tekst = (P/('pamiec.txt' if pam else 'transkrypcja.txt')).read_text(encoding='utf8').replace('{JEZYK}', NAZWA[k['jezyk']]).replace('{PISOWNIA}', PIS[k['jezyk']])
    if pam: tekst = tekst.replace('{POCZATEK}', ' '.join((ROOT/k['wzorzec']).read_text(encoding='utf8').split()[:25]))
    return tekst, obraz
def sesja(k, warunek, model, wysilek, cel, codex, wersja, timeout=900):
    """Jedna strona = jedna odizolowana sesja; zapisuje JSON i zwraca jego tresc."""
    tekst, obraz = przygotuj(k, warunek)
    for proba in (1, 2, 3):                                  # powtorzenie TYLKO po bledzie technicznym
        T = Path(tempfile.mkdtemp(prefix='htr_'))            # poza projektem: model nie widzi wzorca ani nazwy pliku
        shutil.copy(P/'schemat.json', T/'schemat.json'); wy = []
        if obraz: shutil.copy(obraz, T/'strona.jpg'); wy = ['-i', 'strona.jpg']
        cmd = [codex, 'exec', '--json', '--ephemeral', '--ignore-user-config', '--ignore-rules', '--skip-git-repo-check', '-s', 'read-only', '-C', str(T), '-m', model,
               '-c', f'model_reasoning_effort="{wysilek}"', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0'] + [x for f in WYLACZ for x in ('--disable', f)] + ['--output-schema', 'schemat.json'] + wy + ['-']
        t0 = time.time()
        try: r = subprocess.run(cmd, input=tekst, capture_output=True, text=True, encoding='utf8', cwd=T, timeout=timeout); out, err = r.stdout, r.stderr
        except subprocess.TimeoutExpired: out, err = '', 'TIMEOUT'
        shutil.rmtree(T, ignore_errors=True); zd = []
        for l in out.splitlines():
            try: zd.append(json.loads(l))
            except ValueError: pass
        typy = [z['item'].get('type') for z in zd if z.get('type') == 'item.completed']; odp = [z['item']['text'] for z in zd if z.get('type') == 'item.completed' and z['item'].get('type') == 'agent_message']
        uz = next((z['usage'] for z in zd if z.get('type') == 'turn.completed'), None); bl = ' '.join(json.dumps(z, ensure_ascii=False) for z in zd if z.get('type') in ('error', 'turn.failed')) + err
        if not uz and 'model_not_found' in bl: raise Stop(f'Model {model} niedostepny dla tego konta/wersji ({wersja}). Uruchom `codex update` i sprawdz /model.')
        if not uz and LIMIT.search(bl): raise Stop(f'LIMIT KONTA - zatrzymano. Wznow pozniej tym samym poleceniem.\n{bl[:500]}')
        if uz and odp: break
        print('  blad techniczny, proba', proba, k['id'], bl[:300]); time.sleep(20)
    try: tr = json.loads(odp[-1])['transkrypcja'] if odp else ''
    except (ValueError, KeyError): tr = odp[-1]
    narz = [t for t in typy if t not in ('agent_message', 'reasoning', 'error')]
    cel.write_text(json.dumps(dict(id=k['id'], jezyk=k['jezyk'], zbior=k['zbior'], warunek=warunek, model=model, wysilek=wysilek, transkrypcja=tr, blad_techniczny=not (uz and odp), uzyte_narzedzia=narz, uzycie=uz, czas_s=round(time.time() - t0, 1), proba=proba,
        data=datetime.now(timezone.utc).isoformat(), codex=wersja, prompt_sha=hashlib.sha256(tekst.encode()).hexdigest()[:16], obraz_sha=hashlib.sha256(obraz.read_bytes()).hexdigest()[:16] if obraz else None, ostrzezenia=bl[:600]), ensure_ascii=False, indent=1), encoding='utf8')
    return json.loads(cel.read_text(encoding='utf8'))
def main():
    a = argparse.ArgumentParser(); a.add_argument('--warunek', required=True, choices=['pilot', 'glowny', 'powtorka2', 'powtorka3', 'maska', 'pamiec', 'wlasne']); a.add_argument('--model', required=True)
    a.add_argument('--wysilek', default='high'); a.add_argument('--maks', type=int, default=10**6); a.add_argument('--timeout', type=int, default=900); a.add_argument('--suche', action='store_true'); A = a.parse_args()
    codex = shutil.which('codex') or sys.exit('Brak codex w PATH'); wersja = subprocess.run([codex, '--version'], capture_output=True, text=True).stdout.strip()
    K = [json.loads(x) for x in (ROOT/'dane/korpus.jsonl').read_text(encoding='utf8').splitlines()]
    if A.warunek == 'wlasne': K = [json.loads(x) for x in (ROOT/'dane/wlasne/manifest.jsonl').read_text(encoding='utf8').splitlines()]
    elif A.warunek == 'pilot': K = [k for k in K if k['podzial'] == 'pilot']
    elif A.warunek == 'glowny': K = [k for k in K if k['podzial'] == 'test']
    else: K = [k for k in K if k['podzial'] == 'test' and k['podproba']]
    random.Random(f'20261214-{A.warunek}').shuffle(K)
    O = ROOT/'wyniki'/f'{A.model}__{A.wysilek}'/A.warunek; O.mkdir(parents=True, exist_ok=True); n = 0
    for k in K:
        cel = O/(k['id'] + '.json')
        if cel.exists(): continue
        if n >= A.maks: break
        n += 1
        if A.suche: t, ob = przygotuj(k, A.warunek); print(k['id'], ob, len(t)); continue
        try: w = sesja(k, A.warunek, A.model, A.wysilek, cel, codex, wersja, A.timeout)
        except Stop as e: sys.exit(str(e))
        tr, uz, narz = w['transkrypcja'], w['uzycie'], w['uzyte_narzedzia']
        print(n, k['id'], len(tr), 'zn.', uz and (uz['input_tokens'], uz['output_tokens']), 'NARZEDZIA!' if narz else '', flush=True)
if __name__ == '__main__': main()
