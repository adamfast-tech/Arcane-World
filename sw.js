// Hors ligne : les fichiers du jeu passent d'abord par le réseau, les gros fichiers (assets) d'abord par la réserve.
// Changer VERSION quand un fichier de assets/ change.
const VERSION = 'arcane-world-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(l => Promise.all(l.filter(k => k.startsWith('arcane-world-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET' || u.origin !== location.origin || q.headers.has('range')) return;
  const garde = r => { if (r.ok && r.status === 200) { const c = r.clone(); e.waitUntil(caches.open(VERSION).then(x => x.put(q, c)).catch(() => { })); } return r; };
  if (u.pathname.includes('/assets/')) e.respondWith(caches.match(q).then(r => r || fetch(q).then(garde)));
  else e.respondWith(fetch(q, { cache: 'no-cache' }).then(garde).catch(() => caches.match(q, { ignoreSearch: true }).then(r => r || Response.error())));
});
