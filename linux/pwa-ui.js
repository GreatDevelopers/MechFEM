"use strict";
(() => {
  const box=document.createElement("section");box.id="pwaStatusCard";box.className="step";
  box.innerHTML='<h3>'+T("نسخه وب محلی","Local web app")+'</h3>'+
    '<p id="pwaMode" role="status"></p><p id="pwaCache" class="sub"></p>'+
    '<p class="sub">'+T("بدون میزبان محلی، رسم و تحلیل استاتیکی دوبعدی و آموزش در مرورگر قابل استفاده‌اند. تحلیل‌های پیشرفته، تبادل DXF و Abaqus و آزمون‌های Python به حل‌گر محلی نیاز دارند. هیچ مدل یا نتیجه‌ای به اینترنت ارسال نمی‌شود.","Without the local host, planar static sketching, analysis and learning run in the browser. Advanced analyses, DXF and Abaqus exchange, and Python checks require the local solver. No models or results are sent to the internet.")+'</p>'+
    '<div class="row"><button id="pwaReconnect">'+T("بررسی اتصال حل‌گر","Check solver connection")+'</button><button id="pwaInstall" hidden>'+T("نصب برنامه وب","Install web app")+'</button></div>'+
    '<p class="sub" id="pwaInstallHint">'+T("در مرورگر پشتیبان از منوی نصب برنامه یا افزودن به صفحه اصلی استفاده کنید.","In a supported browser use its Install app or Add to Home Screen menu.")+'</p>';
  supportPanel.append(box);
  const badge=document.createElement("span");badge.className="tag";badge.id="pwaBadge";$("kind").after(badge);
  function show(state){
    const connected=state==="local";
    const text=state==="checking"?T("در حال بررسی حل‌گر…","Checking solver…"):
      connected?T("حل‌گر محلی متصل است","Local solver connected"):T("آفلاین (فقط امکانات مرورگر)","Offline (browser features only)");
    badge.textContent=text;$("pwaMode").textContent=text;$("pwaMode").dataset.state=state;
    badge.title=T("برای توضیحات، پشتیبانی را باز کنید.","See Support for capability details.");
  }
  window.addEventListener("mechfem-host-state",e=>show(e.detail));
  const refresh=async()=>{show("checking");await window.mechfemCheckLocalHost();};
  $("pwaReconnect").onclick=refresh;
  addEventListener("online",refresh);addEventListener("offline",()=>show("offline"));
  addEventListener("focus",refresh);
  refresh();
  let deferred=null;
  addEventListener("beforeinstallprompt",event=>{event.preventDefault();deferred=event;$("pwaInstall").hidden=false;});
  $("pwaInstall").onclick=async()=>{if(!deferred)return;await deferred.prompt();await deferred.userChoice;deferred=null;$("pwaInstall").hidden=true;};
  addEventListener("appinstalled",()=>{$("pwaInstall").hidden=true;$("pwaInstallHint").textContent=T("برنامه نصب شد.","App installed.");});
  const cache=$("pwaCache");
  if("serviceWorker" in navigator){
    let ready=false;
    const complete=()=>{ready=true;cache.textContent=T("پوسته آفلاین آماده است. برای اجرای دوبعدی بعد از توقف میزبان، دوباره از همین نشانی استفاده کنید.","Offline shell ready. Reopen this same address for planar work after stopping the host.");};
    cache.textContent=T("در حال آماده‌سازی پوسته آفلاین…","Preparing offline shell…");
    navigator.serviceWorker.register("/service-worker.js",{scope:"/"})
      .then(()=>navigator.serviceWorker.ready).then(complete)
      .catch(()=>{if(!ready)cache.textContent=T("پوسته آفلاین آماده نشد؛ میزبان را باز نگه دارید.","Offline shell not ready; keep the local host running.");});
    if(navigator.serviceWorker.controller)complete();
  } else cache.textContent=T("مرورگر از پوسته آفلاین پشتیبانی نمی‌کند.","This browser does not support offline shell caching.");
})();
