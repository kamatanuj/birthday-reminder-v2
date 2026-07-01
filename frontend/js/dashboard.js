/* Dashboard page logic */
(async function() {
  const contacts = await API.get('contacts');

  // Stats
  const now = new Date();
  let today = 0, week = 0, month = 0;
  const oneJan = new Date(now.getFullYear(), 0, 1);

  contacts.forEach(c => {
    const parts = c.birthday.split('-');
    const mm = parseInt(parts.length === 3 ? parts[1] : parts[0]);
    const dd = parseInt(parts.length === 3 ? parts[2] : parts[1]);
    const bdayThisYear = new Date(now.getFullYear(), mm - 1, dd);
    const diffDays = Math.floor((bdayThisYear - now) / 86400000);
    if (diffDays === 0 || (diffDays < 0 && diffDays > -1)) today++;
    if (diffDays >= 0 && diffDays <= 7) week++;
    if (bdayThisYear.getMonth() === now.getMonth()) month++;
  });

  $('#statToday').textContent = today;
  $('#statWeek').textContent = week;
  $('#statMonth').textContent = month;
  $('#statTotal').textContent = contacts.length;

  // Today's birthdays
  const todayList = contacts.filter(c => c.days_until === 0);
  $('#todayList').innerHTML = todayList.length
    ? todayList.map(c => contactCard(c, true)).join('')
    : '<div class="empty-state"><div class="icon">😴</div><div class="text">No birthdays today</div></div>';

  // Upcoming (next 30 days)
  const upcoming = contacts.filter(c => c.days_until > 0 && c.days_until <= 30).slice(0, 10);
  $('#upcomingList').innerHTML = upcoming.length
    ? upcoming.map(c => contactCard(c)).join('')
    : '<div class="empty-state"><div class="icon">📭</div><div class="text">No upcoming birthdays in 30 days</div></div>';

  function contactCard(c, isToday) {
    const ageStr = c.turning_age ? `Turning ${c.turning_age}` : '';
    return `
      <div class="contact-item" onclick="window.location.href='/contacts.html?id=${c.id}'">
        <div class="contact-avatar">${initials(c.name)}</div>
        <div class="contact-info">
          <div class="name">${c.name}</div>
          <div class="meta">${formatDate(c.birthday)} ${ageStr ? '· ' + ageStr : ''}</div>
        </div>
        <div class="contact-days">
          <div class="days" style="${isToday ? 'color:var(--accent)' : ''}">${daysLabel(c.days_until)}</div>
          <div class="lbl">${c.category || ''}</div>
        </div>
      </div>`;
  }
})();