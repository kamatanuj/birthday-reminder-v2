/* Settings page logic — load/save config, import/export */

(async function() {
  const s = await API.get('settings');
  $('#tgToken').value = s.telegram_bot_token === '***masked***' ? '' : (s.telegram_bot_token || '');
  $('#tgToken').placeholder = s.telegram_bot_token ? '***masked*** (leave blank to keep)' : '123456:ABC-DEF...';
  $('#tgChatId').value = s.telegram_chat_id || '';
  $('#waPhoneId').value = s.whatsapp_phone_number_id || '';
  $('#waToken').value = s.whatsapp_access_token === '***masked***' ? '' : (s.whatsapp_access_token || '');
  $('#waToken').placeholder = s.whatsapp_access_token ? '***masked*** (leave blank to keep)' : 'EAAG...';
  $('#emailTo').value = s.email_to || '';
  $('#defTz').value = s.default_timezone || 'Asia/Kolkata';
  $('#defLeadDays').value = s.default_lead_days || '0,1,7';
  $('#aiToggle').checked = s.ai_enabled === 'true';
})();

async function saveSettings() {
  const data = {
    telegram_chat_id: $('#tgChatId').value.trim(),
    whatsapp_phone_number_id: $('#waPhoneId').value.trim(),
    email_to: $('#emailTo').value.trim(),
    default_timezone: $('#defTz').value,
    default_lead_days: $('#defLeadDays').value,
    ai_enabled: $('#aiToggle').checked ? 'true' : 'false',
  };
  // Only send tokens if user typed new values
  const tg = $('#tgToken').value.trim();
  const wa = $('#waToken').value.trim();
  if (tg) data.telegram_bot_token = tg;
  if (wa) data.whatsapp_access_token = wa;

  await API.post('settings', data);
  showToast('Settings saved');
}

function exportData(type) {
  window.location.href = `/api/io/export/${type}`;
}

async function importData(type, file) {
  if (!file) return;
  const result = await API.upload(`io/import/${type}`, file);
  showToast(`Imported ${result.imported} contacts`);
}