const {test}=require("node:test");
const assert=require("node:assert/strict");
const {launchBrowser}=require("./browser.cjs");
const {spawn}=require("node:child_process");
const path=require("node:path"), fs=require("node:fs");
const {pathToFileURL}=require("node:url");
test("Live verification center uses both solvers and preserves sketch; bilingual report",async()=>{
 const root=path.resolve(__dirname,"..");
 const child=spawn(process.env.PYTHON||"python3",[path.join(root,"linux/launch.py"),"--port","0","--no-browser"],{cwd:root,env:process.env});
 let browser;
 try {
  const origin=await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error("Host did not start")),20000);
    child.stdout.on("data",b=>{const m=String(b).match(/http:\/\/127\.0\.0\.1:\d+/);if(m){clearTimeout(timer);resolve(m[0]);}});
    child.on("exit",code=>{clearTimeout(timer);reject(Error("Host exited "+code));});
    child.on("error",reject);
  });
  browser=await launchBrowser();
  const page=await browser.newPage({viewport:{width:1366,height:850},acceptDownloads:true,reducedMotion:"reduce"});
  const errors=[];page.on("pageerror",e=>errors.push(e.message));
  await page.goto(origin+"/english.html");
  await page.click("#begin");
  const snapshot=()=>page.evaluate(()=>JSON.stringify([m,sel,view,ans.u,historyStack]));
  const before=await snapshot();
  await page.click('[data-cad-tab="learn"]');await page.click("#verification");
  await page.click("#verifyAll");
  await page.waitForFunction(()=>!document.getElementById("verifyAll").disabled && document.getElementById("verifyProgress").textContent.includes("finished"),{},{timeout:20000});
  const summary=await page.locator("#verifySummary").textContent();
  assert.match(summary,/Pass · 56/);assert.match(summary,/Fail · 0/);assert.match(summary,/Error · 0/);assert.match(summary,/Unsupported · 2/);
  const screens=process.env.MECHFEM_SCREENSHOTS;
  if(screens){fs.mkdirSync(screens,{recursive:true});await page.screenshot({path:path.join(screens,"MechFEM-Verification-English.png")});}
  const download=page.waitForEvent("download");await page.click("#verifyExport");
  const file=await download;const data=JSON.parse(fs.readFileSync(await file.path(),"utf8"));
  assert.equal(data.cases.length,9);assert.equal(data.counts.pass,56);
  assert.ok(data.cases.every(c=>c.results!==null));
  if(screens)fs.copyFileSync(await file.path(),path.join(screens,"verification-live-report.json"));
  const modelDownload=page.waitForEvent("download");await page.click("#verifyModel");
  const model=JSON.parse(fs.readFileSync(await (await modelDownload).path(),"utf8"));
  assert.equal(model.kind,"beam");assert.equal(model.nodes.length,2);
  await page.keyboard.press("Escape");assert.equal(await snapshot(),before);
  await page.click("#language");await page.waitForURL("**/studio.html");
  await page.click('[data-cad-tab="learn"]');await page.click("#verification");
  await page.click("#verifyAll");
  await page.waitForFunction(()=>!document.getElementById("verifyAll").disabled && document.getElementById("verifyProgress").textContent.includes("پایان یافت"),{},{timeout:20000});
  assert.match(await page.locator("#verifySummary").textContent(),/قبول · 56/);
  if(screens)await page.screenshot({path:path.join(screens,"MechFEM-Verification-Persian.png")});
  assert.deepEqual(errors,[]);
 }finally{if(browser)await browser.close();child.kill("SIGINT");}
});
test("Browser-only and compact Android composed UI report missing Python honestly",async()=>{
 const browser=await launchBrowser();
 try{
  for(const name of ["dist/Windows/ui/english.html","dist/Android/assets/ui/english.html"]){
   const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:"reduce"});
   await page.goto(pathToFileURL(path.resolve(__dirname,"..",name)).href);
   if(await page.locator("#begin").isVisible())await page.click("#begin");
   await page.click('[data-cad-tab="learn"]');await page.click("#verification");
   await page.click("#verifyAll");
   await page.waitForFunction(()=>!document.getElementById("verifyAll").disabled && document.getElementById("verifyProgress").textContent.includes("finished"));
   assert.match(await page.locator("#verifySummary").textContent(),/Pass · 28/);
   assert.match(await page.locator("#verifySummary").textContent(),/Unavailable · 28/);
   assert.match(await page.locator("#verifySummary").textContent(),/Unsupported · 2/);
   assert.ok(await page.locator("#verifyTable").isVisible());await page.close();
  }
 }finally{await browser.close();}
});
