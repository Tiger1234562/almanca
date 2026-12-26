# Lesen bölümü: sözlük, ayrılan fiiller, kelime durumu, kendi metinlerin (EPUB/TXT), eşitleme, internetsiz okuma.
# Çalıştır: python3 tests/lesen.py   (MOTOR=chromium|webkit)
import functools, http.server, io, os, re, shutil, sys, tempfile, threading, zipfile
from playwright.sync_api import sync_playwright
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); fail = 0
def ok(t, c, x=''):
    global fail; fail += not c; print('✓' if c else '✗', t, '' if c else x)
D = tempfile.mkdtemp()
for f in os.listdir(KOK):
    if os.path.isfile(os.path.join(KOK, f)): shutil.copy(os.path.join(KOK, f), D)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=D)); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
def epub():
    b = io.BytesIO(); z = zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED); z.writestr('mimetype', 'application/epub+zip', zipfile.ZIP_STORED)
    z.writestr('META-INF/container.xml', '<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/c.opf"/></rootfiles></container>')
    z.writestr('OEBPS/c.opf', '<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" xmlns:dc="http://purl.org/dc/elements/1.1/"><metadata><dc:title>Mein Büchlein</dc:title></metadata><manifest><item id="a" href="t/eins%20a.xhtml"/><item id="b" href="t/zwei.xhtml"/></manifest><spine><itemref idref="a"/><itemref idref="b"/></spine></package>')
    h = lambda t, p: f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>x</title><style>p{{}}</style></head><body><div><h1>{t}</h1>{p}</div><script>window.KOTU=1</script></body></html>'
    z.writestr('OEBPS/t/eins a.xhtml', h('Erstes Kapitel', '<p>Der Zug fährt um 8 Uhr ab. Dr. Müller steigt schnell ein.</p><p>„Halt!“, ruft er. &lt;b&gt;Text&lt;/b&gt;</p>')); z.writestr('OEBPS/t/zwei.xhtml', h('Zweites Kapitel', '<p>' + 'Das Haus ist sehr groß und alt. ' * 260 + '</p>')); z.close(); return b.getvalue()
with sync_playwright() as p:
    M = os.environ.get('MOTOR', 'chromium'); b = getattr(p, M).launch(**({'executable_path': os.environ['CHROME']} if os.environ.get('CHROME') else {})); H = []
    def cihaz(**k):
        cx = b.new_context(viewport={'width': 430, 'height': 932}, has_touch=True, locale='tr-TR', **k); g = cx.new_page(); g.on('pageerror', lambda e: H.append(str(e)[:300])); g.goto(U); g.wait_for_function("typeof H==='object'"); return cx, g
    cx, g = cihaz(service_workers='block'); E = g.evaluate; w = g.wait_for_timeout; E("lxLoad()"); ok('sözlük yükleniyor', E("!!LX&&LXW.size>15000"))
    # kelime → sözlük biçimi
    R = E("""()=>{const f=(s,w)=>{const x=anl(s,{}).find(y=>y.w===w);return x&&x.e?eName(x.e):null};return[
      ['Er ruft seine Oma an.','ruft','anrufen'],['Er ruft seine Oma an.','an','anrufen'],['Sie steigt aus und geht.','steigt','aussteigen'],['Er ruft laut.','ruft','rufen'],['Sie sieht aus dem Fenster.','sieht','sehen'],['Ich weiß es nicht.','weiß','wissen'],['Das Hemd ist weiß.','weiß','weiß'],
      ['Er ging in den alten Häusern umher.','ging','gehen'],['In den alten Häusern wohnt niemand.','Häusern','das Haus'],['Ich mag das Essen.','Essen','das Essen'],['Wir essen heute spät.','essen','essen'],['Der Zug blieb stehen.','blieb','stehen bleiben'],['Haben Sie Ihren Pass dabei?','Sie','Sie'],['Das ist eine größere Stadt.','größere','groß'],['Er hat ihn gestern angerufen.','angerufen','anrufen'],['Die Straße ist lang.','Straße','die Straße']].map(([s,w,z])=>[s,w,z,f(s,w)]).filter(r=>r[2]!==r[3])}"""); ok('kelimeler doğru sözlük biçimine bağlanıyor', not R, R)
    R = E("()=>{const x=anl('Wir kaufen eine Gartenlampe.',{})[3];return[eName(x.e),x.e.cmp]}"); ok('birleşik kelime tahmini', R[0] == 'die Gartenlampe' and 'Lampe' in R[1], R)
    R = E("HIK.flatMap(t=>t.s.flatMap((_,i)=>tkOf(t,i).filter(x=>!x.e||x.e.cmp&&x.w!=='Volkspark').map(x=>t.id+' '+x.w)))"); ok('hikâyelerde sözlüksüz kelime yok', not R, R)
    ok('hikâyeler tam', E("HIK.length===10&&HIK.every(t=>t.q.length===3&&t.q.every(q=>new Set(q[1]).size===4)&&t.s.every(s=>s[0]&&s[1]))"))
    # akış
    g.click('nav [data-t=lesen]'); g.click('[data-a=ropen][data-id=h2]'); g.wait_for_selector('.rtx .ww'); ok('okurken menü gizli, gri zemin', E("getComputedStyle(document.querySelector('nav')).display==='none'&&document.body.classList.contains('rdr')"))
    n = E("rdNew().length"); g.click('.rtx .ww.s1 >> nth=1'); id_ = E("kwId(WP.x)"); g.click('.rst [data-s="3"]'); ok('Biliyorum: renk gidiyor', E("rdNew().length") == n - 1 and E("id=>S.kw[id]%4", id_) == 3)
    g.click('.rtx .ww.s1 >> nth=1'); id2 = E("kwId(WP.x)"); g.click('[data-a=wadd]'); ok('Karta ekle: kart cümlesiyle geliyor, durum öğreniyorum', E("id=>{const m=Object.values(AK().my);return m.length===1&&m[0].x.includes('\\n')&&S.kw[id]%4===2}", id2))
    n = E("rdNew().length"); E("H.rall3()"); a = E("rdNew().length"); E("H.rund()"); ok('hepsini işaretle ve geri al', a == 0 and E("rdNew().length") == n, [n, a])
    E("window.scrollTo(0,rdMax()*.5)"); w(900); E("rtL=Date.now()-130e3;rtTouch()"); ok('okuma süresi ve XP', 125 < E("rtSum(()=>true)") < 140 and E("S.xp") == 2, [E("rtSum(()=>true)"), E("S.xp")])
    g.click('[data-a=rclose]'); w(200); ok('Kaldığın yer görünüyor', 'Kaldığın yer' in g.inner_text('#main')); g.click('.home .btn'); w(300); ok('kaldığı yerden açılıyor', E("window.scrollY/rdMax()") > .4)
    E("startTextQuiz('h2')"); [E("()=>{const e=cur();L.sel=e.opts.indexOf(e.ans);check();check()}") for _ in range(3)]; w(100); E("quit()"); w(200); ok('sorulardan sonra metne dönüyor', E("S.rd.h2.sc===100&&!!RD&&!!document.querySelector('.rtx')")); E("goBack()"); ok('geri tuşu kütüphaneye dönüyor', E("!RD&&tab==='lesen'"))
    r = E("()=>{const o=JSON.parse(JSON.stringify(S));o.kw={Haus:9e8,Koffer:4};o.rt={x:{'2026-01-01':{h1:60}}};const m=mergeS(S,o);return[m.kw.Haus,m.kw.Koffer>=4,m.rt.x['2026-01-01'].h1,Object.keys(m.rt).length,!!core(m).kw.Haus]}"); ok('eşitlemede kelimeler ve süre birleşiyor', r == [9e8, True, 60, 2, True], r)
    # kendi metni
    g.click('[data-a=radd]'); g.set_input_files('#rF', {'name': 'k.epub', 'mimeType': 'application/epub+zip', 'buffer': epub()}); g.wait_for_selector('.rtx'); t = g.inner_text('.rtx'); ok('EPUB açılıyor', 'Erstes Kapitel' in t and '„Halt!“, ruft er.' in t and '<b>Text</b>' in t and not E("window.KOTU"), t[:200])
    ok('cümleler doğru bölünüyor', E("RD.x.s.map(s=>s[0])")[:4] == ['Erstes Kapitel', 'Der Zug fährt um 8 Uhr ab.', 'Dr. Müller steigt schnell ein.', '„Halt!“, ruft er.'], E("RD.x.s.map(s=>s[0])")[:5]); ok('uzun bölüm parçalanıyor', E("RD.own.np") >= 3, E("RD.own.np"))
    g.click('[data-a=rgo][data-d="1"]'); w(900); g.reload(); g.wait_for_function("typeof H==='object'"); g.click('nav [data-t=lesen]'); w(500); g.click('.home .btn'); g.wait_for_selector('.rtx'); ok('kitap ve sayfa kapanınca kalıyor', E("RD.p") == 1, E("RD.p"))
    E("H.rclose()"); g.click('[data-a=radd]'); g.set_input_files('#rF', {'name': 'x.txt', 'mimeType': 'text/plain', 'buffer': 'Die Tür ist grün.\n\nEr schließt sie ab.'.encode('cp1252')}); g.wait_for_selector('.rtx'); ok('eski kodlamalı TXT', 'Tür ist grün' in g.inner_text('.rtx')); g.click('[data-a=rdel]'); g.click('[data-a=rdel]'); w(300); ok('silme', E("OWN.length") == 1)
    g.click('[data-a=radd]'); g.set_input_files('#rF', {'name': 'x.epub', 'mimeType': 'application/epub+zip', 'buffer': b'PK bozuk'}); w(300); ok('bozuk dosyada düzgün uyarı', 'EPUB' in g.inner_text('#rM'), g.inner_text('#rM')); cx.close()
    if M == 'chromium': # internetsiz
        cx, g = cihaz(); g.wait_for_function("navigator.serviceWorker.controller"); g.wait_for_function("caches.open('deutsch-sozluk').then(c=>c.keys()).then(k=>k.length===1)"); srv.shutdown(); srv.server_close(); g.reload(); g.wait_for_function("typeof H==='object'"); g.click('nav [data-t=lesen]'); g.click('[data-a=ropen][data-id=h1]'); g.wait_for_function("!!LX"); ok('internetsiz hikâye ve sözlük', g.evaluate("!!document.querySelector('.rtx .s1')")); cx.close()
    ok('hata yok', not H, H[:3]); b.close()
print('BAŞARISIZ' if fail else 'HEPSİ GEÇTİ'); sys.exit(bool(fail))
