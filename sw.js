/* 老站导航 Service Worker：霞鹜文楷字体持久化缓存（cache-first），页面 stale-while-revalidate。 */
const FONT_CACHE = "laozhan-font-v1";
const PAGE_CACHE = "laozhan-page-v1";

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => ![FONT_CACHE, PAGE_CACHE].includes(k)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  const isFont = url.hostname === "cdn.jsdelivr.net" && url.pathname.includes("lxgw-wenkai");
  if (isFont) {
    e.respondWith(
      caches.open(FONT_CACHE).then(async (cache) => {
        const hit = await cache.match(e.request);
        if (hit) return hit;
        const res = await fetch(e.request);
        if (res.ok || res.type === "opaque") cache.put(e.request, res.clone());
        return res;
      })
    );
    return;
  }
  if (e.request.mode === "navigate") {
    e.respondWith(
      caches.open(PAGE_CACHE).then(async (cache) => {
        const hit = await cache.match(e.request);
        const network = fetch(e.request).then((res) => {
          if (res.ok) cache.put(e.request, res.clone());
          return res;
        }).catch(() => hit);
        return hit || network;
      })
    );
  }
});
