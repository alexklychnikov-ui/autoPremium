import '../style.css';
import './admin.css';

const API_BASE = '/api';
const TOKEN_KEY = 'admin_token';

function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

function authHeaders() {
  const t = getToken();
  return t ? { Authorization: `Bearer ${t}` } : {};
}

async function apiAuth(method, url, body) {
  const opts = { method, headers: { 'Content-Type': 'application/json', ...authHeaders() } };
  if (body) opts.body = JSON.stringify(body);
  const r = await fetch(`${API_BASE}${url}`, opts);
  const text = await r.text();
  let data = {};
  if (text) {
    try {
      data = JSON.parse(text);
    } catch (_) {
      if (!r.ok) data = { detail: r.status >= 500 ? `Ошибка сервера (${r.status})` : `Ошибка ${r.status}` };
    }
  }
  return { ok: r.ok, data, status: r.status };
}

async function checkAuth() {
  const { ok } = await apiAuth('GET', '/auth/me');
  return ok;
}

async function loadAdminsExist() {
  const { ok, data } = await apiAuth('GET', '/auth/admins-exist');
  return ok && data ? data.can_register : false;
}

function showLogin(canRegister) {
  document.getElementById('loginView').style.display = 'block';
  document.getElementById('panelView').style.display = 'none';
  document.getElementById('registerWrap').style.display = canRegister ? 'block' : 'none';
}

function showPanel() {
  document.getElementById('loginView').style.display = 'none';
  document.getElementById('panelView').style.display = 'block';
}

async function initAuth() {
  const token = getToken();
  if (!token) {
    const canRegister = await loadAdminsExist();
    showLogin(canRegister);
    return;
  }
  const valid = await checkAuth();
  if (!valid) {
    clearToken();
    const canRegister = await loadAdminsExist();
    showLogin(canRegister);
    return;
  }
  const { data } = await apiAuth('GET', '/auth/me');
  document.getElementById('adminName').textContent = data?.username || '';
  showPanel();
  loadLeads();
  loadConfigs();
}

async function doLogin(username, password) {
  const { ok, data } = await apiAuth('POST', '/auth/login', { username, password });
  if (ok) {
    setToken(data.access_token);
    document.getElementById('adminName').textContent = username;
    showPanel();
    loadLeads();
    loadConfigs();
    return null;
  }
  return data?.detail || 'Ошибка входа';
}

async function doRegister(username, password) {
  const { ok, data } = await apiAuth('POST', '/auth/register', { username, password });
  if (ok) {
    setToken(data.access_token);
    document.getElementById('adminName').textContent = username;
    showPanel();
    loadLeads();
    loadConfigs();
    return null;
  }
  const msg = typeof data?.detail === 'string' ? data.detail : (Array.isArray(data?.detail) ? data.detail[0]?.msg : null);
  return msg || 'Ошибка регистрации';
}

function formatDate(d) {
  if (!d) return '—';
  try {
    const dt = new Date(d);
    return isNaN(dt.getTime()) ? '—' : dt.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' });
  } catch (_) { return '—'; }
}

const ICON_EDIT = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>';
const ICON_DELETE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>';

function calcLeadScore(l) {
  let score = 0;
  const dl = (l.deadline || '').toLowerCase();
  const cm = (l.comments || '').toLowerCase();
  const hotWords = ['срочно', 'сегодня', 'завтра', 'немедленно', 'критично', 'приоритет', '3-5 дней', 'до пятницы', 'в течение недели', 'готовы к предоплате'];
  const coldWords = ['не срочно', 'когда будет', 'постоянное сотрудничество', 'следующем квартале', 'следующем году', 'прицениваюсь'];
  if (hotWords.some((w) => dl.includes(w) || cm.includes(w))) score += 40;
  else if (coldWords.some((w) => dl.includes(w) || cm.includes(w))) score += 0;
  else if (dl && !coldWords.some((w) => dl.includes(w))) score += 20;

  const b = (l.budget || '');
  const match = b.match(/(\d+)/g);
  const maxBudget = match ? Math.max(...match.map(Number)) : 0;
  if (maxBudget >= 1000000) score += 25;
  else if (maxBudget >= 500000) score += 20;
  else if (maxBudget >= 100000) score += 15;
  else if (maxBudget >= 50000) score += 5;

  if (l.role === 'manager') score += 10;
  const sz = l.company_size || l.business_size || '';
  if (sz.includes('200')) score += 15;
  else if (sz.includes('50') || sz.includes('51')) score += 10;
  else if (sz.includes('10') || sz.includes('11')) score += 5;

  score = Math.min(100, score);
  const temp = score >= 70 ? 'hot' : score >= 40 ? 'warm' : 'cold';
  const dept = score >= 70 || maxBudget >= 500000 ? 'vip' : 'general';
  return { score, temp, department: dept };
}

function formatBudget(b) {
  if (!b) return '—';
  const match = b.match(/(\d+)/g);
  if (!match) return escapeHtml(b);
  const nums = match.map(Number);
  const min = Math.min(...nums);
  const max = Math.max(...nums);
  if (min === max) return min.toLocaleString('ru-RU') + ' ₽';
  return min.toLocaleString('ru-RU') + ' – ' + max.toLocaleString('ru-RU') + ' ₽';
}

function getContactIcon(method) {
  const icons = { telegram: '✈', phone: '📞', email: '✉', whatsapp: '💬' };
  return icons[method] || '📱';
}

function getContactLabel(method) {
  const labels = { telegram: 'Telegram', phone: 'Телефон', email: 'Email', whatsapp: 'WhatsApp' };
  return labels[method] || method || '—';
}

async function loadLeads() {
  const tbody = document.getElementById('leadsTableBody');
  const emptyEl = document.getElementById('leadsEmpty');
  const { ok, data } = await apiAuth('GET', '/leads/');
  if (!ok) {
    tbody.innerHTML = '<tr><td colspan="8">Ошибка загрузки</td></tr>';
    emptyEl.style.display = 'none';
    return;
  }
  if (!data || data.length === 0) {
    tbody.innerHTML = '';
    emptyEl.style.display = 'block';
    document.getElementById('statTotal').textContent = '0';
    document.getElementById('statHot').textContent = '0';
    document.getElementById('statWarm').textContent = '0';
    document.getElementById('statCold').textContent = '0';
    return;
  }
  emptyEl.style.display = 'none';

  const leadsWithScore = data.map((l) => ({ ...l, ...calcLeadScore(l) }));
  leadsWithScore.sort((a, b) => b.score - a.score);

  const hot = leadsWithScore.filter((l) => l.temp === 'hot').length;
  const warm = leadsWithScore.filter((l) => l.temp === 'warm').length;
  const cold = leadsWithScore.filter((l) => l.temp === 'cold').length;

  document.getElementById('statTotal').textContent = data.length;
  document.getElementById('statHot').textContent = hot;
  document.getElementById('statWarm').textContent = warm;
  document.getElementById('statCold').textContent = cold;

  const tempLabels = { hot: 'Горячий', warm: 'Тёплый', cold: 'Холодный' };
  const flame = { hot: '🔥', warm: '🔥', cold: '❄' };

  tbody.innerHTML = leadsWithScore.map((l) => `
    <tr data-id="${l.id}" class="lead-${l.temp}">
      <td>
        <div class="lead-priority-cell">
          <span class="lead-priority-score">${l.score}</span>
          <span class="priority-flame">${flame[l.temp]}</span>
        </div>
      </td>
      <td>
        <div class="lead-client-cell">
          <span class="lead-client-name">${escapeHtml([l.surname, l.name, l.patronymic].filter(Boolean).join(' '))}</span>
          <span class="lead-client-contact">${getContactIcon(l.preferred_contact_method)} ${getContactLabel(l.preferred_contact_method)}</span>
        </div>
      </td>
      <td>
        <div class="lead-company-cell">
          <span class="lead-company-size">${escapeHtml(l.company_size || l.business_size || '—')}</span>
          <span class="lead-company-niche">${escapeHtml(l.business_niche || '—')}</span>
        </div>
      </td>
      <td>${formatBudget(l.budget)}</td>
      <td><span class="temp-badge temp-${l.temp}">${flame[l.temp]} ${tempLabels[l.temp]}</span></td>
      <td class="lead-status-cell lead-status-ok">Стоит внимания</td>
      <td><span class="lead-department-badge ${l.department}">${l.department === 'vip' ? 'VIP' : 'Общий'}</span></td>
      <td class="config-actions">
        <button type="button" class="btn-view btn-view-lead" data-id="${l.id}">Просмотр</button>
        <button type="button" class="btn-icon btn-edit" data-id="${l.id}" title="Редактировать">${ICON_EDIT}</button>
        <button type="button" class="btn-icon btn-delete" data-id="${l.id}" title="Удалить">${ICON_DELETE}</button>
      </td>
    </tr>
  `).join('');
}

function escapeHtml(s) {
  const div = document.createElement('div');
  div.textContent = s;
  return div.innerHTML;
}

function truncateValue(val, maxLen = 60) {
  if (val == null) return '';
  const s = String(val);
  return s.length > maxLen ? s.slice(0, maxLen) + '…' : s;
}

async function loadConfigs() {
  const tbody = document.getElementById('configTableBody');
  const emptyEl = document.getElementById('configEmpty');
  const { ok, data } = await apiAuth('GET', '/admin-config/');
  if (!ok) {
    tbody.innerHTML = '<tr><td colspan="5">Ошибка загрузки</td></tr>';
    emptyEl.style.display = 'none';
    return;
  }
  if (!data || data.length === 0) {
    tbody.innerHTML = '';
    emptyEl.style.display = 'block';
    return;
  }
  emptyEl.style.display = 'none';
  tbody.innerHTML = data.map((c) => `
    <tr data-id="${c.id}">
      <td>${c.id}</td>
      <td>${escapeHtml(c.key)}</td>
      <td class="config-value-cell">${escapeHtml(truncateValue(c.value))}</td>
      <td class="config-desc-cell">${escapeHtml(c.description || '')}</td>
      <td class="config-actions">
        <button type="button" class="btn-icon btn-edit" data-id="${c.id}" aria-label="Редактировать">${ICON_EDIT}</button>
        <button type="button" class="btn-icon btn-delete" data-id="${c.id}" aria-label="Удалить">${ICON_DELETE}</button>
      </td>
    </tr>
  `).join('');
}

function openConfigModal(id = null) {
  const modal = document.getElementById('configModal');
  const title = document.getElementById('configModalTitle');
  const keyInput = document.getElementById('configKey');
  const valueInput = document.getElementById('configValue');
  const descInput = document.getElementById('configDesc');
  document.getElementById('configId').value = id ?? '';
  if (id) {
    title.textContent = 'Редактирование';
    keyInput.disabled = true;
    apiAuth('GET', `/admin-config/${id}`).then(({ ok, data }) => {
      if (ok && data) {
        keyInput.value = data.key;
        valueInput.value = data.value ?? '';
        descInput.value = data.description ?? '';
      }
    });
  } else {
    title.textContent = 'Добавить';
    keyInput.disabled = false;
    keyInput.value = '';
    valueInput.value = '';
    descInput.value = '';
  }
  modal.classList.add('modal-open');
  modal.setAttribute('aria-hidden', 'false');
}

function closeConfigModal() {
  const modal = document.getElementById('configModal');
  modal.classList.remove('modal-open');
  modal.setAttribute('aria-hidden', 'true');
}

async function saveConfig(e) {
  e.preventDefault();
  const id = document.getElementById('configId').value;
  const key = document.getElementById('configKey').value.trim();
  const value = document.getElementById('configValue').value.trim();
  const description = document.getElementById('configDesc').value.trim() || null;
  if (!value) {
    alert('Значение не может быть пустым');
    return;
  }
  const payload = { value, description };
  if (!id) payload.key = key;
  const url = id ? `/admin-config/${id}` : '/admin-config/';
  const method = id ? 'PATCH' : 'POST';
  const { ok, data } = await apiAuth(method, url, id ? payload : { key, ...payload });
  if (ok) {
    closeConfigModal();
    loadConfigs();
  } else {
    const msg = Array.isArray(data?.detail) ? data.detail.map((d) => d.msg).join('; ') : (data?.detail || 'Ошибка сохранения');
    alert(msg);
  }
}

async function deleteConfig(id) {
  const { ok, data } = await apiAuth('GET', `/admin-config/${id}/used-in-leads`);
  if (!ok) {
    alert(data?.detail || 'Ошибка проверки');
    return;
  }
  if (data?.used) {
    alert('Данные используются в заявках. Удаление невозможно.');
    return;
  }
  if (!confirm('Удалить эту запись?')) return;
  const { ok: delOk } = await apiAuth('DELETE', `/admin-config/${id}`);
  if (delOk) loadConfigs();
  else alert('Ошибка удаления');
}

function openLeadModal(id = null) {
  const modal = document.getElementById('leadModal');
  const title = document.getElementById('leadModalTitle');
  document.getElementById('leadId').value = id ?? '';
  if (id) {
    title.textContent = 'Редактировать заявку';
    apiAuth('GET', `/leads/${id}`).then(({ ok, data }) => {
      if (ok && data) {
        document.getElementById('leadName').value = data.name ?? '';
        document.getElementById('leadSurname').value = data.surname ?? '';
        document.getElementById('leadPatronymic').value = data.patronymic ?? '';
        document.getElementById('leadBudget').value = data.budget ?? '';
        document.getElementById('leadTaskType').value = data.task_type ?? '';
        document.getElementById('leadComments').value = data.comments ?? '';
      }
    });
  } else {
    title.textContent = 'Добавить заявку';
    document.getElementById('leadForm').reset();
    document.getElementById('leadId').value = '';
  }
  modal.classList.add('modal-open');
  modal.setAttribute('aria-hidden', 'false');
}

function closeLeadModal() {
  document.getElementById('leadModal').classList.remove('modal-open');
  document.getElementById('leadModal').setAttribute('aria-hidden', 'true');
}

let currentViewLeadId = null;

function openLeadViewModal(id) {
  currentViewLeadId = id;
  const modal = document.getElementById('leadViewModal');
  const body = document.getElementById('leadViewBody');
  const title = document.getElementById('leadViewTitle');
  apiAuth('GET', `/leads/${id}`).then(({ ok, data }) => {
    if (!ok || !data) return;
    const sc = calcLeadScore(data);
    title.textContent = `Заявка #${data.id} — ${[data.surname, data.name].filter(Boolean).join(' ')}`;
    const fields = [
      { label: 'Имя', value: data.name },
      { label: 'Фамилия', value: data.surname },
      { label: 'Отчество', value: data.patronymic },
      { label: 'Ниша бизнеса', value: data.business_niche },
      { label: 'Размер компании', value: data.company_size || data.business_size },
      { label: 'Роль', value: data.role === 'manager' ? 'Руководитель' : data.role === 'employee' ? 'Сотрудник' : data.role },
      { label: 'Информация о бизнесе', value: data.business_info, full: true },
      { label: 'Тип задачи', value: data.task_type },
      { label: 'Объём задачи', value: data.task_volume },
      { label: 'Продукт', value: data.product_interest },
      { label: 'Объём потребности', value: data.need_volume },
      { label: 'Срок', value: data.deadline },
      { label: 'Бюджет', value: data.budget },
      { label: 'Способ связи', value: getContactLabel(data.preferred_contact_method) },
      { label: 'Удобное время', value: data.convenient_time },
      { label: 'Комментарии', value: data.comments, full: true },
      { label: 'Дата создания', value: formatDate(data.created_at) },
      { label: 'Температура', value: sc.temp === 'hot' ? 'Горячий' : sc.temp === 'warm' ? 'Тёплый' : 'Холодный' },
      { label: 'Отдел', value: sc.department === 'vip' ? 'VIP' : 'Общий' },
    ];
    body.innerHTML = fields.map((f) => `
      <div class="lead-view-field ${f.full ? 'full' : ''}">
        <label>${escapeHtml(f.label)}</label>
        <span class="value">${escapeHtml(f.value || '—')}</span>
      </div>
    `).join('');
  });
  modal.classList.add('modal-open');
  modal.setAttribute('aria-hidden', 'false');
}

function closeLeadViewModal() {
  document.getElementById('leadViewModal').classList.remove('modal-open');
  document.getElementById('leadViewModal').setAttribute('aria-hidden', 'true');
  currentViewLeadId = null;
}

async function saveLead(e) {
  e.preventDefault();
  const id = document.getElementById('leadId').value;
  const payload = {
    name: document.getElementById('leadName').value.trim(),
    surname: document.getElementById('leadSurname').value.trim(),
    patronymic: document.getElementById('leadPatronymic').value.trim() || null,
    budget: document.getElementById('leadBudget').value.trim() || null,
    task_type: document.getElementById('leadTaskType').value.trim() || null,
    comments: document.getElementById('leadComments').value.trim() || null,
  };
  const url = id ? `/leads/${id}` : '/leads/';
  const method = id ? 'PATCH' : 'POST';
  const { ok, data } = await apiAuth(method, url, payload);
  if (ok) {
    closeLeadModal();
    loadLeads();
  } else {
    alert(data?.detail || 'Ошибка сохранения');
  }
}

async function deleteLead(id) {
  if (!confirm('Удалить эту заявку?')) return;
  const { ok, data } = await apiAuth('DELETE', `/leads/${id}`);
  if (ok) loadLeads();
  else alert(data?.detail || 'Ошибка удаления');
}

function formatSeconds(s) {
  if (s == null || isNaN(s)) return '—';
  const m = Math.floor(s / 60);
  const sec = Math.floor(s % 60);
  return m > 0 ? `${m} мин ${sec} сек` : `${sec} сек`;
}

async function loadStatsModal() {
  const dayMax = document.getElementById('statsDayMax');
  const dayAvg = document.getElementById('statsDayAvg');
  const weekMax = document.getElementById('statsWeekMax');
  const weekAvg = document.getElementById('statsWeekAvg');
  const monthMax = document.getElementById('statsMonthMax');
  const monthAvg = document.getElementById('statsMonthAvg');

  dayMax.textContent = dayAvg.textContent = '…';
  weekMax.textContent = weekAvg.textContent = '…';
  monthMax.textContent = monthAvg.textContent = '…';

  let allMetrics = [];
  for (let skip = 0; skip < 5000; skip += 1000) {
    const { ok, data } = await apiAuth('GET', `/behavior-metrics/?skip=${skip}&limit=1000`);
    if (!ok || !Array.isArray(data) || data.length === 0) break;
    allMetrics = allMetrics.concat(data);
    if (data.length < 1000) break;
  }

  const now = Date.now();
  const dayAgo = now - 24 * 60 * 60 * 1000;
  const weekAgo = now - 7 * 24 * 60 * 60 * 1000;
  const monthAgo = now - 30 * 24 * 60 * 60 * 1000;

  const inDay = allMetrics.filter((m) => new Date(m.created_at).getTime() >= dayAgo);
  const inWeek = allMetrics.filter((m) => new Date(m.created_at).getTime() >= weekAgo);
  const inMonth = allMetrics.filter((m) => new Date(m.created_at).getTime() >= monthAgo);

  function calc(arr) {
    if (!arr.length) return { max: null, avg: null };
    const times = arr.map((m) => m.time_on_page || 0);
    return {
      max: Math.max(...times),
      avg: Math.round(times.reduce((a, b) => a + b, 0) / times.length),
    };
  }

  const d = calc(inDay);
  const w = calc(inWeek);
  const m = calc(inMonth);

  dayMax.textContent = formatSeconds(d.max);
  dayAvg.textContent = formatSeconds(d.avg);
  weekMax.textContent = formatSeconds(w.max);
  weekAvg.textContent = formatSeconds(w.avg);
  monthMax.textContent = formatSeconds(m.max);
  monthAvg.textContent = formatSeconds(m.avg);

  const { ok, data } = await apiAuth('GET', '/behavior-metrics/heatmap/aggregate?limit=50000');
  const positions = (ok && data?.cursor_positions) || [];
  drawHeatmap(positions);
}

function drawHeatmap(positions) {
  const canvas = document.getElementById('heatmapCanvas');
  const ctx = canvas.getContext('2d');
  const wrap = canvas.parentElement;
  const w = Math.min(1200, wrap.clientWidth - 32);
  const h = 500;

  canvas.width = w;
  canvas.height = h;

  if (!positions.length) {
    ctx.fillStyle = 'var(--text-muted)';
    ctx.font = '16px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Нет данных для heatmap', w / 2, h / 2);
    return;
  }

  const gridSize = 20;
  const grid = {};
  for (const p of positions) {
    const x = p.x != null ? Math.floor(p.x / gridSize) * gridSize : 0;
    const y = p.y != null ? Math.floor(p.y / gridSize) * gridSize : 0;
    const k = `${x},${y}`;
    grid[k] = (grid[k] || 0) + 1;
  }

  const keys = Object.keys(grid);
  if (!keys.length) return;
  const maxCount = Math.max(...Object.values(grid), 1);
  const minX = Math.min(...keys.map((k) => parseInt(k.split(',')[0], 10)));
  const maxX = Math.max(...keys.map((k) => parseInt(k.split(',')[0], 10)));
  const minY = Math.min(...keys.map((k) => parseInt(k.split(',')[1], 10)));
  const maxY = Math.max(...keys.map((k) => parseInt(k.split(',')[1], 10)));
  const rangeX = Math.max(maxX - minX, 1);
  const rangeY = Math.max(maxY - minY, 1);
  const scaleX = (w - 40) / rangeX;
  const scaleY = (h - 40) / rangeY;
  const scale = Math.min(scaleX, scaleY);
  const padX = (w - rangeX * scale) / 2;
  const padY = (h - rangeY * scale) / 2;

  const entries = Object.entries(grid);
  for (const [k, count] of entries) {
    const [x, y] = k.split(',').map(Number);
    const cx = padX + (x - minX) * scale;
    const cy = padY + (y - minY) * scale;
    const intensity = count / maxCount;
    const r = Math.max(4, 8 + intensity * 24);
    const alpha = 0.3 + intensity * 0.6;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = `rgba(212, 175, 55, ${alpha})`;
    ctx.fill();
  }
}

function openStatsModal() {
  const modal = document.getElementById('statsModal');
  modal.classList.add('modal-open');
  modal.setAttribute('aria-hidden', 'false');
  loadStatsModal();
  const onEsc = (e) => {
    if (e.key === 'Escape') {
      closeStatsModal();
      document.removeEventListener('keydown', onEsc);
    }
  };
  document.addEventListener('keydown', onEsc);
}

function closeStatsModal() {
  const modal = document.getElementById('statsModal');
  modal.classList.remove('modal-open');
  modal.setAttribute('aria-hidden', 'true');
}

function init() {
  const form = document.getElementById('authForm');
  const loginBtn = document.getElementById('loginBtn');
  const registerBtn = document.getElementById('registerBtn');
  const statusEl = document.getElementById('authStatus');

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    if (!username || !password) return;

    loginBtn.disabled = true;
    statusEl.textContent = '';
    statusEl.className = 'form-status';

    const err = await doLogin(username, password);
    if (err) {
      statusEl.textContent = err;
      statusEl.className = 'form-status error';
    }
    loginBtn.disabled = false;
  });

  registerBtn.addEventListener('click', async () => {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    if (!username || !password) {
      statusEl.textContent = 'Заполните логин и пароль';
      statusEl.className = 'form-status error';
      return;
    }

    registerBtn.disabled = true;
    statusEl.textContent = '';
    statusEl.className = 'form-status';

    const err = await doRegister(username, password);
    if (err) {
      statusEl.textContent = err;
      statusEl.className = 'form-status error';
    }
    registerBtn.disabled = false;
  });

  document.getElementById('logoutBtn').addEventListener('click', () => {
    clearToken();
    initAuth();
  });

  document.querySelectorAll('.tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const tab = btn.dataset.tab;
      document.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach((c) => c.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(tab === 'leads' ? 'leadsTab' : 'configTab').classList.add('active');
      if (tab === 'config') loadConfigs();
    });
  });

  document.getElementById('statsBtn').addEventListener('click', openStatsModal);
  document.getElementById('statsModalClose').addEventListener('click', closeStatsModal);
  document.getElementById('statsModal').querySelector('.modal-backdrop').addEventListener('click', closeStatsModal);
  document.getElementById('leadAddBtn').addEventListener('click', () => openLeadModal(null));
  document.getElementById('configAddBtn').addEventListener('click', () => openConfigModal(null));
  document.getElementById('configForm').addEventListener('submit', saveConfig);
  document.getElementById('leadForm').addEventListener('submit', saveLead);
  document.getElementById('configModalCancel').addEventListener('click', closeConfigModal);
  document.getElementById('leadModalCancel').addEventListener('click', closeLeadModal);
  document.getElementById('configModal').querySelector('.modal-backdrop').addEventListener('click', closeConfigModal);
  document.getElementById('leadModal').querySelector('.modal-backdrop').addEventListener('click', closeLeadModal);

  document.getElementById('configTableBody').closest('.config-table-wrap').addEventListener('click', (e) => {
    const btn = e.target.closest('.btn-edit, .btn-delete');
    if (!btn) return;
    const id = parseInt(btn.dataset.id, 10);
    if (btn.classList.contains('btn-edit')) openConfigModal(id);
    else deleteConfig(id);
  });

  document.getElementById('leadsTableBody').closest('.leads-table-wrap').addEventListener('click', (e) => {
    const viewBtn = e.target.closest('.btn-view-lead');
    const editBtn = e.target.closest('.btn-edit');
    const delBtn = e.target.closest('.btn-delete');
    if (viewBtn) {
      openLeadViewModal(parseInt(viewBtn.dataset.id, 10));
      return;
    }
    if (editBtn) {
      openLeadModal(parseInt(editBtn.dataset.id, 10));
      return;
    }
    if (delBtn) {
      deleteLead(parseInt(delBtn.dataset.id, 10));
    }
  });

  document.getElementById('leadViewClose').addEventListener('click', closeLeadViewModal);
  document.getElementById('leadViewModal').querySelector('.modal-backdrop').addEventListener('click', closeLeadViewModal);
  document.getElementById('leadViewEdit').addEventListener('click', () => {
    if (currentViewLeadId) {
      closeLeadViewModal();
      openLeadModal(currentViewLeadId);
    }
  });

  initAuth();
}

init();
