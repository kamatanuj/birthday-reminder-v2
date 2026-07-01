/* Contacts page logic — CRUD, search, filter, reminders */

let currentContactId = null;

async function loadContacts() {
  const search = $('#searchInput').value;
  const cat = $('#catFilter').value;
  const contacts = await API.get(`contacts?search=${encodeURIComponent(search)}&category=${cat}`);
  const list = $('#contactList');

  if (!contacts.length) {
    list.innerHTML = '<div class="empty-state"><div class="icon">📭</div><div class="text">No contacts found. Tap + to add one.</div></div>';
    return;
  }

  list.innerHTML = contacts.map(c => `
    <div class="contact-item" onclick="editContact('${c.id}')">
      <div class="contact-avatar">${initials(c.name)}</div>
      <div class="contact-info">
        <div class="name">${c.name}</div>
        <div class="meta">${formatDate(c.birthday)} · ${c.category || 'Other'} ${c.phone ? '· ' + c.phone : ''}</div>
      </div>
      <div class="contact-days">
        <div class="days">${daysLabel(c.days_until)}</div>
      </div>
    </div>
  `).join('');
}

function openModal() {
  currentContactId = null;
  $('#modalTitle').textContent = 'Add Contact';
  $('#editId').value = '';
  $('#fName').value = '';
  $('#fBirthday').value = '';
  $('#fCategory').value = 'Family';
  $('#fPhone').value = '';
  $('#fLandline').value = '';
  $('#fTimezone').value = 'Asia/Kolkata';
  $('#fNotes').value = '';
  $('#remindersSection').style.display = 'none';
  $('#deleteBtn').style.display = 'none';
  $('#contactModal').classList.add('active');
}

async function editContact(id) {
  const c = await API.get(`contacts/${id}`);
  if (c.error) return;
  currentContactId = id;
  $('#modalTitle').textContent = 'Edit Contact';
  $('#editId').value = id;
  $('#fName').value = c.name;
  $('#fBirthday').value = c.birthday;
  $('#fCategory').value = c.category || 'Family';
  $('#fPhone').value = c.phone || '';
  $('#fLandline').value = c.landline || '';
  $('#fTimezone').value = c.timezone || 'Asia/Kolkata';
  $('#fNotes').value = c.notes || '';
  $('#remindersSection').style.display = 'block';
  $('#deleteBtn').style.display = 'inline-block';
  await loadReminders(id);
  $('#contactModal').classList.add('active');
}

function closeModal() {
  $('#contactModal').classList.remove('active');
}

async function saveContact() {
  const id = $('#editId').value;
  const data = {
    name: $('#fName').value.trim(),
    birthday: $('#fBirthday').value,
    category: $('#fCategory').value,
    phone: $('#fPhone').value.trim(),
    landline: $('#fLandline').value.trim(),
    timezone: $('#fTimezone').value,
    notes: $('#fNotes').value.trim(),
  };
  if (!data.name || !data.birthday) {
    showToast('Name and birthday are required');
    return;
  }
  if (id) {
    await API.put(`contacts/${id}`, data);
    showToast('Contact updated');
  } else {
    await API.post('contacts', data);
    showToast('Contact added');
  }
  closeModal();
  loadContacts();
}

async function deleteContact() {
  const id = $('#editId').value;
  if (!id) return;
  if (!confirm('Delete this contact and all their reminders?')) return;
  await API.del(`contacts/${id}`);
  showToast('Contact deleted');
  closeModal();
  loadContacts();
}

// ─── Reminders ─────────────────────────────────
async function loadReminders(contactId) {
  const reminders = await API.get(`reminders?contact_id=${contactId}`);
  const chips = $('#reminderChips');
  const icons = { telegram: '✈️', whatsapp: '💬', email: '📧' };
  const labels = { 0: 'On day', 1: '1d before', 3: '3d before', 7: '1w before' };
  if (!reminders.length) {
    chips.innerHTML = '<div style="color:var(--text2);font-size:0.8rem;">No reminders set — defaults to Telegram on the day</div>';
    return;
  }
  chips.innerHTML = reminders.map(r => `
    <span class="reminder-chip">
      <span class="channel-icon">${icons[r.channel] || '🔔'}</span>
      ${labels[r.lead_days] || r.lead_days + 'd before'}
      <span style="cursor:pointer;margin-left:4px;" onclick="deleteReminder('${r.id}', event)">✕</span>
    </span>
  `).join('');
}

async function addReminderToContact() {
  if (!currentContactId) return;
  const leadDays = parseInt($('#rLeadDays').value);
  const channel = $('#rChannel').value;
  await API.post('reminders', { contact_id: currentContactId, lead_days: leadDays, channel });
  showToast('Reminder added');
  loadReminders(currentContactId);
}

async function deleteReminder(id, event) {
  event.stopPropagation();
  await API.del(`reminders/${id}`);
  showToast('Reminder deleted');
  loadReminders(currentContactId);
}

// ─── Init: check URL for ?id= (from dashboard click) ──────────
(async function() {
  await loadContacts();
  const params = new URLSearchParams(window.location.search);
  const editId = params.get('id');
  if (editId) editContact(editId);
})();