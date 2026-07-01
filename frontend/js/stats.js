/* Stats page logic — charts, category breakdown, sent log */

(async function() {
  const contacts = await API.get('contacts');
  const reminders = await API.get('reminders');
  const sentLog = await API.get('settings/sent-log?limit=20');

  // Overview
  $('#totalContacts').textContent = contacts.length;
  $('#totalReminders').textContent = reminders.length;

  // Average age
  const ages = contacts.map(c => {
    const parts = c.birthday.split('-');
    if (parts.length === 3) {
      return new Date().getFullYear() - parseInt(parts[0]);
    }
    return null;
  }).filter(a => a !== null && a > 0 && a < 120);
  $('#avgAge').textContent = ages.length ? Math.round(ages.reduce((a, b) => a + b, 0) / ages.length) : '—';

  // Month distribution bar chart
  const monthCounts = Array(12).fill(0);
  contacts.forEach(c => {
    const parts = c.birthday.split('-');
    const mm = parseInt(parts.length === 3 ? parts[1] : parts[0]);
    monthCounts[mm - 1]++;
  });
  const maxCount = Math.max(...monthCounts, 1);
  const monthAbbr = ['J','F','M','A','M','J','J','A','S','O','N','D'];

  $('#monthChart').innerHTML = monthCounts.map((count, i) => {
    const h = (count / maxCount) * 140;
    return `<div class="bar-col">
      <div class="bar" style="height:${Math.max(h, 4)}px;">
        ${count > 0 ? `<span class="bar-count">${count}</span>` : ''}
      </div>
      <div class="bar-label">${monthAbbr[i]}</div>
    </div>`;
  }).join('');

  // Category breakdown
  const catCounts = {};
  contacts.forEach(c => {
    const cat = c.category || 'Other';
    catCounts[cat] = (catCounts[cat] || 0) + 1;
  });
  const catColors = ['var(--primary)', 'var(--accent)', 'var(--success)', 'var(--warning)', 'var(--danger)'];
  $('#categoryBreakdown').innerHTML = Object.entries(catCounts).map(([cat, count], i) => {
    const pct = Math.round((count / contacts.length) * 100);
    return `<div class="card" style="display:flex;align-items:center;gap:12px;">
      <div style="width:12px;height:12px;border-radius:50%;background:${catColors[i % catColors.length]};"></div>
      <div style="flex:1;font-weight:600;">${cat}</div>
      <div style="color:var(--text2);">${count} (${pct}%)</div>
    </div>`;
  }).join('') || '<div class="empty-state"><div class="text">No contacts</div></div>';

  // Sent log
  $('#sentLog').innerHTML = sentLog.length ? sentLog.map(s => `
    <div class="card" style="padding:10px 14px;margin-bottom:6px;">
      <div style="display:flex;justify-content:space-between;">
        <span style="font-weight:600;">${s.contact_name || 'Unknown'}</span>
        <span style="font-size:0.7rem;color:var(--text2);">${s.channel}</span>
      </div>
      <div style="font-size:0.75rem;color:var(--text2);margin-top:4px;">${s.sent_at}</div>
    </div>
  `).join('') : '<div class="empty-state"><div class="icon">📭</div><div class="text">No notifications sent yet</div></div>';
})();