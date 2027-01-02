/* Works out the bill for a chosen set of services. Used by plans.html and book.html.
   Needs SERVICES (id: name, kind, m = a month, o = one-time) and PLANS on the page. */
const SIZES = [[3, 'Below ₹5 Cr'], [6, '₹5–7 Cr'], [10, '₹7–13 Cr'], [20, '₹13–25 Cr'], [30, '₹25–40 Cr'], [60, '₹40 Cr and above']];
const YEAR_MONTHS = 10.5;   // 12 months paid in advance cost this many
const COMPANY_FEE = 5000;   // each extra company or GST number, a month
const rupee = (n) => '₹' + Math.round(n).toLocaleString('en-IN');
const planHas = (p) => p ? PLANS.slice(0, PLANS.indexOf(p) + 1).flatMap((x) => x.includes) : [];
const needsPlan = (id) => ['addon', 'planproject'].includes(SERVICES[id].kind);
const isProject = (id) => ['project', 'planproject'].includes(SERVICES[id].kind);

/* state: { size, s: [service ids], year: pay yearly, co: extra companies, want: id of the ready plan the visitor picked, if any } */
function bill(st) {
  const add = (ids, k) => ids.reduce((t, id) => t + SERVICES[id][k], 0);
  const own = Math.max(0, PLANS.indexOf(planFor(PLANS, st.size)));   // never a plan meant for a smaller business
  const ways = PLANS.slice(own).map((plan) => {
    const inside = planHas(plan), extra = st.s.filter((id) => !inside.includes(id));
    return { plan, inside, extra, month: plan.m + add(extra, 'm'), setup: plan.o + add(extra.filter((id) => !isProject(id)), 'o'), project: add(extra.filter(isProject), 'o') };
  });
  if (!st.s.some(needsPlan)) ways.unshift({ plan: null, inside: [], extra: st.s, month: add(st.s, 'm'), setup: add(st.s.filter((id) => !isProject(id)), 'o'), project: add(st.s.filter(isProject), 'o') });
  const first = (w) => w.month * 12 + w.setup + w.project;
  const min = PLANS.findIndex((p) => p.id === st.want), fit = ways.filter((w) => PLANS.indexOf(w.plan) >= min);   // the picked plan is the smallest we consider
  const cheap = fit.reduce((a, b) => first(b) < first(a) ? b : a), b = { ...cheap };
  const listed = add(st.s, 'm');
  b.companies = b.month ? st.co : 0;
  b.save = b.plan ? Math.max(0, listed - b.month) : 0;
  b.month += b.companies * COMPANY_FEE;
  b.yearly = b.month * YEAR_MONTHS;
  b.near = b.plan || !b.month ? null : ways.find((w) => w.plan && first(w) <= first(cheap) * 1.1) || null;   // a plan that gives more for almost the same money
  if (b.near) b.nearMore = first(b.near) - first(cheap);
  return b;
}

/* What is paid and when, in the order of the service agreement */
function dues(b, year) {
  const out = [], half = b.project / 2;
  if (b.setup || half) out.push(['Before work starts', b.setup + half, [b.setup && 'set-up', half && 'half the project fee'].filter(Boolean).join(' and ')]);
  if (half) out.push(['When the project is delivered', half, 'the other half']);
  if (b.month) out.push(['When your first service goes live', year ? b.yearly : b.month, year ? '12 months for the price of 10.5' : 'first month, in advance']);
  if (b.month) out.push([year ? 'Every year after that' : 'Every month after that', year ? b.yearly : b.month, '']);
  return out;
}

/* The plan travels between pages after the #, so it stays in the browser and can be shared as a link */
function packPlan(st) {
  return new URLSearchParams(Object.entries({ size: st.size, s: st.s.join(','), want: st.want || '', year: st.year ? 1 : '', co: st.co || '' }).filter((x) => x[1] !== '')).toString();
}
function readPlan(hash) {
  const q = new URLSearchParams(hash.replace(/^#/, ''));
  if (!q.has('size')) return null;
  const size = SIZES.some((x) => x[0] === +q.get('size')) ? +q.get('size') : 10;
  const s = [...new Set((q.get('s') || '').split(','))].filter((id) => Object.hasOwn(SERVICES, id) && !SERVICES[id].soon);
  return { size, s, want: PLANS.some((p) => p.id === q.get('want')) ? q.get('want') : '', year: q.get('year') === '1', co: Math.min(20, Math.max(0, parseInt(q.get('co'), 10) || 0)) };
}
function planText(st) {
  const b = bill(st), L = ['Turnover: ' + SIZES.find((x) => x[0] === st.size)[1]];
  if (b.plan) L.push(b.plan.name + ' plan');
  b.extra.forEach((id) => L.push((b.plan ? '+ ' : '') + SERVICES[id].name));
  if (b.companies) L.push('+ ' + b.companies + ' extra ' + (b.companies > 1 ? 'companies or GST numbers' : 'company or GST number'));
  if (b.month) L.push(st.year ? rupee(b.yearly) + ' a year, paid in advance' : rupee(b.month) + ' a month');
  if (b.setup) L.push(rupee(b.setup) + ' one-time set-up');
  if (b.project) L.push(rupee(b.project) + ' one-time project fee');
  return L.join('\n') + '\n(excluding GST)';
}
