"use strict";
// Only the packaged, offline WebView is granted access to native methods.
(() => {
  const host = window.AndroidMechFEM;
  if (!host) return;
  // Android 7–11 devices can still have an older System WebView. These
  // synchronous fallbacks are restricted to ordinary project data.
  // Legacy DOM methods used by our generated tables and result panels.
  function replaceChildrenCompat(...items){
    const fragment=document.createDocumentFragment();
    for(const item of items)fragment.appendChild(item instanceof Node?item:document.createTextNode(String(item)));
    while(this.firstChild)this.removeChild(this.firstChild);
    this.appendChild(fragment);
  }
  for(const proto of [Element.prototype,DocumentFragment.prototype]){
    if(!proto.replaceChildren)Object.defineProperty(proto,"replaceChildren",{configurable:true,writable:true,value:replaceChildrenCompat});
  }
  if(!document.getAnimations||!Element.prototype.getAnimations){
    const animations=new Set(),owners=new WeakMap(),nativeAnimate=Element.prototype.animate;
    const active=a=>a.playState!=="idle"&&a.playState!=="finished";
    if(!document.getAnimations)Object.defineProperty(Document.prototype,"getAnimations",{configurable:true,writable:true,value:function(){return [...animations].filter(active)}});
    if(!Element.prototype.getAnimations)Object.defineProperty(Element.prototype,"getAnimations",{configurable:true,writable:true,value:function(){return [...animations].filter(a=>owners.get(a)===this&&active(a))}});
    if(nativeAnimate)Element.prototype.animate=function(...args){
      const a=nativeAnimate.apply(this,args);animations.add(a);owners.set(a,this);
      const forget=()=>animations.delete(a);
      a.addEventListener("finish",forget,{once:true});a.addEventListener("cancel",forget,{once:true});
      return a;
    };
  }
  if (!Object.hasOwn) Object.defineProperty(Object, "hasOwn", {
    configurable:true,writable:true,value:(obj,key)=>Object.prototype.hasOwnProperty.call(obj,key)
  });
  if (!Array.prototype.at) Object.defineProperty(Array.prototype,"at",{
    configurable:true,writable:true,value:function(index){
      const size=Math.max(0,Math.trunc(Number(this.length))||0);
      let i=Math.trunc(Number(index))||0;if(i<0)i+=size;
      return i<0||i>=size?undefined:this[i];
    }
  });
  if (!window.structuredClone) window.structuredClone=function(data){
    const seen=new WeakMap();
    function copy(value){
      if(value===null||typeof value!=="object") {
        if(typeof value==="function"||typeof value==="symbol")throw new TypeError("Unsupported project data");
        return value;
      }
      if(seen.has(value))return seen.get(value);
      const proto=Object.getPrototypeOf(value);
      if(!Array.isArray(value)&&proto!==Object.prototype&&proto!==null)throw new TypeError("Unsupported project data");
      const out=Array.isArray(value)?new Array(value.length):Object.create(proto);
      seen.set(value,out);
      Object.keys(value).forEach(key=>Object.defineProperty(out,key,{enumerable:true,writable:true,configurable:true,value:copy(value[key])}));
      return out;
    }
    return copy(data);
  };

  const listeners = new Set();
  window.chrome = window.chrome || {};
  window.chrome.webview = {
    addEventListener(type, fn) { if(type === "message") listeners.add(fn); },
    postMessage(payload) {
      if (typeof payload === "object") host.message(JSON.stringify(payload));
      else if (payload === "pdf") host.print();
      else if (payload === "checkUpdates" || payload === "downloadUpdate")
        window.mechfemUpdateStatus?.({state:"error"});
      else if (["repo","releases","issues","email","telegram"].includes(payload)) host.contact(payload);
    },
  };
  window.mechfemMobileReceive = raw => {
    let data; try { data = JSON.parse(raw); } catch(e) { data = {error:"invalid"}; }
    for(const fn of listeners) fn({data});
  };
  window.mechfemMobilePrintFinished = ok => { if(document.getElementById("printReport"))window.pdfFinished(ok); };
  window.print = () => host.print();
  window.mechfemMobileSave = (name,text,mime,finish) => {
    const id="mobile-"+Date.now()+"-"+Math.random();
    if (finish) pendingDownloads.set(id,finish);
    const reader=new FileReader();
    reader.onerror=()=>window.projectFinished(id,false);
    reader.onload=()=>host.save(id,name,mime,String(reader.result).split(",")[1]);
    reader.readAsDataURL(new Blob([text],{type:mime}));
  };
})();
