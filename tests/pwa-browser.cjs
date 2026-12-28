const {test}=require("node:test");
const assert=require("node:assert/strict");
const {launchBrowser}=require("./browser.cjs");
const {spawn}=require("node:child_process");
const path=require("node:path"), fs=require("node:fs");
function start(root,port=0){
  const portable=process.env.MECHFEM_PORTABLE_EXECUTABLE;
  const executable=portable||process.env.PYTHON||"python3";
  const args=[...(portable?[]:[path.join(root,"linux/launch.py")]),"--port",String(port),"--no-browser"];
  const env=portable?{HOME:process.env.MECHFEM_PORTABLE_HOME||"/tmp",PATH:"/usr/bin:/bin",LANG:"C.UTF-8"}:process.env;
  const child=spawn(executable,args,{cwd:portable?path.dirname(portable):root,env});
  const ready=new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error("Host did not start")),20000);
    child.stdout.on("data",b=>{const m=String(b).match(/http:\/\/127\.0\.0\.1:\d+/);if(m){clearTimeout(timer);resolve(m[0]);}});
    child.on("exit",code=>{clearTimeout(timer);reject(Error("Host exited "+code));});
    child.on("error",reject);
  });
  return {child,ready};
}
async function stop(child){
  if(child.exitCode!==null||child.signalCode!==null)return;
  await new Promise(resolve=>{child.once("exit",resolve);child.kill("SIGINT");});
}

test("Local installable shell: real server shutdown, offline reload, bilingual planar analysis and reconnect",async()=>{
 const root=path.resolve(__dirname,"..");
 let service=start(root),browser;
 try{
  const origin=await service.ready;
  browser=await launchBrowser();
  const context=await browser.newContext({viewport:{width:1366,height:850},acceptDownloads:true,reducedMotion:"reduce"});
  const page=await context.newPage();
  const errors=[],external=[];
  page.on("pageerror",err=>errors.push(err.message));
  page.on("request",r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(origin+"/"))external.push(r.url())});
  await page.goto(origin+"/english.html");
  if(await page.locator("#begin").isVisible())await page.click("#begin");
  await page.waitForFunction(()=>navigator.serviceWorker.controller!==null,{}, {timeout:30000});
  await page.waitForFunction(()=>window.mechfemLocalHostAvailable()===true);
  const proof=await page.evaluate(async()=>{
    const r=await fetch("/manifest.webmanifest"),m=await r.json();
    const cacheNames=await caches.keys(),cache=await caches.open(cacheNames.find(c=>c.startsWith("mechfem-shell-")));
    const keys=(await cache.keys()).map(x=>new URL(x.url).pathname);
    const shell=await (await cache.match("/studio.html")).text();
    return {m,keys,tokenEmbedded:shell.includes("mechfem-token"),ready:!!navigator.serviceWorker.controller};
  });
  assert.equal(proof.m.display,"standalone");assert.equal(proof.m.icons.length,2);
  assert.ok(proof.keys.includes("/studio.html")&&proof.keys.includes("/english.html"));
  assert.ok(proof.keys.every(k=>!k.startsWith("/api/")));
  assert.equal(proof.tokenEmbedded,false);assert.equal(proof.ready,true);
  // Real advanced engine while the host is running.
  const frequency=await page.evaluate(async()=>{replace(model("beam",[node(0,0,3),node(2,0,0,0,-10)],[bar(0,1)]));return (await engine({action:"modal",model:m,rho:7850})).hz[0];});
  assert.ok(frequency>0);
  await page.evaluate(()=>localStorage.setItem("mechfem.skipIntro","yes"));
  await stop(service.child);
  // No server process, no internet requirement. Re-open both cached pages.
  await page.reload({waitUntil:"domcontentloaded"});
  await page.waitForFunction(()=>document.querySelector("#pwaBadge").textContent.includes("Offline"));
  const value=await page.evaluate(()=>{replace(model("beam",[node(0,0,3),node(2,0,0,0,-10)],[bar(0,1)]));return ans.peaks.stress;});
  assert.ok(Math.abs(value-25)<1e-6);
  await page.click('[data-view="stress"]');
  assert.ok(await page.locator("#board line[data-stress-member]").count()>0);
  const offlineCode=await page.evaluate(async()=>{try{await engine({action:"modal",model:m,rho:7850});return "fake success";}catch(e){return e.code;}});
  assert.equal(offlineCode,"offline");
  await page.click('[data-cad-tab="learn"]');await page.click("#verification");
  await page.click("#verifyAll");
  await page.waitForFunction(()=>!document.getElementById("verifyAll").disabled && document.getElementById("verifyProgress").textContent.includes("finished"),{},{timeout:20000});
  assert.match(await page.locator("#verifySummary").textContent(),/Pass · 28/);
  assert.match(await page.locator("#verifySummary").textContent(),/Unavailable · 28/);
  await page.keyboard.press("Escape");
  const download=page.waitForEvent("download");await page.evaluate(()=>$("save").click());
  const file=await download;assert.equal(file.suggestedFilename(),"MechFEM.mfem");
  assert.equal(await file.failure(),null);
  await page.click("#language");await page.waitForURL("**/studio.html");
  await page.waitForFunction(()=>document.querySelector("#pwaBadge").textContent.includes("آفلاین"));
  assert.equal(await page.locator("html").getAttribute("lang"),"fa");
  assert.ok(Math.abs(await page.evaluate(()=>ans.peaks.stress)-25)<1e-6);
  const screenshots=process.env.MECHFEM_SCREENSHOTS;
  let persianFonts=[];
  if(screenshots){
    fs.mkdirSync(screenshots,{recursive:true});
    await page.evaluate(()=>document.fonts.ready);
    const cdp=await page.context().newCDPSession(page);
    await cdp.send("DOM.enable");await cdp.send("CSS.enable");
    const doc=await cdp.send("DOM.getDocument");
    const {nodeId}=await cdp.send("DOM.querySelector",{nodeId:doc.root.nodeId,selector:"#pwaBadge"});
    persianFonts=(await cdp.send("CSS.getPlatformFontsForNode",{nodeId})).fonts;
    if(process.env.MECHFEM_REQUIRE_NAZANIN==="1")assert.ok(persianFonts.some(f=>/nazanin/i.test(f.familyName)&&f.glyphCount>0));
    await page.screenshot({path:path.join(screenshots,"MechFEM-PWA-Persian-OFFLINE.png")});
    await page.evaluate(()=>$("support").click());
    await page.screenshot({path:path.join(screenshots,"MechFEM-PWA-Persian-Capabilities.png")});
    await page.keyboard.press("Escape");
  }
  const cacheAfter=await page.evaluate(async()=>{
    const key=(await caches.keys()).find(x=>x.startsWith("mechfem-shell-"));
    return (await (await caches.open(key)).keys()).map(x=>new URL(x.url).pathname).sort();
  });
  assert.deepEqual(cacheAfter,proof.keys.sort());
  // Restart on identical origin; fresh token acquired at runtime, never cached.
  service=start(root,Number(new URL(origin).port));assert.equal(await service.ready,origin);
  await page.evaluate(()=>$("support").click());await page.click("#pwaReconnect");
  await page.waitForFunction(()=>window.mechfemLocalHostAvailable()===true);
  await page.keyboard.press("Escape");
  const recovered=await page.evaluate(async()=> (await engine({action:"modal",model:m,rho:7850})).hz[0]);
  assert.ok(Math.abs(recovered-frequency)<1e-8);
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  if(screenshots)fs.writeFileSync(path.join(screenshots,"pwa-cache-proof.json"),JSON.stringify({cachedAssets:proof.keys,manifest:proof.m,tokenEmbedded:false,offlineStressMPa:value,modalHzBefore:frequency,modalHzAfter:recovered,offlineVerification:"28 pass; 28 unavailable; 2 unsupported",externalRequests:external,persianFonts},null,2));
 }finally{if(browser)await browser.close();await stop(service.child);}
});
