// Deutsch PWA – çevrimdışı önbellek
const V='deutsch-xdafccfa58c';
const ASSETS=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./icon-maskable-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(ASSETS.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const req=e.request,u=new URL(req.url);
  if(req.method!=='GET'||u.origin!==location.origin)return;
  if(req.mode==='navigate'){
    // Önce önbellek (otobüste anında açılsın), arkada güncelle
    const net=fetch(req,{cache:'no-store'}).then(r=>{if(r.ok){const cp=r.clone();caches.open(V).then(c=>c.put('./index.html',cp))}return r}).catch(()=>null);
    e.waitUntil(net);
    e.respondWith(caches.match('./index.html').then(hit=>hit||net.then(r=>r||new Response('Çevrimdışı',{status:503}))));return}
  e.respondWith(caches.match(req).then(hit=>hit||fetch(req).then(r=>{if(r.ok){const cp=r.clone();caches.open(V).then(c=>c.put(req,cp))}return r})))});
