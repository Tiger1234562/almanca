# Sözlüğü ve hikâyeleri üretir:  python3 kaynak/yap.py VERI
# VERI klasöründe olması gerekenler:
#   deu-tur.tei   github.com/freedict/fd-dictionaries  (GPL-2.0+)
#   nouns.csv     PyPI german-nouns                    (CC BY-SA, Vikisözlük)
#   verbs.json    npm german-verbs-dict                (Apache-2.0)
#   pip: simplemma wordfreq
import csv, collections, glob, hashlib, html, json, os, re, sys
import simplemma
from wordfreq import zipf_frequency, iter_wordlist
VERI = sys.argv[1]; KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); yol = lambda *a: os.path.join(KOK, *a)
z = lambda w: zipf_frequency(w, 'de')

# --- isimler: artikel, çoğul, çekimler
N = {}
for r in csv.DictReader(open(os.path.join(VERI, 'nouns.csv'), encoding='utf8')):
    l = r['lemma']
    if not l or l in N: continue
    g = r['genus'] or r['genus 1']; sg = r['nominativ singular'] or r['nominativ singular 1']; pl = r['nominativ plural'] or r['nominativ plural 1']
    N[l] = dict(g={'m': 'r', 'f': 'e', 'n': 's'}.get(g, ''), pl=pl if ' ' not in pl else '', sg=sg, f={v.strip('()') for k, v in r.items() if v and re.match(r'(nominativ|genitiv|dativ|akkusativ)', k) and ' ' not in v})
    if not sg and pl == l: N[l]['g'] = 'p'
FIX = {'Foto': 's', 'Leute': 'p', 'Eltern': 'p', 'Schulden': 'p', 'Lebensmittel': 's', 'Jugendliche': 'r', 'Erwachsene': 'r', 'Fremde': 'r', 'Teil': 'r', 'Schild': 's', 'See': 'r', 'Kiefer': 'r', 'Band': 's'}
# --- fiiller
V = {}
def yapraklar(x):
    if isinstance(x, dict):
        for v in x.values(): yield from yapraklar(v)
    elif isinstance(x, list) and x: yield x
    elif isinstance(x, str) and x: yield [x]
for k, v in json.load(open(os.path.join(VERI, 'verbs.json'), encoding='utf8')).items():
    if not isinstance(v, dict) or 'INF' not in v: continue
    f = {v.get('PA1', ''), v.get('EIZ', '')} | set(v.get('PA2') or [])
    ayr = bool(v.get('hasPrefix'))
    for z1 in ('KJ1', 'KJ2', 'PRÄ', 'PRT', 'IMP'):
        for y in yapraklar(v.get(z1) or {}):
            f |= {y[1] + y[0]} if ayr and len(y) == 2 else set(y) # yan cümlede bitişik: anrief
    pt = next(iter(yapraklar(((v.get('PRT') or {}).get('S') or {}).get('3') or [])), []); pa = (v.get('PA2') or [''])
    V[v['INF']] = dict(f={x for x in f if x and ' ' not in x}, pt=' '.join(pt[:2] if ayr else pt[:1]), pa=pa[0])
    if ayr and len(pt) == 2: V[v['INF']]['on'] = pt[1]

# --- FreeDict 1990'ların yazımını kullanıyor: Schloß → Schloss
ESKI = re.compile(r'(schlu|schu|flu|gu|nu|ku|mu|ru|ri|bi|ha|(?<![s])pa|la|fa|da|na|bla|kra|mi|gewi|wu|ze|gre|schlo|scho|spro|^ro|^e|ke|de|cke|hä|lä|wä|schlü|schü|flü|kü|nü|pä|fä|va)ß', re.I); UZUN = re.compile(r'fuß|gruß|ruß|buß|spaß|straß|maß|mäß|gräß|füß|grüß|geiß', re.I)
yeni = lambda w: w if w in N or w in V or UZUN.search(w) and not re.search(r'schluß|bewuß', w) else ESKI.sub(r'\1ss', w)
YTR = [(r'\by(?=[bcçdfgğhjklmnprsştvz])', 'ı'), (r'^Yç', 'İç')]

# --- Türkçe anlamlar: önce elle yazılanlar, sonra FreeDict
D = collections.OrderedDict(); AT = set(); CEK = {}
def ekle(l, tr, el, art=''):
    if l in D and D[l]['el'] and not el: return
    d = D.setdefault(l, dict(tr=[], el=el, art=art))
    if tr not in d['tr']: d['tr'].append(tr)
for s in open(yol('kaynak', 'ek-sozluk.txt'), encoding='utf8'):
    s = s.strip()
    if not s: continue
    if s[0] == '-': AT.add(s[1:]); continue
    l, tr, *cek = s.split('|'); CEK.update({c: l for c in cek[0].split(',')} if cek else {}); m = re.match(r'(der|die|das) (\S+)$', l); art = ''
    if m: art, l = {'der': 'r', 'die': 'e', 'das': 's'}[m[1]], m[2]
    if ' ' in l and not re.fullmatch(r'(stehen|stecken) bleiben', l): continue
    if l in D: D[l]['tr'] = [D[l]['tr'][0]] if D[l]['tr'][0] == tr else D[l]['tr']; continue
    ekle(l, tr, 1, art)
for e in re.findall(r'<entry>(.*?)</entry>', open(os.path.join(VERI, 'deu-tur.tei'), encoding='utf8').read(), re.S):
    o = html.unescape(re.search(r'<orth>(.*?)</orth>', e, re.S)[1]).strip(); g = re.search(r'<gen>(.)', e)
    if not re.fullmatch(r'[A-Za-zÄÖÜäöüßé\-]{2,}', o): continue
    o = yeni(o)
    if o in AT: continue
    for q in re.findall(r'<quote>(.*?)</quote>', e, re.S):
        q = html.unescape(re.sub(r'\s+', ' ', q)).strip(' .,;')
        for a, b in YTR: q = re.sub(a, b, q)
        if q and len(q) < 60 and not re.search(r'[!?]|^\.\.\.|\|', q): ekle(o, q, 0, {'m': 'r', 'f': 'e', 'n': 's'}.get(g[1], '') if g else '')
# çoğul maddeler tekile bağlanır
cog = collections.defaultdict(set)
for l, v in N.items():
    if v['pl'] and v['pl'] != l: cog[v['pl']].add(l)
for l in [l for l, d in D.items() if not d['el'] and l not in V and any(c in D for c in cog.get(l, ()))]: del D[l]

# ayrılan fiilin gövdesi sözlükte yoksa boş anlamla girer (yalnız eşleştirme için)
for l in [l for l in D if V.get(l, {}).get('on')]:
    b = l[len(V[l]['on']):]
    if b in V and b not in D: D[b] = dict(tr=[], el=0, art='')

# --- çekim → sözlük biçimi
F = collections.defaultdict(set); ESZ = {x for x in D if 'ß' in x} | {f for v in N.values() for f in v['f'] if 'ß' in f} | {f for v in V.values() for f in v['f'] if 'ß' in f}
for w in iter_wordlist('de'):
    if not re.fullmatch(r'[a-zäöüß]{2,}', w) or z(w) < 1.6: continue
    for a in (w, w.capitalize()):
        if 'ss' in w: # kelime listesi ß yerine ss yazıyor
            b = a.replace('ss', 'ß', 1); lb = simplemma.lemmatize(b, lang='de')
            if b in ESZ or (lb != b and lb in ESZ): F[lb].add(b.lower()); continue
        l = simplemma.lemmatize(a, lang='de')
        if l in D and l.lower() != w and (a == w) == (l[0].islower()): F[l].add(w)
satir = []
for l, d in D.items():
    f = set(F[l]); tip = ''; ek = ''
    if l[0].isupper():
        n = N.get(l, {}); tip = d['art'] or FIX.get(l) or n.get('g') or ''
        if not tip: # Bileşik isim: artikeli son parça belirler
            for i in range(2, len(l) - 2):
                s = l[i:].capitalize()
                if s in N and N[s]['g'] in ('r', 'e', 's'): tip = N[s]['g']; break
        ek = n.get('pl', '') if tip != 'p' else ''; f |= {x.lower() for x in n.get('f', ())}
        if ek == l: ek = '='
    elif l in V: tip = 'v'; ek = V[l]['pt'] + ', ' + V[l]['pa'] if V[l]['pt'] else ''; f |= V[l]['f']
    f = sorted(x for x in {x.lower() for x in f} if x != l.lower() and (len(x) < 24)); lo = l.lower()
    f = [x for x in f if CEK.get(x, l) == l] + [c for c, a in CEK.items() if a == l and c not in f]
    if not d['el']: f = [x for x in f if z(x) > 0 or tip == 'v'][:60]
    kis = ['~' + x[len(lo):] if x.startswith(lo) else x for x in f]
    tr = d['tr'][:4]; satir.append('|'.join([l, tip, ek, ', '.join(tr), ','.join(kis)]) + ('|1' if d['el'] else ''))
metin = '\n'.join(satir); h = hashlib.sha1(metin.encode()).hexdigest()[:8]; ad = f'sozluk-{h}.txt'
for x in glob.glob(yol('sozluk-*.txt')): os.remove(x)
open(yol(ad), 'w', encoding='utf8').write(metin); print(ad, len(satir), 'madde', round(len(metin.encode()) / 1e6, 2), 'MB')

# --- hikâyeler
HIK = []
for b in open(yol('kaynak', 'hikayeler.txt'), encoding='utf8').read().split('\n# '):
    L = b.lstrip('# ').rstrip().split('\n'); i, lv, ic, t, tr = L[0].split('|'); h = dict(id=i, lv=lv, ic=ic, t=t, tt=tr, s=[], g={}, q=[]); p = 0; n = 0
    for s in L[1:]:
        if not s: p = 1; continue
        if s[0] == '?': x = s[1:].strip().split('|'); assert len(x) == 5, s; h['q'].append([x[0], x[1:], 0]); continue
        if s[0] == '=': k, v = s[1:].strip().split('|'); h['g'][k] = v; continue
        x = s.split('|'); assert len(x) in (2, 3), s
        c = [x[0], x[1], x[2] if len(x) > 2 else '', 1 if p else 0]
        while c and not c[-1]: c.pop()
        h['s'].append(c); p = 0
    HIK.append(h)
s = open(yol('index.html'), encoding='utf8').read()
s = re.sub(r'(/\*HIK\*/)[^\n]*', lambda m: m[1] + 'const HIK=' + json.dumps(HIK, ensure_ascii=False, separators=(',', ':')) + ';', s); s = re.sub(r"const DZF='[^']*'", f"const DZF='{ad}'", s); open(yol('index.html'), 'w', encoding='utf8').write(s)
w = open(yol('sw.js'), encoding='utf8').read(); w = re.sub(r"const Z='[^']*'", f"const Z='{ad}'", w); w = re.sub(r"const V='deutsch-\w+'", "const V='deutsch-" + hashlib.sha1(s.encode()).hexdigest()[:10] + "'", w); open(yol('sw.js'), 'w', encoding='utf8').write(w)
