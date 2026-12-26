# Çalıştır: pip install playwright && playwright install chromium && python3 tests/kontrol.py
# Alıştırmaların tutarlılığı, bir kez görülmüş hatalar, Gist eşitlemesi, internetsiz açılış ve rastgele dokunma.
import functools, hashlib, http.server, json, os, random, re, shutil, sys, tempfile, threading
from playwright.sync_api import sync_playwright
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fail = 0
def ok(t, c, x=''):
    global fail; fail += not c; print('✓' if c else '✗', t, x)
D = tempfile.mkdtemp(); ISTEK = []
for f in os.listdir(KOK):
    if os.path.isfile(os.path.join(KOK, f)): shutil.copy(os.path.join(KOK, f), D)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
    def send_response(s, code, *a):
        if s.path in ('/', '/index.html'): ISTEK.append(code)
        super().send_response(code, *a)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=D)); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
h = hashlib.sha1(open(os.path.join(KOK, 'index.html'), 'rb').read()).hexdigest()[:10]; ok('sw.js sürümü güncel', f"deutsch-{h}'" in open(os.path.join(KOK, 'sw.js'), encoding='utf8').read(), h)
G = {}; GET = []; YAZ = []
def gh(r):
    q = r.request; p = q.url.split('api.github.com')[1]; H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*,Authorization', 'Access-Control-Allow-Methods': '*', 'Access-Control-Expose-Headers': 'ETag'}
    if q.method == 'OPTIONS': return r.fulfill(status=204, headers=H)
    if p.startswith('/gists?'): return r.fulfill(headers=H, json=[{'id': k, **v} for k, v in G.items()])
    if q.method == 'POST': G['g1'] = {'description': q.post_data_json['description'], 'files': q.post_data_json['files']}; return r.fulfill(status=201, headers=H, json={'id': 'g1', **G['g1']})
    g = G['g1']
    if q.method == 'PATCH': YAZ.append(1); g['files'].update(q.post_data_json['files'])
    t = '"' + hashlib.md5(json.dumps(g).encode()).hexdigest() + '"'
    if q.method == 'GET':
        same = q.headers.get('if-none-match') == t; GET.append(304 if same else 200)
        if same: return r.fulfill(status=304, headers={**H, 'ETag': t})
    r.fulfill(headers={**H, 'ETag': t}, json={'id': 'g1', **g})
def cihaz(b, ag=True, **k):
    cx = b.new_context(viewport={'width': 430, 'height': 932}, has_touch=True, is_mobile=True, locale='tr-TR', **k)
    if ag: cx.route('https://api.github.com/**', gh) # yönlendirme tarayıcı önbelleğini kapatır, o yüzden isteğe bağlı
    g = cx.new_page(); g.on('pageerror', lambda e: ok('hata yok', False, str(e)[:300])); g.goto(U); g.wait_for_function("typeof H==='object'"); return cx, g
with sync_playwright() as p:
    b = p.chromium.launch(); cx, g = cihaz(b, service_workers='block'); E = g.evaluate; w = g.wait_for_timeout
    kotu = E("""()=>{const bad=[],see=(e,it,k)=>{if(!e){bad.push([k,it.id,'boş']);return}if(e.t==='mc'){if(!e.opts.includes(e.ans))bad.push([k,it.id,'cevap şıklarda yok']);if(new Set(e.opts).size!==e.opts.length)bad.push([k,it.id,'aynı şık iki kez',e.opts.join('|')]);if(e.opts.length<2)bad.push([k,it.id,'tek şık']);if(/undefined|NaN/.test(JSON.stringify(e)))bad.push([k,it.id,'undefined'])}
        if(e.t==='type'&&!judge(e.ans[0],e.ans[0],e.noun,e).ok)bad.push([k,it.id,'doğru cevap kabul edilmiyor'])};
      U.forEach(u=>S.done[u.id]=[true,true,true]);ALL.forEach(it=>kindsOf(it).forEach(k=>see(G[k](it),it,k)));U.forEach(u=>[0,1,2].forEach(l=>buildLesson(u,l).forEach(e=>{if(e.t==='order'&&!e.words.every(x=>e.bank.includes(x)))bad.push(['order',u.id,e.sa])})));
      const ids=new Set();ALL.forEach(i=>{if(ids.has(i.id))bad.push(['aynı kimlik',i.id]);ids.add(i.id)});return bad}""")
    ok('bütün kelimelerin soruları tutarlı', not kotu, [len(kotu), kotu[:8]])
    cift = E("""()=>{const bad=new Set(),az=new Set(),A=ALL.filter(x=>x.kind==='adj');ALL.filter(i=>i.kind!=='gram').forEach(it=>{const ay=ALL.filter(x=>x.id!==it.id&&same(x.tr,it.tr)),tr=new Set(ay.map(x=>x.tr).concat(it.tr)),de=new Set(ay.map(dn));
        for(let n=0;n<8;n++)for(const k of ['mcTr','mcDe',...(it.ex?['cloze']:[]),...(it.opp?['opp']:[])]){const e=G[k](it);if(e.opts.length!==4)az.add(it.id+' '+k);e.opts.filter(o=>o!==e.ans).forEach(o=>{if(k==='mcTr'?tr.has(o):k==='opp'?A.some(x=>x.de===o&&x.opp===it.de):k==='cloze'?ay.some(x=>x.de===o):de.has(o))bad.add(k+' '+it.id+' ~ '+o)})}});
      return[[...bad],[...az]]}""")
    ok('yanlış şıklardan hiçbiri de doğru değil', not cift[0], [len(cift[0]), cift[0][:8]]); ok('her soruda dört şık var', not cift[1], cift[1][:8])
    ok('eş anlamlı yazılınca kabul, dar anlamlısı ret', E("()=>{const y=(v,id)=>{const it=BYID.get(id),e=G.type(it);return judge(v,e.ans[0],e.noun,e).ok},b=d=>ALL.find(i=>i.de===d).id;return[y('das Angebot',b('Rabatt')),y('der Rabatt',b('Angebot')),y('der Student',b('Studentin'))].map(Number)}") == [1, 0, 0])
    ok('Türkçe klavyenin ı ve İ harfi kabul ediliyor', E("['ıch gehe','İch gehe'].every(v=>judge(v,'ich gehe',0,{}).ok)")); ok('yanlış yine yanlış', not E("judge('der Tür','die Tür',1,{}).ok"))
    r = E("()=>{ankiStart('A2');H.areveal();agrade(3);const lg=()=>AK().lg[DEV][today()].slice(),a=lg();aundo();const b=lg();H.areveal();agrade(1);const c=lg();H.aquit();return[a,b,c]}"); ok('geri alınan kart hatırlama yüzdesini bozmuyor', r == [[1, 1], [0, 0], [1, 0]], r)
    # eşitleme: ikinci bakışta bütün ilerleme yeniden inmez, değişince iner
    c2, t = cihaz(b, service_workers='block')
    for x in (g, t): x.evaluate("async()=>{C.gtok='iyi';C.gid=await gistFind();saveC();SB=GSB;READY=false;await GSB.pull(false);await push()}")
    g.evaluate("GSB.pull(false)"); w(300); g.evaluate("async()=>{await GSB.pull(false)}"); GET.clear(); g.evaluate("async()=>{await GSB.pull(false);await GSB.pull(false)}"); ok('değişmeyen ilerleme yeniden inmiyor', GET == [304, 304], GET)
    t.evaluate("async()=>{S.pin=['u7'];S.pint=Date.now();save();await push()}"); g.evaluate("GSB.pull(false)"); ok('öbür cihazdaki değişiklik geliyor', g.evaluate("(S.pin||[]).join()") == 'u7')
    g.evaluate("async()=>{addXp(7);await GSB.pull(false);await push()}"); t.evaluate("GSB.pull(false)"); ok('buradaki ilerleme gidiyor', t.evaluate("S.xp") == g.evaluate("S.xp") > 0, [t.evaluate("S.xp"), g.evaluate("S.xp")]); c2.close()
    GET.clear(); g.evaluate("async()=>{addXp(1);await push();await GSB.pull(false)}"); ok('kendi yazdığı yeniden inmiyor', 200 not in GET and GET, GET)
    YAZ.clear(); g.evaluate("()=>{ankiStart('A2')}")
    for _ in range(8): g.evaluate("()=>{H.areveal();agrade(3)}"); w(1300)
    n = len(YAZ); ok('kart çalışırken sürekli göndermiyor', n <= 1, n); g.evaluate("H.aquit()"); w(9000); ok('çalışma bitince gidiyor', len(YAZ) > n and not g.evaluate("dirty"), len(YAZ))
    ok('duran ses yeniden başlıyor', g.evaluate("async()=>{C.sound=true;beep(true);await actx.suspend();beep(true);await new Promise(r=>setTimeout(r,300));return actx.state}") == 'running'); cx.close()
    # internetsiz açılış, öbür uygulamalar, az veri
    cx, g = cihaz(b, False); g.evaluate("caches.open('okuyucu-x').then(c=>c.put('x',new Response('1')))"); g.wait_for_function("navigator.serviceWorker.controller"); g.wait_for_timeout(500); g.reload(); g.wait_for_timeout(600); ISTEK.clear(); g.reload(); g.wait_for_timeout(700); ok('açılışta sayfa yeniden inmiyor', ISTEK == [304], ISTEK)
    s = open(D + '/sw.js', encoding='utf8').read(); open(D + '/sw.js', 'w', encoding='utf8').write(re.sub(r"deutsch-\w+", 'deutsch-yeni', s, count=1)); i = open(D + '/index.html', encoding='utf8').read(); open(D + '/index.html', 'w', encoding='utf8').write(i.replace('<title>', '<meta name="yeni"><title>', 1))
    g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())"); g.wait_for_selector('#updb'); g.click('#updb'); g.wait_for_timeout(800); ok('güncelleme geliyor', g.evaluate("!!document.querySelector('meta[name=yeni]')")); ok('Okuyucu’nun dosyaları duruyor', g.evaluate("caches.has('okuyucu-x')"))
    srv.shutdown(); srv.server_close(); g.reload(); g.wait_for_function("typeof H==='object'"); ok('internetsiz açılıyor', True); cx.close(); b.close()
print('BAŞARISIZ' if fail else 'HEPSİ GEÇTİ'); sys.exit(bool(fail))
