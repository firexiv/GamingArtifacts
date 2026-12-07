/* Path of Decisions II · offline support.
   The page shell, data, fonts and art are kept on the device after the first visit.
   Pages and data refresh in the background, so a new version shows on the next open. */
const CACHE = 'pd2-v0.4.1';
const SHELL = ['./', './index.html', './config.js', './js/local.js', './data/hub-data.js', './data/demo.js', './fonts/fonts.css', './manifest.json'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('pd2-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== self.location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(r, { ignoreSearch: true });
    const net = fetch(r).then(res => { if (res && res.ok) c.put(r, res.clone()); return res; }).catch(() => null);
    if (hit) { e.waitUntil(net); return hit; }
    return (await net) || new Response('Offline.', { status: 503, statusText: 'Offline' });
  }));
});
