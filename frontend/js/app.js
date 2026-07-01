/* ═══ Birthday Reminder — Core App JS ═══ */
/* Shared API client, navigation, theme, utilities */

const API = {
  async get(path) {
    const r = await fetch('/api/' + path);
    return r.json();
  },
  async post(path, body) {
    const r = await fetch('/api/' + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    return r.json();
  },
  async put(path, body) {
    const r = await fetch('/api/' + path, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    return r.json();
  },
  async del(path) {
    const r = await fetch('/api/' + path, { method: 'DELETE' });
    return r.json();
  },
  async upload(path, file) {
    const fd = new FormData();
    fd.append('file', file);
    const r = await fetch('/api/' + path, { method: 'POST', body: fd });
    return r.json();
  },
};

/* ═══ Utilities ═══ */
function $(sel) { return document.querySelector(sel); }
function $$(sel) { return document.querySelectorAll(sel); }

function initials(name) {
  return name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase();
}

function formatDate(bday) {
  const parts = bday.split('-');
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  if (parts.length === 3) return `${parseInt(parts[1])} ${months[parseInt(parts[2])-1]} ${parts[0]}`;
  return `${parseInt(parts[0])} ${months[parseInt(parts[1])-1]}`;
}

function daysLabel(days) {
  if (days === 0) return 'TODAY!';
  if (days === 1) return '1 day';
  return days + ' days';
}

function showToast(msg) {
  let t = $('#toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), 2500);
}

/* ═══ Theme ═══ */
function initTheme() {
  const saved = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme');
  const next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
  // Update icon
  const btn = $('.theme-btn');
  if (btn) btn.textContent = next === 'dark' ? '☀️' : '🌙';
}

/* ═══ Bottom Nav (shared) ═══ */
function renderNav(activePage) {
  const pages = [
    { id: 'index', icon: '🏠', label: 'Home' },
    { id: 'contacts', icon: '👥', label: 'Contacts' },
    { id: 'calendar', icon: '📅', label: 'Calendar' },
    { id: 'stats', icon: '📊', label: 'Stats' },
    { id: 'settings', icon: '⚙️', label: 'Settings' },
  ];
  const nav = document.createElement('nav');
  nav.className = 'bottomnav';
  nav.innerHTML = pages.map(p =>
    `<a href="/${p.id === 'index' ? '' : p.id + '.html'}" class="${p.id === activePage ? 'active' : ''}">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/></svg>
      <span>${p.label}</span>
    </a>`
  ).join('');
  document.body.appendChild(nav);
}

function renderAppbar(title) {
  const bar = document.createElement('div');
  bar.className = 'appbar';
  bar.innerHTML = `
    <h1>${title}</h1>
    <div class="appbar-actions">
      <button class="theme-btn" onclick="toggleTheme()">${document.documentElement.getAttribute('data-theme') === 'dark' ? '☀️' : '🌙'}</button>
    </div>
  `;
  document.body.prepend(bar);
}

// Init on every page
initTheme();