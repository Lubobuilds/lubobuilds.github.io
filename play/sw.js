const PREFIX='geo-empire:'+self.registration.scope+':',C=PREFIX+'221site1',F=["./", "flags_a.js", "flags_b.js", "i18n.js", "icons/icon-192.png", "icons/icon-512.png", "ill.js", "index.html", "leaders.js", "manifest.webmanifest", "map.js", "names.js"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith(PREFIX)&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});
