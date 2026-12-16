/* Catálogo Casa Caramelo: funciona como app e abre mesmo sem internet.
   Página e lista de rações: busca sempre a versão nova; sem internet, usa a última salva.
   Fotos, fontes e ícones: usa a cópia salva e atualiza em segundo plano. */
var VERSAO = "cc-catalogo-v1";
var BASICO = ["/", "/index.html", "/racoes.json", "/manifest.webmanifest",
  "/assets/JustSans-Regular.woff", "/assets/JustSans-Bold.woff", "/assets/KetchupManis.woff",
  "/assets/logo-casa-caramelo.svg", "/assets/icon-192.png", "/assets/favicon-32.png"];

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(VERSAO).then(function (c) { return c.addAll(BASICO); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== VERSAO; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function redePrimeiro(req, chave) {
  return fetch(req).then(function (r) {
    if (r.ok) { var copia = r.clone(); caches.open(VERSAO).then(function (c) { c.put(chave || req, copia); }); }
    return r;
  }).catch(function () {
    return caches.match(chave || req, { ignoreSearch: true }).then(function (r) { return r || caches.match("/index.html"); });
  });
}
function salvoPrimeiro(e) {
  var req = e.request;
  return caches.match(req, { ignoreSearch: true }).then(function (salvo) {
    var rede = fetch(req).then(function (r) {
      if (r.ok) { var copia = r.clone(); caches.open(VERSAO).then(function (c) { c.put(req, copia); }); }
      return r;
    });
    if (salvo) { e.waitUntil(rede.catch(function () {})); return salvo; }
    return rede;
  });
}

self.addEventListener("fetch", function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  if (req.mode === "navigate") { e.respondWith(redePrimeiro(req, "/index.html")); return; }
  if (url.pathname === "/racoes.json" || url.pathname === "/index.html") { e.respondWith(redePrimeiro(req, url.pathname)); return; }
  if (url.pathname.indexOf("/img/") === 0 || url.pathname.indexOf("/assets/") === 0 || url.pathname === "/manifest.webmanifest") { e.respondWith(salvoPrimeiro(e)); }
});
