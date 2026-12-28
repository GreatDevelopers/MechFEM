"use strict";
// Browser transport only: reuse the desktop UI and shared Python engine.
(() => {
  const handlers = new Set();
  let state="checking";
  const setState=value=>{state=value;window.dispatchEvent(new CustomEvent("mechfem-host-state",{detail:value}));};
  async function session(){
    const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),3000);
    try {
      const response=await fetch("/api/session",{credentials:"same-origin",cache:"no-store",
        headers:{"X-MechFEM-Session":"1"},signal:controller.signal});
      if(!response.ok)throw Error("session");
      const data=await response.json();
      if(data.apiVersion!==1||typeof data.token!=="string"||!data.token)throw Error("session");
      setState("local");return data;
    } catch(e){setState("offline");return null;}
    finally{clearTimeout(timer);}
  }
  window.mechfemCheckLocalHost=async()=>Boolean(await session());
  window.mechfemLocalHostAvailable=()=>state==="local";
  const destinations = {
    repo: "https://github.com/revengeramh/MechFEM",
    releases: "https://github.com/revengeramh/MechFEM/releases",
    issues: "https://github.com/revengeramh/MechFEM/issues",
    email: "mailto:amirmasoodhadi@gmail.com",
    telegram: "https://t.me/masterofanything",
  };
  function receive(data) { for (const fn of handlers) fn({data}); }
  window.chrome = window.chrome || {};
  window.chrome.webview = {
    addEventListener(type, fn) { if (type === "message") handlers.add(fn); },
    postMessage(payload) {
      if (payload && typeof payload === "object") {
        (async()=>{
          const local=await session();
          if(!local)return {error:"offline"};
          try {
            const response=await fetch("/api/solve",{
              method:"POST",credentials:"same-origin",cache:"no-store",
              headers:{"Content-Type":"application/json","X-MechFEM-Token":local.token},
              body:JSON.stringify(payload)
            });
            if(response.status===429)return {error:"busy"};
            const data=await response.json();
            return data&&typeof data==="object" ? data : {error:"invalid"};
          } catch(e){setState("offline");return {error:"offline"};}
        })().then(receive,()=>receive({error:"invalid"}));
      } else if (payload === "pdf") {
        // Browsers cannot tell whether the user saved or canceled the print dialog.
        window.print();
        window.pdfFinished(false);
        document.getElementById("reportMsg").textContent =
          document.documentElement.lang === "en" ?
            "Print dialog closed. Verify the PDF in your chosen destination." :
            "پنجره چاپ بسته شد؛ ذخیره فایل PDF را در مسیر انتخابی بررسی کنید.";
      } else if (payload === "checkUpdates" || payload === "downloadUpdate") {
        window.mechfemUpdateStatus?.({state:"unavailable"});
      } else if (Object.hasOwn(destinations, payload)) {
        window.open(destinations[payload], "_blank", "noopener,noreferrer");
      }
    },
  };
})();
