// Deutsch PWA – çevrimdışı önbellek. Aynı adreste Oynatıcı ve Okuyucu da var: yalnız 'deutsch-' ile başlayan eski kopyalar silinir.
const V='deutsch-c689fafad3';
const ASSETS=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(ASSETS.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('deutsch-')&&k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const req=e.request,u=new URL(req.url);
  if(req.method!=='GET'||u.origin!==location.origin)return;
  if(req.mode==='navigate'){
    // Önce önbellek (otobüste anında açılsın), arkada güncelle
    // 'no-cache': sunucuya "değişti mi" diye sorar, değişmediyse sayfa yeniden inmez
    const net=fetch(req,{cache:'no-cache'}).then(async r=>{if(r.ok&&!r.redirected){const c=await caches.open(V),o=await c.match('./index.html'),t=r.headers.get('etag');if(!o||!t||o.headers.get('etag')!==t)await c.put('./index.html',r.clone())}return r}).catch(()=>null);
    e.waitUntil(net);
    e.respondWith(caches.match('./index.html').then(hit=>hit||net.then(r=>r||new Response('Çevrimdışı',{status:503}))));return}
  e.respondWith(caches.match(req).then(hit=>hit||fetch(req).then(r=>{if(r.ok){const cp=r.clone();caches.open(V).then(c=>c.put(req,cp))}return r})))});
