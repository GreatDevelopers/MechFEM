"use strict";
(() => {
  // Native OCR and online recognition are not available in this local host.
  $("photo").onclick = () => {
    const dialog = $("photoDialog");
    dialog.replaceChildren();
    const p = document.createElement("p");
    p.textContent = T("تشخیص تصویر در نسخه وب آزمایشی لینوکس فعال نیست. از رسم یا ورود فایل مدل استفاده کنید.",
      "Image recognition is not available in this Linux candidate. Use sketching or model import.");
    dialog.innerHTML = closeButton;
    dialog.append(p);
    dialog.showModal();
  };
  $("updatePanel").hidden = true;
  const notice = document.createElement("p");
  notice.className = "sub";
  notice.textContent = T("نسخه آزمایشی وب محلی؛ OCR، تحلیل تصویر آنلاین و به‌روزرسانی خودکار فعال نیست. فایل‌ها را در مرورگر ذخیره کنید.",
    "Private local web candidate. Native OCR, online vision and automatic updates are unavailable. Save files through your browser.");
  supportPanel.append(notice);
  const badge = document.createElement("span");
  badge.className = "tag";
  badge.textContent = T("وب آزمایشی", "Web candidate");
  $("kind").after(badge);
  // Report only a download request, never invent a successful filesystem save.
  downloadFile = (name, value, mime) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([value], {type:mime}));
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  };
})();
