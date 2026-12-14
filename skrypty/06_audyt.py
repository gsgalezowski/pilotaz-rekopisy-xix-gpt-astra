"""Slepe rozstrzyganie roznic wzorzec<->model. Oceniajacy widzi skan i dwa warianty w losowej kolejnosci, bez informacji skad pochodza.
  python skrypty/06_audyt.py utworz --wyniki wyniki/gpt-6.3-astra__high/glowny      -> audyt/audyt_<n>.html + klucz
  ... --podproba                        -> tylko 20 stron wylosowanych z gory (krotszy audyt)
  python skrypty/06_audyt.py zastosuj audyt/decyzje_<n>.json                          -> dane/wzorzec_zloty/*.txt
Kolejny model: ponowne 'utworz' porownuje juz z wzorcem zlotym, wiec doklada tylko nowe roznice."""
import sys, json, random, difflib, html
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from metryki import czysc, lacz_wiersze, poziom
ROOT = Path(__file__).resolve().parents[1]; Z = ROOT/'dane/wzorzec_zloty'; AU = ROOT/'audyt'
def wzorzec(k): f = Z/(k['id'] + '.txt'); return (f if f.exists() else ROOT/k['wzorzec']).read_text(encoding='utf8')
def segmenty(r, h):
    r, h = lacz_wiersze(czysc(r)).split(), lacz_wiersze(czysc(h)).split(); n = lambda t: [poziom(x, 'glowny') for x in t]; o = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, n(r), n(h), autojunk=False).get_opcodes():
        o.append((op if ''.join(n(r[a:b])) != ''.join(n(h[c:d])) else 'equal', ' '.join(r[a:b]), ' '.join(h[c:d]), ' '.join(r[max(0, a-5):a]), ' '.join(r[b:b+5]), a / max(1, len(r))))
    return o
def utworz(kat, podproba=False):
    K = {k['id']: k for k in map(json.loads, (ROOT/'dane/korpus.jsonl').read_text(encoding='utf8').splitlines())}; AU.mkdir(exist_ok=True); nr = len(list(AU.glob('klucz_*.json'))) + 1
    R = random.Random(20261214 + nr); poz, klucz = [], {'wyniki': str(kat), 'segmenty': {}, 'strony': {}}
    for f in sorted((ROOT/kat).glob('*.json')):
        w = json.loads(f.read_text(encoding='utf8')); k = K[w['id']]
        if w['blad_techniczny'] or w.get('uzyte_narzedzia') or (podproba and not k['podproba']): continue
        s = segmenty(wzorzec(k), w['transkrypcja']); klucz['strony'][k['id']] = [x[:3] for x in s]
        for i, (op, a, b, l, p, y) in enumerate(s):
            if op == 'equal': continue
            z = R.random() < .5; key = f"{k['id']}#{i}"; klucz['segmenty'][key] = 'BA' if z else 'AB'
            poz.append(dict(k=key, img='../' + k['obraz'], l=l, p=p, w=[b, a] if z else [a, b], y=y))
    (AU/f'klucz_{nr}.json').write_text(json.dumps(klucz, ensure_ascii=False), encoding='utf8')
    (AU/f'audyt_{nr}.html').write_text(SZABLON.replace('__NR__', str(nr)).replace('__DANE__', json.dumps(poz, ensure_ascii=False).replace('</', '<\\/')), encoding='utf8'); print(len(poz), f'roznic -> audyt/audyt_{nr}.html')
def zastosuj(plik):
    d = json.loads(Path(plik).read_text(encoding='utf8')); kl = json.loads((AU/f"klucz_{d['nr']}.json").read_text(encoding='utf8')); Z.mkdir(exist_ok=True); brak = 0; st = {'wzorzec': 0, 'model': 0, 'oba': 0, 'inne': 0, 'nieczytelne': 0}
    for s, seg in kl['strony'].items():
        o = []; pelna = True
        for i, (op, a, b) in enumerate(seg):
            if op == 'equal': o.append(a); continue
            q = d['decyzje'].get(f'{s}#{i}')
            if not q: pelna = False; brak += 1; break
            strona = {'1': 0, '2': 1}.get(q['wybor'])
            if strona is not None: czy_ref = (kl['segmenty'][f'{s}#{i}'][strona] == 'A'); o.append(a if czy_ref else b); st['wzorzec' if czy_ref else 'model'] += 1
            elif q['wybor'] == 'oba': o.append(a); st['oba'] += 1
            elif q['wybor'] == 'inne': o.append(q['tekst']); st['inne'] += 1
            else: o.append(a); st['nieczytelne'] += 1
        if pelna: (Z/(s + '.txt')).write_text(' '.join(x for x in o if x), encoding='utf8')
    print('Rozstrzygniecia (kto mial racje):', st, '| strony niedokonczone:', brak)
SZABLON = '''<!doctype html><html lang=pl><meta charset=utf-8><title>Audyt __NR__</title><style>body{margin:0;font:16px/1.45 system-ui;display:grid;grid-template-columns:1fr 430px;height:100vh}#o{overflow:auto;background:#333}#o img{width:100%}#s{padding:18px;overflow:auto}button{display:block;width:100%;text-align:left;padding:10px;margin:7px 0;font:inherit;cursor:pointer}.w{font:20px Georgia,serif}mark{background:#ffe08a}input{width:95%;font:20px Georgia,serif;padding:6px}small{color:#555}.z{display:inline-block;width:auto}</style>
<div id=o><img id=i></div><div id=s><small id=n></small><p class=w id=c></p><button class=w id=b1></button><button class=w id=b2></button><button id=b3>3. Oba odczyty dopuszczalne</button><button id=b4>4. Nieczytelne / nie da się rozstrzygnąć</button><p>5. Żaden, poprawnie jest:<br><input id=t><button id=b5>Zapisz własny odczyt</button></p><button class=z id=p>← Wstecz</button> <button class=z id=e>Eksportuj decyzje (JSON)</button><p><small>Klawisze 1-4. Powiększenie: + i −. Nie widać, skąd pochodzi dany wariant. Postęp zapisuje się w tej przeglądarce.</small></p></div>
<script>const D=__DANE__,K='audyt__NR__';let S=JSON.parse(localStorage.getItem(K)||'{}'),j=D.findIndex(x=>!S[x.k]),z=100;if(j<0)j=0;const $=x=>document.getElementById(x);
function r(){const x=D[j];if(!x)return;$('n').textContent=`${j+1} / ${D.length}, rozstrzygnięte: ${Object.keys(S).length} · ${S[x.k]?'wybór: '+S[x.k].wybor:''}`;$('c').textContent='';$('c').append('… '+x.l+' ',Object.assign(document.createElement('mark'),{textContent:'[ ? ]'}),' '+x.p+' …');$('b1').textContent='1. '+(x.w[0]||'(nic tu nie ma)');$('b2').textContent='2. '+(x.w[1]||'(nic tu nie ma)');$('t').value='';const g=()=>$('o').scrollTop=$('i').height*x.y*.85;if($('i').getAttribute('src')!==x.img){$('i').onload=g;$('i').src=x.img}else g()}
function w(v,t){S[D[j].k]={wybor:v,tekst:t||''};localStorage.setItem(K,JSON.stringify(S));if(j<D.length-1)j++;r()}
$('b1').onclick=()=>w('1');$('b2').onclick=()=>w('2');$('b3').onclick=()=>w('oba');$('b4').onclick=()=>w('nieczytelne');$('b5').onclick=()=>w('inne',$('t').value);$('p').onclick=()=>{if(j)j--;r()};
$('e').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({nr:'__NR__',decyzje:S})]));a.download='decyzje___NR__.json';a.click()};
onkeydown=e=>{if(e.target.id=='t')return;if('1234'.includes(e.key))$('b'+e.key).click();if(e.key=='+'||e.key=='-'){z+=e.key=='+'?25:-25;$('i').style.width=z+'%'}};r()</script></html>'''
if __name__ == '__main__':
    if sys.argv[1] == 'utworz': utworz(Path(sys.argv[sys.argv.index('--wyniki') + 1]), '--podproba' in sys.argv)
    else: zastosuj(sys.argv[2])
