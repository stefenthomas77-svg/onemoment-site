/* ===== CONFIG: the only place to set the backend address, WhatsApp number and email ===== */
const CONFIG = {
  ENDPOINT: "https://script.google.com/macros/s/AKfycbwTLJ8bpCqyzM_oRsRyA5SD6GIqhNuS0dJhPwM7ZNXuBxpSI0vB73Y8WZdiC87VywA7wA/exec",
  WHATSAPP: "918793682975",
  EMAIL: "ishan.git12@gmail.com",
  SEND_SOURCE: true   // which post, ad or QR code brought the visitor; the backend saves it from version 3 and ignores it before that
};

/* Which post, ad or QR code brought this visitor: read from ?utm_source=…&utm_medium=…&utm_campaign=… and kept while they browse */
const OM_SOURCE = (() => {
  const q = new URLSearchParams(location.search);
  const parts = ['utm_source', 'utm_medium', 'utm_campaign'].map((k) => (q.get(k) || '').replace(/[^\w .-]/g, '').slice(0, 60));
  let v = parts.some(Boolean) ? parts.join(' / ') : '';
  try { if (v) sessionStorage.setItem('om_source', v); else v = sessionStorage.getItem('om_source') || ''; } catch (e) {}
  return v || 'direct';
})();

/* ₹ in the way owners read it */
function inr(x) {
  if (x >= 1e7) return '₹' + (x / 1e7).toFixed(2) + ' Cr';
  if (x >= 1e5) return '₹' + (x / 1e5).toFixed(1) + ' lakh';
  return '₹' + Math.round(x).toLocaleString('en-IN');
}
/* After the # so these answers stay in the browser and never reach a web server log */
function snapshotLink(params) { return 'snapshot.html#' + new URLSearchParams(params).toString(); }


/* The monthly plan that fits a turnover in ₹ Cr, or nothing below the smallest plan */
function planFor(plans, cr) { return plans.find((p) => cr >= p.from && (p.to === null || cr < p.to)); }

/* The WhatsApp button that stays in view */
function waFloat(page) {
  const w = document.getElementById('waFloat');
  if (!w || !/^\d{12}$/.test(CONFIG.WHATSAPP)) return;
  w.href = 'https://wa.me/' + CONFIG.WHATSAPP + '?text=' + encodeURIComponent('Hi, I am on your page "' + page + '" and have a question: ');
  w.hidden = false;
}
