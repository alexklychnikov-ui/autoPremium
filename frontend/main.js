const API_BASE = '/api';

let pageLoadTime = 0;
let buttonClicks = {};
let cursorPositions = [];
let returnCount = 0;
let lastCursor = { x: 0, y: 0 };

function initBehaviorTracking() {
  pageLoadTime = Date.now();
  if (document.visibilityState === 'hidden') returnCount = 1;
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') returnCount++;
  });
  document.addEventListener('click', (e) => {
    const key = e.target.id ? `#${e.target.id}` : (e.target.name ? `[name="${e.target.name}"]` : e.target.tagName.toLowerCase());
    buttonClicks[key] = (buttonClicks[key] || 0) + 1;
  });
  document.addEventListener('mousemove', (e) => {
    lastCursor = { x: e.clientX, y: e.clientY };
  });
  setInterval(() => {
    if (document.visibilityState !== 'visible') return;
    const pos = { x: lastCursor.x, y: lastCursor.y };
    cursorPositions.push(pos);
    if (cursorPositions.length > 3600) cursorPositions = cursorPositions.slice(-3600);
    sendBehaviorMetrics([pos]);
  }, 1000);
}

function sendBehaviorMetrics(cursorBatch = []) {
  const timeOnPage = Math.floor((Date.now() - pageLoadTime) / 1000);
  const payload = {
    application_id: 0,
    time_on_page: timeOnPage,
    buttons_clicked: JSON.stringify(buttonClicks),
    cursor_positions: JSON.stringify(cursorBatch),
    return_frequency: returnCount,
  };
  fetch(`${API_BASE}/behavior-metrics/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).catch(() => {});
}

function getBehaviorPayload() {
  const timeOnPage = Math.floor((Date.now() - pageLoadTime) / 1000);
  return {
    time_on_page_seconds: timeOnPage,
    buttons_clicked: JSON.stringify(buttonClicks),
    cursor_hover_locations: JSON.stringify(cursorPositions.slice(-100)),
    return_frequency: returnCount,
  };
}

async function fetchConfig(key) {
  try {
    const r = await fetch(`${API_BASE}/admin-config/key/${key}`);
    if (r.ok) {
      const data = await r.json();
      return JSON.parse(data.value || '[]');
    }
  } catch (_) {}
  return null;
}

async function loadAdminConfig() {
  const [services, budgetRanges] = await Promise.all([
    fetchConfig('services'),
    fetchConfig('budget_ranges'),
  ]);

  const nicheSelect = document.getElementById('business_niche');
  const taskSelect = document.getElementById('task_type');
  const productSelect = document.getElementById('product_interest');
  const budgetSlider = document.getElementById('budgetSlider');
  const budgetValue = document.getElementById('budgetValue');
  const budgetHidden = document.getElementById('budget');

  const opts = (arr) => (Array.isArray(arr) ? arr : ['Разработка', 'Автоматизация', 'Консалтинг']);
  const servicesList = opts(services);

  servicesList.forEach((s) => {
    const v = typeof s === 'string' ? s : s.label || s;
    nicheSelect.add(new Option(v, v));
    taskSelect.add(new Option(v, v));
    productSelect.add(new Option(v, v));
  });

  const ranges = Array.isArray(budgetRanges) && budgetRanges.length
    ? budgetRanges
    : [
        { min: 0, max: 100000, label: 'до 100 тыс.' },
        { min: 100000, max: 500000, label: '100–500 тыс.' },
        { min: 500000, max: 1000000, label: '500 тыс.–1 млн' },
        { min: 1000000, max: 5000000, label: '1–5 млн' },
        { min: 5000000, max: 999999999, label: '5+ млн' },
      ];

  budgetSlider.max = ranges.length - 1;
  budgetSlider.value = 0;

  function updateBudget() {
    const idx = parseInt(budgetSlider.value, 10);
    const r = ranges[idx];
    budgetValue.textContent = r ? r.label : '—';
    budgetHidden.value = r ? `${r.min}-${r.max}` : '';
  }

  budgetSlider.addEventListener('input', updateBudget);
  updateBudget();
}

function collectFormData() {
  const form = document.getElementById('leadForm');
  const data = {};
  const fields = [
    'name', 'surname', 'patronymic', 'business_info', 'budget', 'contact_method', 'comments',
    'business_niche', 'company_size', 'task_volume', 'role', 'business_size', 'need_volume',
    'deadline', 'task_type', 'product_interest', 'preferred_contact_method', 'convenient_time',
  ];
  fields.forEach((f) => {
    const el = form.elements[f];
    if (el && el.value) data[f] = el.value.trim();
  });
  return data;
}

async function submitForm(e) {
  e.preventDefault();
  const btn = e.target.querySelector('button[type="submit"]');
  const status = document.getElementById('formStatus');
  btn.disabled = true;
  status.textContent = '';
  status.className = 'form-status';

  const payload = {
    ...collectFormData(),
    behavior: getBehaviorPayload(),
  };

  try {
    const r = await fetch(`${API_BASE}/submit/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const res = await r.json();
    if (r.ok) {
      status.textContent = 'Заявка отправлена. Спасибо!';
      status.className = 'form-status success';
      document.getElementById('leadForm').reset();
      document.getElementById('budgetValue').textContent = '—';
    } else {
      status.textContent = res.detail || 'Ошибка отправки';
      status.className = 'form-status error';
    }
  } catch (err) {
    status.textContent = 'Ошибка сети. Попробуйте позже.';
    status.className = 'form-status error';
  }
  btn.disabled = false;
}

function init() {
  initBehaviorTracking();
  loadAdminConfig();
  document.getElementById('leadForm').addEventListener('submit', submitForm);
}

init();
