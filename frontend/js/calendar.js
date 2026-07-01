/* Calendar page logic — month view with birthday markers */

let calDate = new Date();
let allContacts = [];

const monthNames = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const dayNames = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];

async function initCalendar() {
  allContacts = await API.get('contacts');
  renderCalendar();
}

function renderCalendar() {
  const year = calDate.getFullYear();
  const month = calDate.getMonth();
  $('#calMonthYear').textContent = `${monthNames[month]} ${year}`;

  // Build birthday map: { day: [contacts] }
  const bdayMap = {};
  allContacts.forEach(c => {
    const parts = c.birthday.split('-');
    const mm = parseInt(parts.length === 3 ? parts[1] : parts[0]);
    const dd = parseInt(parts.length === 3 ? parts[2] : parts[1]);
    if (mm === month + 1) {
      if (!bdayMap[dd]) bdayMap[dd] = [];
      bdayMap[dd].push(c);
    }
  });

  // Build grid
  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const prevMonthDays = new Date(year, month, 0).getDate();
  const today = new Date();

  let html = dayNames.map(d => `<div class="cal-day-name">${d}</div>`).join('');

  // Previous month trailing days
  for (let i = firstDay - 1; i >= 0; i--) {
    html += `<div class="cal-day other-month">${prevMonthDays - i}</div>`;
  }

  // Current month days
  for (let d = 1; d <= daysInMonth; d++) {
    const isToday = d === today.getDate() && month === today.getMonth() && year === today.getFullYear();
    const hasBday = bdayMap[d];
    html += `<div class="cal-day ${isToday ? 'today' : ''} ${hasBday ? 'has-birthday' : ''}" onclick="showDayBirthdays(${d})">${d}</div>`;
  }

  // Next month leading days
  const totalCells = firstDay + daysInMonth;
  const remaining = (7 - (totalCells % 7)) % 7;
  for (let d = 1; d <= remaining; d++) {
    html += `<div class="cal-day other-month">${d}</div>`;
  }

  $('#calGrid').innerHTML = html;

  // Show this month's birthdays list
  const monthBdays = allContacts.filter(c => {
    const parts = c.birthday.split('-');
    const mm = parseInt(parts.length === 3 ? parts[1] : parts[0]);
    return mm === month + 1;
  }).sort((a, b) => {
    const pa = a.birthday.split('-');
    const pb = b.birthday.split('-');
    return parseInt(pa.length === 3 ? pa[2] : pa[1]) - parseInt(pb.length === 3 ? pb[2] : pb[1]);
  });

  $('#calBirthdays').innerHTML = monthBdays.length
    ? `<div class="section-title">🎂 This Month (${monthBdays.length})</div>` + monthBdays.map(c => {
        const parts = c.birthday.split('-');
        const dd = parseInt(parts.length === 3 ? parts[2] : parts[1]);
        return `<div class="contact-item" onclick="window.location.href='/contacts.html?id=${c.id}'">
          <div class="contact-avatar">${initials(c.name)}</div>
          <div class="contact-info">
            <div class="name">${c.name}</div>
            <div class="meta">Day ${dd} · ${c.category || ''}</div>
          </div>
        </div>`;
      }).join('')
    : '<div class="empty-state"><div class="icon">📅</div><div class="text">No birthdays this month</div></div>';
}

function changeMonth(delta) {
  calDate.setMonth(calDate.getMonth() + delta);
  renderCalendar();
}

function showDayBirthdays(day) {
  const year = calDate.getFullYear();
  const month = calDate.getMonth() + 1;
  const matching = allContacts.filter(c => {
    const parts = c.birthday.split('-');
    const mm = parseInt(parts.length === 3 ? parts[1] : parts[0]);
    const dd = parseInt(parts.length === 3 ? parts[2] : parts[1]);
    return mm === month && dd === day;
  });
  if (matching.length) {
    showToast(matching.map(c => `🎂 ${c.name}`).join(', '));
  }
}

initCalendar();