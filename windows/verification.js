"use strict";
(() => {
  const d=panel("verificationDialog",T("مرکز صحت‌سنجی مهندسی","Engineering verification center"));
  const label = c => en ? c.en : c.fa;
  const statuses={pass:T("قبول","Pass"),fail:T("رد","Fail"),error:T("خطای حل","Error"),
    unsupported:T("پشتیبانی نمی‌شود","Unsupported"),unavailable:T("در دسترس نیست","Unavailable"),
    pending:T("اجرا نشده","Not run")};
  let runs=new Map(), busy=false;
  function element(tag,text,cls) {
    const n=document.createElement(tag); if(text!==undefined)n.textContent=text;
    if(cls)n.className=cls; return n;
  }
  function assess(metric,actual,status) {
    const limit=metric.atol+metric.rtol*Math.abs(metric.ref);
    if(status||!Number.isFinite(actual))return {actual:null,reference:metric.ref,absoluteError:null,relativeError:null,limit,status:status||"error"};
    const absoluteError=Math.abs(actual-metric.ref);
    return {actual,reference:metric.ref,absoluteError,relativeError:metric.ref===0?null:absoluteError/Math.abs(metric.ref),limit,status:absoluteError<=limit?"pass":"fail"};
  }
  function browserCase(c) {
    const prior=lastStructure;
    try {
      const out=c.mode==="static"?solve(JSON.parse(JSON.stringify(c.model))):null;
      return c.metrics.map(m=>{
        if(!m.browser)return assess(m,null,"unsupported");
        let v;
        if(m.key==="reaction")v=out.R[m.index*3+m.component];
        if(m.key==="displacement")v=out.u[m.index*3+m.component]*(m.component<2?1000:1);
        if(m.key==="axial")v=out.members[m.index].N;
        if(m.key==="peak_stress")v=out.peaks.stress;
        return assess(m,v);
      });
    } catch(e) {return c.metrics.map(m=>assess(m,null,m.browser?"error":"unsupported"));}
    finally {lastStructure=prior;}
  }
  async function pythonCase(c) {
    const missing=(unavailable=false)=>c.metrics.map(m=>assess(m,null,m.python?(bridge&&!unavailable?"error":"unavailable"):"unsupported"));
    if(!bridge)return missing();
    try {
      const r=await engine({action:"verification",case:c.id});
      if(r.case!==c.id||r.engine!=="python"||r.rows.length!==c.metrics.length)return missing();
      return r.rows.map((v,i)=>{
        const m=c.metrics[i];
        if(!m.python)return assess(m,null,"unsupported");
        if(v.status==="error")return assess(m,null,"error");
        return assess(m,v.actual);
      });
    }catch(e){return missing(e.code==="offline");}
  }
  function selected(){return VERIFICATION_CASES.find(c=>c.id===$("verifyCase").value);}
  function number(v){return v===null||v===undefined?"—":Math.abs(v)>0&&(Math.abs(v)<.0001||Math.abs(v)>=1e5)?v.toExponential(6):Number(v.toPrecision(8)).toString();}
  function summarise(){
    const counts={pass:0,fail:0,error:0,unsupported:0,unavailable:0,pending:0};
    for(const c of VERIFICATION_CASES)for(const e of ["browser","python"]){
      const rows=runs.get(c.id)?.[e];
      if(rows)for(const r of rows)counts[r.status]++;
      else for(const m of c.metrics)counts[m[e]?"pending":"unsupported"]++;
    }
    return counts;
  }
  function render() {
    const c=selected(), run=runs.get(c.id);
    $("verifyFormula").textContent=c.formula;
    $("verifyModelInfo").textContent=T("گره‌ها: ","Nodes: ")+c.model.nodes.length+" · "+T("اعضا: ","Members: ")+c.model.edges.length;
    const counts=summarise();
    const badges=$("verifySummary");badges.replaceChildren();
    for(const [key,value] of Object.entries(counts))badges.append(element("span",statuses[key]+" · "+value,"verifyBadge "+key));
    const table=$("verifyTable");table.replaceChildren();
    const header=element("tr");
    for(const x of [T("کمیت / واحد","Quantity / unit"),T("حل‌گر","Engine"),T("مرجع","Reference"),T("محاسبه","Computed"),T("خطای مطلق","Abs. error"),T("خطای نسبی %","Rel. error %"),T("حد خطا","Tolerance"),T("نتیجه","Result")])header.append(element("th",x));
    const head=element("thead");head.append(header);table.append(head);
    const body=element("tbody");
    c.metrics.forEach((m,i)=>{
      for(const [key,name] of [["browser","JavaScript"],["python","Python"]]){
        const v=run?.[key]?.[i]||assess(m,null,m[key]?"pending":"unsupported");
        const row=element("tr");row.dataset.status=v.status;
        for(const x of [label(m)+" ("+m.unit+")",name,number(v.reference),number(v.actual),number(v.absoluteError),v.relativeError===null?"—":number(v.relativeError*100),number(v.limit),statuses[v.status]])row.append(element("td",x));
        row.lastElementChild.className="verifyStatus "+v.status;body.append(row);
      }
    });
    table.append(body);
    $("verifyExport").disabled=!runs.size||busy;
    $("verifyRun").disabled=$("verifyAll").disabled=busy;
  }
  async function execute(cases){
    if(busy)return;
    busy=true;render();
    try {
      for(const c of cases){
        $("verifyProgress").textContent=T("در حال بررسی: ","Checking: ")+label(c);
        const browser=browserCase(c),python=await pythonCase(c);
        runs.set(c.id,{browser,python});render();
      }
      $("verifyProgress").textContent=T("اجرای آزمون‌های انتخاب‌شده پایان یافت؛ موارد خطا یا عدم پشتیبانی قبول محسوب نمی‌شوند.","Selected checks finished; errors and unsupported metrics do not count as passes.");
    }finally{busy=false;render();}
  }
  $("verification").onclick=()=>{
    if(!d.children.length){
      d.innerHTML=closeButton+'<h2>'+T("مرکز صحت‌سنجی مهندسی","Engineering verification center")+'</h2>'+
        '<p class="sub">'+T("آزمون زنده در برابر پاسخ تحلیلی مستقل از حل‌گر. این آزمون‌ها اعتبارسنجی تجربی یا گواهی طراحی نیستند.","Live checks against analytical references independent of the solver. These are not physical validation or design certification.")+'</p>'+
        '<div class="verifySummary" id="verifySummary" aria-live="polite"></div>'+
        '<div class="row verifyToolbar"><label>'+T("آزمون","Case")+' <select id="verifyCase"></select></label>'+
        '<button class="action" id="verifyRun">'+T("اجرای آزمون","Run case")+'</button><button id="verifyAll">'+T("اجرای همه","Run all")+'</button>'+
        '<button id="verifyModel">'+T("دریافت مدل","Download model")+'</button><button id="verifyExport" disabled>'+T("گزارش JSON","JSON report")+'</button></div>'+
        '<p id="verifyModelInfo"></p><div id="verifyFormula" dir="ltr"></div><p class="sub">'+T("شرط قبول: خطای مطلق ≤ تلرانس مطلق + تلرانس نسبی × قدر مطلق مرجع. برای مرجع صفر، خطای نسبی تعریف نمی‌شود.","Pass if absolute error ≤ absolute tolerance + relative tolerance × |reference|. Relative error is undefined for zero references.")+'</p>'+
        '<p id="verifyProgress" role="status"></p><div class="verifyTableWrap"><table id="verifyTable"></table></div>'+
        '<p class="sub">'+T("مرکز صحت‌سنجی مدل باز را تغییر نمی‌دهد. پوشش Python و JavaScript متفاوت است؛ فقط مقادیر ارائه‌شده سنجیده می‌شوند.","Verification does not change the open model. Python and JavaScript coverage differs; only listed quantities are checked.")+'</p>';
      for(const c of VERIFICATION_CASES){const option=element("option",label(c));option.value=c.id;$("verifyCase").append(option);}
      $("verifyCase").onchange=render;
      $("verifyRun").onclick=()=>execute([selected()]);
      $("verifyAll").onclick=()=>execute(VERIFICATION_CASES);
      $("verifyModel").onclick=()=>downloadFile("MechFEM-"+selected().id+".mfem",JSON.stringify(selected().model,null,2),"application/json");
      $("verifyExport").onclick=()=>downloadFile("MechFEM-verification.json",JSON.stringify({schemaVersion:1,appVersion:APP_VERSION,scope:"fixed analytical reference checks",counts:summarise(),cases:VERIFICATION_CASES.map(c=>({id:c.id,formula:c.formula,mode:c.mode,rho:c.rho,model:c.model,metrics:c.metrics,results:runs.get(c.id)||null}))},null,2),"application/json");
    }
    render();d.showModal();
  };
  // Small test seam: evaluate the real shared JavaScript solver without modifying the workspace.
  window.mechfemVerificationBrowserCase=browserCase;
})();
