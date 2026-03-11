const API_BASE = '/api';

let pageLoadTime = 0;
let buttonClicks = [];
let cursorHovers = [];
let returnCount = 0;

function initBehaviorTracking() {
  pageLoadTime = Date.now();
  if (document.visibilityState === 'hidden') returnCount = 1;
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') returnCount++;
  });
  document.addEventListener('click', (e) => {
    buttonClicks.push({ el: e.target.tagName, id: e.target.id || '', time: Date.now() - pageLoadTime });
  });
  let hoverThrottle = 0;
  document.addEventListener('mousemove', () => {
    if (Date.now() - hoverThrottle < 500) return;
    hoverThrottle = Date.now();
    cursorHovers.push({ x: Date.now() % 100, y: (Date.now() % 100) + 100 });
    if (cursorHovers.length > 50) cursorHovers = cursorHovers.slice(-50);
  });
}

function getBehaviorPayload() {
  const timeOnPage = Math.floor((Date.now() - pageLoadTime) / 1000);
  return {
    time_on_page_seconds: timeOnPage,
    buttons_clicked: JSON.stringify(buttonClicks.slice(-20)),
    cursor_hover_locations: JSON.stringify(cursorHovers.slice(-20)),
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
