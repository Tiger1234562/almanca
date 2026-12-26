import functools, http.server, os, random, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); fail = 0; SATIR = []
def ok(t, c, x=''):
    global fail; fail += not c; SATIR.append(f"{'✓' if c else '✗'} {t} {x}"); print(SATIR[-1], flush=True)
def coktu(t, e, tb):
    import traceback; traceback.print_exception(t, e, tb); ok('test yarıda kaldı', False, [traceback.extract_tb(tb)[0].lineno, str(e)[:500]]); bitir()
sys.excepthook = coktu
def bitir():
    if os.environ.get('GITHUB_ACTIONS'):
        for k, on in (('error', '✗'), ('notice', '✓')):
            L = [s[:900] for s in SATIR if s.startswith(on)]
            for i in range(0, len(L), 12): print(f"::{k} title=WebKit::" + '%0A'.join(s.replace('%', '%25').replace('\n', ' ') for s in L[i:i + 12]))
    print('BAŞARISIZ' if fail else 'HEPSİ GEÇTİ'); sys.exit(bool(fail))
def sun(d):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *a): pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start(); return f'http://127.0.0.1:{s.server_port}/'
INIT = "Object.defineProperty(navigator,'webdriver',{get:()=>true});window.addEventListener('unhandledrejection',e=>console.error('REJ '+(e.reason&&((e.reason.message||'')+' '+(e.reason.stack||''))||e.reason)))"
def telefon(p, url, **k):
    b = getattr(p, os.environ.get('MOTOR', 'webkit')).launch(); d = {**p.devices['iPhone 14 Pro Max'], 'viewport': {'width': 430, 'height': 932}, 'locale': 'tr-TR', **k}; d.pop('default_browser_type', None)
    cx = b.new_context(**d); cx.add_init_script(INIT); g = cx.new_page(); g.hata = []; g.ev = url
    g.on('pageerror', lambda e: g.hata.append('PE ' + str(e)[:250] + ' ' + str(getattr(e, 'stack', ''))[:300])); g.on('console', lambda m: g.hata.append(m.text[:500]) if m.text.startswith('REJ') else None); g.on('dialog', lambda x: x.dismiss()); g.goto(url); return b, cx, g
TASMA = """(()=>{const w=document.scrollingElement;if(w.scrollWidth<=document.documentElement.clientWidth+1)return 0;const L=[...document.querySelectorAll('body *')].map(e=>[e,e.getBoundingClientRect()]).filter(([e,r])=>r.width&&r.right>document.documentElement.clientWidth+1).sort((a,b)=>b[1].right-a[1].right).slice(0,60);
 const son=L.filter(([e])=>{for(let q=e.parentElement;q&&q!==document.body;q=q.parentElement){const o=getComputedStyle(q);if(/hidden|auto|scroll|clip/.test(o.overflowX))return false}return true});return w.scrollWidth+' '+son.slice(0,4).map(([e,r])=>e.tagName+'#'+e.id+'.'+String(e.className.baseVal??e.className)+' '+Math.round(r.left)+'-'+Math.round(r.right)+' '+getComputedStyle(e).position+' '+getComputedStyle(e).transform).join(' ; ')+(()=>{const x=w.scrollLeft;w.scrollLeft=200;const y=w.scrollLeft;w.scrollLeft=x;return ' | kayıyor: '+y})()})()"""
SEC = """s=>{const S='button,a,[role=button],[data-a],[data-id],[data-k],[data-c],[data-tab],[data-lib],.row,.card,input,textarea,select';const nm=e=>e.tagName+'#'+e.id+' '+(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,24);
 const L=[...document.querySelectorAll(S)].filter(e=>{if(e.disabled||e.type==='file'||/^https?:/.test(e.getAttribute('href')||'')||/^(install|bkdl|copy|gcon)$/.test(e.dataset.a||''))return false;const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;if(r.width<2||r.height<2||x<0||y<0||x>innerWidth||y>innerHeight)return false;const t=document.elementFromPoint(x,y);return t&&(t===e||e.contains(t))});
 if(!L.length)return'yok';let W={};try{W=JSON.parse(sessionStorage.__w||'{}')}catch(e){}L.sort((a,b)=>(W[nm(a)]||0)-(W[nm(b)]||0));const e=L[Math.floor(s[0]**3*L.length)],n=nm(e);W[n]=(W[n]||0)+1;sessionStorage.__w=JSON.stringify(W);
 if(e.tagName==='INPUT'&&e.type==='range'){e.value=+e.min+(e.max-e.min)*s[1];e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}
 else if(/INPUT|TEXTAREA/.test(e.tagName)&&!/checkbox|radio|button|color/.test(e.type)){e.focus();e.value=['sep','','<b>x</b>','42','İı'][Math.floor(s[1]*5)];e.dispatchEvent(new Event('input',{bubbles:true}))}else e.click();return n}"""
def tara(g, tohum, n):
    """Rastgele dokunur: yakalanmamış hata, 'undefined' yazısı ve yana taşan ekran arar."""
    random.seed(tohum); H = []; kotu = []; tas = {}
    for i in range(n):
        try:
            if i and i % 90 == 0: g.goto(g.ev); g.wait_for_timeout(900)
            if random.random() < .1: g.touchscreen.tap(random.randint(20, 410), random.randint(90, 840)); H.append('dokun')
            else: H.append(g.evaluate(SEC, [random.random() for _ in range(2)]))
            if H[-1] == 'yok': g.touchscreen.tap(215, 440)
            g.wait_for_timeout(random.choice([5, 25, 90]))
            if i % 6 == 0:
                t = g.evaluate("(document.body.innerText.match(/.{0,50}(\\bundefined\\b|\\[object|\\bNaN\\b).{0,40}/)||[''])[0]"); kotu += ['METİN ' + t] if t else []; o = g.evaluate(TASMA)
                if o: g.wait_for_timeout(600); o2 = g.evaluate(TASMA); tas[H[-1]] = [o, 'geçici' if not o2 else 'KALICI']
        except Exception as e:
            if 'destroy' in str(e) or 'navigat' in str(e): g.wait_for_timeout(900)
            else: kotu.append(str(e)[:200])
        kotu += g.hata; g.hata.clear()
        if kotu: break
    ok(f'rastgele dokunma {tohum}', not kotu, [len(H), len(set(H)), kotu[:2], H[-6:] if kotu else '']); ok(f'yana taşma yok {tohum}', not tas, list(tas.items())[:4])
with sync_playwright() as p:
    b, cx, g = telefon(p, sun(KOK), service_workers='block'); E = g.evaluate; w = g.wait_for_timeout; g.wait_for_function("typeof H==='object'"); w(500)
    for t in ('path', 'cards', 'lesen', 'prac', 'stats', 'set'): E("t=>H.tab({dataset:{t}})", t); w(250); ok(f'{t} sığıyor', not E(TASMA), E(TASMA))
    # her soru türü: ekrana sığıyor, doğru cevap kabul ediliyor, sonraki düğmesi görünür
    E("H.tab({dataset:{t:'path'}})"); r = E("""async()=>{const bek=ms=>new Promise(r=>setTimeout(r,ms)),bad=[],say={};for(let u=0;u<U.length;u+=9)for(let l=0;l<3;l++){startLesson(buildLesson(U[u],l),{mode:'lesson',uid:U[u].id,li:l});await bek(30);for(let i=0;i<L.ex.length;i++){const t=L.ex[i].t;if((say[t]=(say[t]||0)+1)>25)continue;L.i=i;L.checked=false;renderEx();document.getAnimations().forEach(a=>{try{a.finish()}catch(e){}});await bek(8);const w=document.getElementById('lesson');if(w.scrollWidth>document.documentElement.clientWidth+1)bad.push([U[u].id,l,i,t,'taşıyor',w.scrollWidth]);if(/undefined|NaN/.test(w.innerText))bad.push([U[u].id,l,i,t,'undefined'])}quit&&quit();await bek(20)}return[say,bad.slice(0,6),bad.length]}"""); ok('soru ekranları sığıyor', not r[2], r)
    ok('hata yok', not g.hata, g.hata[:3]); g.hata.clear()
    for s in range(1, 1 + int(os.environ.get("TUR", 3))): tara(g, s, 350)
    b.close()
bitir()
