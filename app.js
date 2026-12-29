const mapArt=`<svg viewBox="0 0 800 400" preserveAspectRatio="none" aria-hidden="true"><defs><pattern id="gridblocks" width="74" height="56" patternUnits="userSpaceOnUse" patternTransform="rotate(-10 400 200)"><rect x="7" y="7" width="59" height="41" rx="5" fill="#d5dcd3" stroke="#c8d2c8"/><rect x="13" y="12" width="21" height="13" rx="2" fill="#c9d2c7"/><rect x="39" y="12" width="19" height="26" rx="2" fill="#c9d2c7"/><path d="M13 34h21" stroke="#c4cfc2" stroke-width="7"/></pattern></defs><rect width="800" height="400" fill="#e5e9df"/><rect x="-100" y="-100" width="1000" height="600" fill="url(#gridblocks)"/><path d="M0 219 Q110 184 170 230 T300 320 L269 400 H0Z" fill="#c5dfbc"/><path d="M0 307 Q105 278 220 345" fill="none" stroke="#a9cda1" stroke-width="4"/><path d="M682 -20 Q610 80 685 164 T739 290 T700 430" stroke="#bad5df" stroke-width="66" fill="none"/><path d="M682 -20 Q610 80 685 164 T739 290 T700 430" stroke="#a9cbd9" stroke-width="43" fill="none"/><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M-20 155 L220 133 440 100 820 80 M-20 340 L220 281 440 218 820 175 M110 -20 L220 133 343 279 420 420 M356 -20 L440 100 520 224 590 420 M-20 250 L190 202 400 162 820 120" stroke="#c2c9c0" stroke-width="18"/><path d="M-20 155 L220 133 440 100 820 80 M-20 340 L220 281 440 218 820 175 M110 -20 L220 133 343 279 420 420 M356 -20 L440 100 520 224 590 420 M-20 250 L190 202 400 162 820 120" stroke="#faf8ed" stroke-width="13"/><path d="M-20 155 L220 133 440 100 820 80 M-20 340 L220 281 440 218 820 175" stroke="#e8d6a3" stroke-width="2"/></g><g fill="#5e7065" font-family="Segoe UI,Arial" font-size="12" font-weight="600"><text x="55" y="276">West Park</text><text x="285" y="119">Central Avenue</text><text x="455" y="203">Market St</text><text x="508" y="350">Station Road</text><text x="701" y="260" transform="rotate(65 701 260)">River</text></g></svg>`;
const statuses = {reported:'Reported', progress:'In progress', resolved:'Resolved'};
const types = ['Light not working','Flickering light','Daytime operation','Damaged pole','Exposed wiring'];
const $ = id => document.getElementById(id);
let user = null, reports = [], lastFocus = null, toastTimer, setupRequired = false;
function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function icon(id) { return `<svg class="ico" aria-hidden="true"><use href="#${id}"/></svg>`; }
function notify(message) {
  $('toast').textContent = message;
  $('toast').classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $('toast').classList.add('hidden'), 3500);
}
async function api(path, data) {
  const options = {credentials:'same-origin'};
  if (data !== undefined) {
    options.method = 'POST';
    options.headers = {'Content-Type':'application/json','X-CSRF-Token':user?.csrf || ''};
    options.body = JSON.stringify(data);
  }
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Request failed.');
  return result;
}
function showAuth(mode='user') {
  user = null; reports = [];
  $('shell').classList.add('hidden');
  $('auth').classList.remove('hidden');
  const setup = mode === 'setup';
  const register = mode === 'register' || setup;
  const admin = mode === 'admin';
  $('authPanel').innerHTML = `
    <div class="autheyebrow">ACCOUNT ACCESS</div>
    <h1>${setup ? 'Set up administrator' : register ? 'Create your account' : admin ? 'Admin sign in' : 'User sign in'}</h1>
    <p class="muted">${setup ? 'Create the first administrator account for this local portal.' : register ? 'Register to submit and track streetlight faults.' : admin ? 'Manage reports and maintenance updates.' : 'Sign in to report and track streetlight faults.'}</p>
    <div class="authtabs">
      <button data-auth="user" class="${mode==='user'?'selected':''}">User login</button>
      <button data-auth="admin" class="${admin?'selected':''}">Admin login</button>
      <button data-auth="register" class="${register?'selected':''}">Register</button>
    </div>
    ${setupRequired ? '<button class="linkbtn" data-auth="setup">Set up first admin account</button>' : ''}
    <form id="authForm" class="formgrid">
      <label>Username<input name="username" required minlength="3" maxlength="40" autocomplete="username" placeholder="Enter username"></label>
      <label>Password<input name="password" type="password" required minlength="10" maxlength="128" autocomplete="${register?'new-password':'current-password'}" placeholder="At least 10 characters"></label>
      ${register?'<label>Confirm password<input name="confirm" type="password" required autocomplete="new-password"></label>':''}
      <p id="authError" class="autherror" role="alert"></p>
      <button class="primary" type="submit">${setup?'Create admin account':register?'Create account':'Sign in'}</button>
    </form>`;
  $('authPanel').querySelectorAll('[data-auth]').forEach(b => b.onclick = () => showAuth(b.dataset.auth));
  $('authForm').onsubmit = async e => {
    e.preventDefault();
    const form = new FormData(e.target), password = form.get('password');
    if (register && password !== form.get('confirm')) { $('authError').textContent='Passwords do not match.'; return; }
    const submit = e.target.querySelector('button[type=submit]'); submit.disabled = true;
    try {
      await api(setup?'/api/setup-admin':register?'/api/register':'/api/login', {username:form.get('username'),password,role:admin?'admin':'user'});
      await start();
    } catch (err) { $('authError').textContent=err.message; submit.disabled=false; }
  };
}
async function start() {
  const result = await api('/api/me');
  setupRequired = result.setupRequired;
  if (!result.user) { showAuth(); return; }
  user = result.user;
  $('auth').classList.add('hidden');
  $('shell').classList.remove('hidden');
  $('accountName').textContent = user.username + ' · ' + (user.role==='admin'?'Admin':'User');
  $('sideRole').textContent = user.role==='admin'?'Administrator workspace':'Citizen workspace';
  $('newReport').classList.toggle('hidden', user.role==='admin');
  await refresh();
  view('dashboard');
}
async function refresh() {
  reports = (await api('/api/reports')).reports;
  render();
}
$('logout').onclick = async () => {
  try { await api('/api/logout', {}); showAuth(); }
  catch (err) { notify(err.message); }
};
const passwordButton = document.createElement('button');
passwordButton.className='secondary';
passwordButton.textContent='Password';
$('logout').before(passwordButton);
passwordButton.onclick=()=>{
  modal('Change password',`<form id="passwordForm" class="formgrid">
    <label>Current password<input name="current" type="password" required autocomplete="current-password"></label>
    <label>New password<input name="new" type="password" required minlength="10" maxlength="128" autocomplete="new-password"></label>
    <label>Confirm new password<input name="confirm" type="password" required autocomplete="new-password"></label>
    <button class="primary" type="submit">Update password</button></form>`);
  $('passwordForm').onsubmit=async e=>{
    e.preventDefault();
    const f=new FormData(e.target);
    if(f.get('new')!==f.get('confirm')){notify('Passwords do not match.');return;}
    try{await api('/api/password',{current:f.get('current'),new:f.get('new')});closeModal();notify('Password updated.');}
    catch(err){notify(err.message);}
  };
};
function date(t) { return new Date(t).toLocaleDateString(undefined,{month:'short',day:'numeric',year:'numeric'}); }
function pill(s) { return `<span class="pill ${s}"><i class="dot"></i>${statuses[s]}</span>`; }
function drawMap(id) {
  const el = $(id);
  el.innerHTML = mapArt+'<div class="maptag">DISTRICT 01 · SAMPLE MAP</div>';
  for (const r of reports) {
    const b = document.createElement('button');
    b.className='mapmarker marker-'+r.status;
    b.style.left=r.x+'%'; b.style.top=r.y+'%'; b.title=r.location;
    b.setAttribute('aria-label',r.id+' '+r.location); b.innerHTML='<span>!</span>';
    b.onclick=()=>openDetail(r.id); el.appendChild(b);
  }
}
document.querySelectorAll('.legend').forEach(el => el.innerHTML=Object.entries(statuses).map(([k,v])=>`<span><i class="dot marker-${k}"></i>${v}</span>`).join(''));
function rows(items) {
  return items.length ? items.map(r=>`<tr><td><strong>${esc(r.location)}</strong><div class="id">${esc(r.id)} · ${date(r.at)}</div></td><td>${esc(r.type)}</td><td class="priority ${esc(r.priority.toLowerCase())}">${esc(r.priority)}</td><td>${pill(r.status)}</td><td><button class="linkbtn" data-detail="${esc(r.id)}">Details</button></td></tr>`).join('') : '<tr><td colspan="5" class="empty">No reports yet.</td></tr>';
}
function render() {
  const sorted=[...reports].sort((a,b)=>b.at-a.at), count=s=>reports.filter(r=>r.status===s).length;
  const stats=[['Total reports',reports.length,'All recorded faults','blue','list'],['Reported',count('reported'),'Awaiting review','amber','alert'],['In progress',count('progress'),'Maintenance underway','purple','tool'],['Resolved',count('resolved'),'Completed repairs','green','check']];
  $('stats').innerHTML=stats.map(([label,n,note,c,i])=>`<div class="card stat"><div class="stathead">${label}<span class="staticon ${c}">${icon(i)}</span></div><div class="number">${n}</div><div class="statnote">${note}</div></div>`).join('');
  $('recentRows').innerHTML=rows(sorted.slice(0,5));
  $('activity').innerHTML=sorted.length?sorted.slice(0,3).map(r=>`<div class="activityitem"><div class="activityicon ${r.status==='reported'?'amber':r.status==='progress'?'purple':'green'}">!</div><div><strong>${esc(r.type)}</strong><p>${esc(r.location)}</p><p>${date(r.at)} · ${statuses[r.status]}</p></div></div>`).join(''):'<p class="empty">Reports will appear here.</p>';
  drawMap('smallMap'); drawMap('largeMap'); filterRows();
}
function filterRows() {
  const q=$('search').value.toLowerCase(), s=$('filter').value;
  $('allRows').innerHTML=rows(reports.filter(r=>(s==='all'||r.status===s)&&[r.id,r.location,r.type].join(' ').toLowerCase().includes(q)));
}
function view(v) {
  ['dashboard','reports','mapview'].forEach(x=>$(x).classList.toggle('hidden',x!==v));
  document.querySelectorAll('.nav').forEach(b=>b.classList.toggle('active',b.dataset.view===v));
  $('title').textContent={dashboard:'Streetlight dashboard',reports:'Fault reports',mapview:'Fault map'}[v];
  $('subtitle').textContent=user?.role==='admin'?'Review and manage reports from all users.':'Track your submitted streetlight faults and repairs.';
}
document.querySelectorAll('[data-view],[data-go]').forEach(b=>b.onclick=()=>view(b.dataset.view||b.dataset.go));
$('search').oninput=filterRows; $('filter').onchange=filterRows;
const overlay=$('overlay'), body=$('modalBody');
function modal(title, html) {
  lastFocus=document.activeElement; $('modalTitle').textContent=title; body.innerHTML=html;
  overlay.classList.remove('hidden');
  setTimeout(()=>(body.querySelector('input,select,button')||$('close')).focus(),0);
}
function closeModal() { overlay.classList.add('hidden'); if(lastFocus?.isConnected)lastFocus.focus(); }
$('close').onclick=closeModal; overlay.onclick=e=>{if(e.target===overlay)closeModal();};
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!overlay.classList.contains('hidden'))closeModal();});
$('newReport').onclick=()=>{
  modal('Report a streetlight fault',`<p class="muted">Enter the street and describe the issue.</p>
  <form id="reportForm" class="formgrid">
    <label>Street or landmark<input name="location" required maxlength="100" placeholder="e.g. Central Avenue, pole 12"></label>
    <label>Fault type<select name="type">${types.map(t=>`<option>${t}</option>`).join('')}</select></label>
    <label>Priority<select name="priority"><option>Low</option><option selected>Medium</option><option>High</option></select></label>
    <label>Details<textarea name="notes" rows="3" maxlength="600"></textarea></label>
    <label>Sample map area<select name="area"><option value="center">Central district</option><option value="west">West Park</option><option value="market">Market district</option><option value="station">Station area</option></select></label>
    <button class="primary" type="submit">Submit report</button>
  </form>`);
  $('reportForm').onsubmit=async e=>{
    e.preventDefault();
    const f=Object.fromEntries(new FormData(e.target));
    try {await api('/api/reports',f); await refresh(); closeModal(); notify('Report submitted.');}
    catch(err){notify(err.message);}
  };
};
function openDetail(id) {
  const r=reports.find(x=>x.id===id); if(!r)return;
  modal('Report '+r.id,`<div class="formgrid"><p><strong>${esc(r.location)}</strong><br><span class="muted">${date(r.at)} · ${esc(r.type)}</span></p>
    <p>${pill(r.status)} · <strong>${esc(r.priority)} priority</strong></p>
    <p class="muted">${esc(r.notes||'No additional details.')}</p>
    ${user.role==='admin'?`<form id="statusForm" class="formgrid"><label>Maintenance status<select name="status">${Object.entries(statuses).map(([k,v])=>`<option value="${k}" ${k===r.status?'selected':''}>${v}</option>`).join('')}</select></label><button class="primary" type="submit">Save status</button></form>`:'<p class="muted">Status is updated by an administrator.</p>'}</div>`);
  if(user.role==='admin') $('statusForm').onsubmit=async e=>{
    e.preventDefault();
    try {await api('/api/status',{id,status:new FormData(e.target).get('status')}); await refresh(); closeModal(); notify('Status updated.');}
    catch(err){notify(err.message);}
  };
}
document.addEventListener('click',e=>{const b=e.target.closest('[data-detail]');if(b)openDetail(b.dataset.detail);});

start().catch(err=>{showAuth(); $('authError').textContent=err.message || 'Unable to connect. Please try again.';});
