# Çalıştır: pip install playwright fsrs && python3 tests/zamanlayici.py   (MOTOR=webkit ile iPhone motorunda)
# Kart zamanlayıcı: resmî py-fsrs ile aynı mı, eski kartlar kayıpsız geçiyor mu, kişisel ayar gerçekten öğreniyor mu.
import os, random, sys, threading, functools, http.server
from datetime import datetime, timedelta, timezone
from playwright.sync_api import sync_playwright
from fsrs import Scheduler, Card, Rating, State
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); fail = 0
def ok(t, c, x=''):
    global fail; fail += not c; print('✓' if c else '✗', t, x, flush=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=KOK)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = getattr(p, os.environ.get('MOTOR', 'chromium')).launch(); g = b.new_context(viewport={'width': 430, 'height': 932}, service_workers='block', locale='tr-TR').new_page(); H = []; g.on('pageerror', lambda e: H.append(str(e)[:300]))
    g.goto(f'http://127.0.0.1:{srv.server_port}/'); g.wait_for_function("typeof H==='object'"); E = g.evaluate
    # 1) aynı tekrarlar, iki uygulama: S ve D aynı çıkmalı
    random.seed(4); T0 = datetime(2026, 1, 1, tzinfo=timezone.utc); enb = 0; ara = 0; n = 0
    for k in range(250):
        dr = random.choice([.8, .85, .9, .95]); sc = Scheduler(desired_retention=dr, enable_fuzzing=False); c = Card(); gun = 0; S = []; R = []
        for i in range(random.randint(2, 25)):
            gun += 0 if not i else random.choice([0, 0, 1, 2, 5, 13, 40, 200]); r = random.choices([1, 2, 3, 4], [2, 2, 6, 1])[0]; R.append([gun, r])
            c, _ = sc.review_card(c, Rating(r), T0 + timedelta(days=gun, seconds=i)) ; S.append([c.stability, c.difficulty, sc._next_interval(stability=c.stability)])
        J = E("([R,dr])=>{const f=fsrs(FW0);let m=null,o=[],q=0;R.forEach(([d,r],i)=>{m=f.step(m,r,i?d-q:0);q=d;o.push([m[0],m[1],f.ivl(m[0],dr)])});return o}", [R, dr])
        for x, y in zip(S, J): n += 1; enb = max(enb, abs(x[0] - y[0]) / x[0], abs(x[1] - y[1])); ara = max(ara, abs(x[2] - y[2]))
    ok('resmî FSRS-6 ile aynı S, D ve aralık', enb < 1e-6 and ara <= 1, [n, f'{enb:.1e}', ara])
    # 2) uygulamanın kart akışı: kaydedilen değer, geçmişten yeniden hesaplananla ve resmî akışla aynı
    r = E("""()=>{const bad=[];let k=0;const rnd=()=>(k=(k*16807+11)%2147483647)/2147483647;for(let c=0;c<400;c++){k=c*7919+3;let s=null,td=21000;const R=[];
      for(let i=0;i<14;i++){const g=1+Math.floor(rnd()*4);const bt=[1,2,3,4].map(q=>sched(s,q,0,td));const o=s;s=bt[g-1];R.push([td,g]);
        const L=sched(o,g,0,td);if(L.dd!==s.dd||L.due!==s.due)bad.push('düğmede yazan gün tutmuyor');
        if(o&&o.s==='r'&&!(bt[1].dd<bt[2].dd&&bt[2].dd<bt[3].dd))bad.push('Zor<İyi<Kolay değil '+[bt[1].dd-td,bt[2].dd-td,bt[3].dd-td]);
        const m=hRun(s,fw().f);if(Math.abs(m[0]-s.st)>.02*Math.max(1,s.st)*.05||Math.abs(m[1]-s.df)>.01)bad.push('geçmiş tutmuyor '+[m,s.st,s.df]);
        if(!(s.st>0&&s.df>=1&&s.df<=10)||(s.s==='r'?!(s.dd>td&&s.ivl===s.dd-td):!(s.due>0)))bad.push(JSON.stringify(s));td=s.s==='r'?s.dd+(rnd()<.3?Math.floor(rnd()*9):0):td}}
      return[...new Set(bad)].slice(0,5)}"""); ok('kart akışı tutarlı', not r, r)
    r = E("()=>{let s=null,td=21000,n=0;for(let i=0;i<600;i++){s=sched(s,i%7===3?1:3,0,td);if(s.s==='r')td=s.dd;n=Math.max(n,s.h.split('.').length)}const m=hRun(s,fw().f);return[n,s.h.length,Math.abs(m[0]/s.st-1)<.02]}"); ok('uzun geçmiş katlanıyor', r[0] <= 121 and r[2], r)
    # 3) eski (SM-2) kartlar: hedef %90 iken günü değişmez, hiçbir alan kaybolmaz
    r = E("""()=>{const td=aday(),a=AK();a.c={};for(let i=1;i<=60;i++)a.c['k:e'+i]={s:'r',ivl:i,ef:1.3+i%13/10,step:0,reps:4+i%5,lapses:i%3,fd:td-90,ld:td-i%i,dd:td-i%i+i,t:5};a.c['k:l']={s:'l',ivl:0,ef:2.5,step:1,reps:1,lapses:0,fd:td,ld:td,due:1,t:5};a.c['k:rl']={s:'rl',ivl:1,ef:2,step:0,reps:9,lapses:2,fd:td-50,ld:td-1,due:1,t:5};
      const bad=[];for(const k in a.c){const s=a.c[k],m=mem(s);if(s.s==='r'&&(Math.abs(m[0]-s.ivl)>.01||fw().f.ivl(m[0],.9)!==s.ivl))bad.push(k);for(const g of[1,2,3,4]){const n=sched(s,g,0,td);if(n.lapses!==s.lapses+(g===1&&s.s==='r'?1:0)||n.reps!==s.reps+1||n.fd!==s.fd||!(n.st>0))bad.push(k+' '+g);const m2=hRun(n,fw().f);if(Math.abs(m2[0]/n.st-1)>.02)bad.push('geçmiş '+k)}}
      const iyi=sched(a.c['k:e30'],3,0,td+30);return[bad,iyi.ivl]}"""); ok('eski kartlar aynı günde kalıyor, bilgisi korunuyor', not r[0] and r[1] > 30, r)
    r = E("()=>{let s=sched(null,4,0,21000);const o=Object.assign({},s,{reps:s.reps+1,ld:21009,ivl:20,ef:2.4,dd:21029});const m=mem(o),n=sched(o,3,0,21029);return[m[0],hParse(n.h).length,n.b[0]]}"); ok('eski sürümlü cihazda çalışılan kart doğru okunuyor', abs(r[0] - 20) < .01 and r[1] == 2, r)
    # 4) hedef değişince
    r = E("()=>{const a=AK(),td=aday(),once=Object.values(a.c).map(s=>s.dd),yuk=()=>Object.values(a.c).reduce((t,s)=>t+(s.s==='r'?1/s.ivl:0),0),y0=yuk();setTarget(.95);const y1=yuk();setTarget(.8);const y2=yuk();const t=Object.values(a.c).every(s=>s.t<=7);setTarget(.9);return[y0,y1,y2,t,Math.max(...Object.values(a.c).filter(s=>s.s==='r').map((s,i)=>Math.abs(s.ivl-(i+1))/(i+1)))]}"); ok('yüksek hedef daha sık, düşük hedef daha seyrek', r[1] > r[0] > r[2] and r[3], [round(x, 2) for x in r])
    # 5) günlere eşit dağılım
    r = E("()=>{AK().c={};LOAD=null;const td=aday();for(let i=0;i<120;i++){let s=sched(sched(null,3,0,td-40),3,0,td-40);for(let k=0;k<2;k++)s=sched(s,3,0,s.dd);AK().c['k:y'+i]=s;LOAD=null}const d={};Object.values(AK().c).forEach(s=>d[s.dd]=(d[s.dd]||0)+1);return Object.values(d)}"); ok('aynı gün öğrenilen 120 kart günlere yayılıyor', len(r) >= 5 and max(r) <= 40, r)
    # 6) kişisel ayar: unutma hızı farklı bir öğrenci
    SIM = """([N,gun,hiz,tohum])=>{let k=tohum;const rnd=()=>(k=(k*48271)%2147483647)/2147483647,w=FW0.slice();for(let i=0;i<4;i++)w[i]*=hiz;w[8]+=Math.log(hiz)*.35;w[4]+=1;const ger=fsrs(w),a=AK();a.c={};delete a.cfg.fsrsw;FWC=null;LOAD=null;const bas=aday()-gun;let n=0;
      for(let i=0;i<N;i++){const d0=bas+Math.floor(i/N*gun*.7);let s=null,m=null,td=d0,g=rnd()<.25?1:rnd()<.3?2:3;for(let q=0;q<60&&td<bas+gun;q++){if(s){const e=td-s.ld;if(e>0){const ok=rnd()<ger.R(e,m[0]);g=ok?(rnd()<.15?2:rnd()<.1?4:3):1;n++}else g=rnd()<.9?3:1}m=ger.step(m,g,s?td-s.ld:0);s=sched(s,g,0,td);s.t=1;if(s.s==='r')td=s.dd}LOAD={};if(s)a.c['k:s'+i]=s}return[n,w]}"""
    HATA = "w=>{const{o}=fitData(),q=fsrs(w),er=f=>{let e=0,k=0;o.forEach(c=>{let m=null,z=null;c.T.forEach((t,i)=>{if(i&&t>0){e+=Math.abs(f.R(t,m[0])-q.R(t,z[0]));k++}m=f.step(m,c.Y[i],t);z=q.step(z,c.Y[i],t)})});return e/k*100};return[er(fsrs(FW0)),er(fw().f)]}"
    for hiz, N, gun in ((.3, 300, 100), (.45, 400, 110), (3.5, 350, 120)):
        n, w = E(SIM, [N, gun, hiz, 77]); r = E("async()=>{const t=performance.now(),r=await fitMaybe(1);r.ms=performance.now()-t;return r}"); a, c = E(HATA, w)
        ok(f'unutma hızı x{hiz} olan öğrenciye uyum', r['good'] and c < a * .6, [f"{r['n']} tekrar", f'hatırlama tahmininde hata %{a:.1f} → %{c:.1f}', f"{r['ms']:.0f} ms"])
    y = [E(SIM, [260, 90, 1, s]) and E("fitMaybe(1)")['good'] for s in (5, 77, 901, 42, 8)]; ok('genel ayara zaten uyan öğrenci çoğunlukla olduğu gibi kalıyor', sum(y) <= 2, y)
    r = E("async()=>{const c=AK().cfg;delete c.fsrsw;const k=Object.keys(AK().c);k.slice(20).forEach(x=>delete AK().c[x]);return[await fitMaybe(),fitData().n]}"); ok('az veriyle öğrenmeye kalkmıyor', r[0] is None, r)
    # 7) eşitleme: iki cihaz, ping-pong yok
    r = E("()=>{const x=JSON.parse(JSON.stringify(S)),m=mergeS(S,x);const y=JSON.parse(JSON.stringify(S));y.ak.cfg.fsrs={dr:.85,t:Date.now()+9};const z=mergeS(S,y);return[canon(core(m))===canon(core(S)),z.ak.cfg.fsrs.dr,canon(core(mergeS(z,y)))===canon(core(z))]}"); ok('eşitleme kararlı, hedef öbür cihaza geçiyor', r == [True, .85, True], r)
    ok('hata yok', not H, H[:3]); b.close()
srv.shutdown(); print('BAŞARISIZ' if fail else 'HEPSİ GEÇTİ'); sys.exit(bool(fail))
