// The window on the PC is a page of a browser, and its address answers only while Third Hand runs. This file stays in the browser and
// answers in its place, so that an icon on the taskbar or a window that comes back after a restart never ends in an error. See away.html.
var page = 'AWAY.HTML';
addEventListener('install', function(event) {
  skipWaiting();
  // What the pages say to Third Hand while somebody plays goes straight there. Browsers that don't know this rule ask here first.
  if (event.addRoutes) event.waitUntil(event.addRoutes({condition: {urlPattern: '/api/*'}, source: 'network'}).catch(function() {}));
});
addEventListener('activate', function(event) { event.waitUntil(clients.claim()); });
addEventListener('fetch', function(event) {
  if (event.request.mode !== 'navigate') return;
  event.respondWith(fetch(event.request).then(function(answer) {
    if (new URL(event.request.url).pathname !== '/connect') return answer;
    // Another program can have this address now. Its own pages stay as they are, but the window of Third Hand isn't one of them.
    return answer.clone().text().then(function(text) {
      if (!/Third Hand|StageRig/.test(text)) throw answer;
      return answer;
    });
  }).catch(function() {
    return new Response(page, {headers: {'Content-Type': 'text/html; charset=utf-8'}});
  }));
});
