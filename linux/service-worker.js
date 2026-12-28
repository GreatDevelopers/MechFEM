"use strict";
// Generated at composition: immutable shell assets only. Never cache requests
// or responses containing models, tokens, reports, drafts or solver results.
const PREFIX="mechfem-shell-";
const CACHE=PREFIX+"__CACHE_REVISION__";
const ASSETS=__PRECACHE_ASSETS__;
const allow=new Set(ASSETS);
self.addEventListener("install", event=>{
  event.waitUntil((async()=>{
    const cache=await caches.open(CACHE);
    await cache.addAll(ASSETS.map(path=>new Request(path,{cache:"reload",credentials:"same-origin"})));
  })());
});
self.addEventListener("activate",event=>{
  event.waitUntil((async()=>{
    for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);
    await self.clients.claim();
  })());
});
self.addEventListener("fetch", event=>{
  const req=event.request,u=new URL(req.url);
  // No API interception, no arbitrary requests, no runtime or model cache.
  if(req.method!=="GET"||u.origin!==self.location.origin||u.pathname.startsWith("/api/"))return;
  const path=u.pathname==="/"?"/studio.html":u.pathname;
  if(!allow.has(path))return;
  event.respondWith((async()=>{
    const cache=await caches.open(CACHE);
    const hit=await cache.match(path);
    if(hit)return hit;
    // A missing managed asset cannot be silently replaced with a mixed revision.
    return new Response("MechFEM offline shell is incomplete. Reconnect and reload the app.",{status:503,headers:{"Content-Type":"text/plain; charset=utf-8"}});
  })());
});
