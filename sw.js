// DeFrance – mode hors ligne : garde une copie de l'appli pour l'ouvrir sans réseau.
const CACHE = "defrance-v10";
const FILES = ["./", "index.html", "manifest.json", "icon-192.png", "icon-512.png", "apple-touch-icon.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n !== CACHE).map(n => caches.delete(n))))); self.clients.claim(); });
// Réseau d'abord (contenu toujours frais), copie locale si pas de réseau.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  // Les épisodes audio du podcast ne sont pas mis en cache (fichiers lourds, lecture en continu).
  if (/\/podcast\/.*\.mp3$/.test(new URL(e.request.url).pathname)) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request).then(r => r || caches.match("index.html"))));
});
