/* ============ STATE ============ */
const state = { cat: '', brand: '', search: '', sort: 'default' };
const WA_NUMBER = '8615290427751';
const INQUIRY_EMAIL = 'sales@jiasenautoparts.com';

const CAT_ICONS = {
  'Gears & Shafts': '⚙',
  'Synchronizers': '🔩',
  'Bearings': '⭕',
  'Valves & Control': '🎛',
  'Sensors & Electrical': '📡',
  'Seals & Gaskets': '◎',
  'Housings & Covers': '🛡',
  'Oil Pump & PTO': '🛢',
  'Repair Kits': '🧰'
};

/* ============ INIT ============ */
function init() {
  const cats = [...new Set(PRODUCTS.map(p => p.cat))];
  const brands = [...new Set(PRODUCTS.map(p => p.brand))];

  document.getElementById('catGrid').innerHTML = cats.map(c => {
    const n = PRODUCTS.filter(p => p.cat === c).length;
    return `<div class="cat-card" data-cat="${c}">
      <div class="cat-ico">${CAT_ICONS[c] || '⚙'}</div>
      <h3>${c}</h3><span>${n} products</span>
    </div>`;
  }).join('');

  document.getElementById('filterChips').innerHTML =
    `<div class="chip active" data-cat="">All (${PRODUCTS.length})</div>` +
    cats.map(c => `<div class="chip" data-cat="${c}">${c}</div>`).join('');

  document.getElementById('sideCats').innerHTML =
    `<li class="active" data-cat="">All Products <span>${PRODUCTS.length}</span></li>` +
    cats.map(c => `<li data-cat="${c}">${c} <span>${PRODUCTS.filter(p=>p.cat===c).length}</span></li>`).join('');

  const bf = document.getElementById('brandFilter');
  bf.innerHTML += brands.map(b => `<option value="${b}">${b}</option>`).join('');

  bindEvents();
  render();
}

/* ============ BIND ============ */
function bindEvents() {
  document.querySelectorAll('[data-cat]').forEach(el => {
    el.addEventListener('click', () => {
      state.cat = el.dataset.cat;
      document.querySelectorAll('[data-cat]').forEach(x => x.classList.remove('active'));
      document.querySelectorAll(`[data-cat="${state.cat}"]`).forEach(x => x.classList.add('active'));
      render();
      if (window.innerWidth < 860) document.getElementById('products').scrollIntoView({behavior:'smooth'});
    });
  });

  document.getElementById('brandFilter').addEventListener('change', e => { state.brand = e.target.value; render(); });
  document.getElementById('sortSelect').addEventListener('change', e => { state.sort = e.target.value; render(); });
  const searchEl = document.getElementById('searchInput');
  searchEl.addEventListener('input', e => { state.search = e.target.value.toLowerCase(); render(); });
  // Support ?q=<term> from WebSite SearchAction / external links
  const qParam = new URLSearchParams(window.location.search).get('q');
  if (qParam) {
    searchEl.value = qParam;
    state.search = qParam.trim().toLowerCase();
    render();
  }

  document.getElementById('searchToggle').addEventListener('click', () => {
    document.getElementById('products').scrollIntoView({behavior:'smooth'});
    setTimeout(() => document.getElementById('searchInput').focus(), 500);
  });

  document.getElementById('inquiryForm').addEventListener('submit', e => {
    e.preventDefault();
    const text = buildInquiryText();
    const subject = encodeURIComponent('Product Inquiry - ' + (document.getElementById('inqProduct').value || 'General'));
    window.location.href = `mailto:${INQUIRY_EMAIL}?subject=${subject}&body=${encodeURIComponent(text)}`;
  });

  document.getElementById('waInquiryBtn').addEventListener('click', () => {
    const text = buildInquiryText();
    window.open(`https://wa.me/${WA_NUMBER}?text=${encodeURIComponent(text)}`, '_blank', 'noopener');
  });

  document.getElementById('copyInquiryBtn').addEventListener('click', async e => {
    const btn = e.currentTarget;
    const text = buildInquiryText();
    try {
      await navigator.clipboard.writeText(text);
    } catch (err) {
      const ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
    }
    const old = btn.textContent;
    btn.textContent = '✓ Copied';
    document.getElementById('formHint').textContent = 'Inquiry copied — paste it into your email or WhatsApp message.';
    setTimeout(() => { btn.textContent = old; }, 2200);
  });

  // product modal
  document.getElementById('modalClose').addEventListener('click', closeModal);
  document.getElementById('productModal').addEventListener('click', e => {
    if (e.target.id === 'productModal') closeModal();
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });
  document.getElementById('modalInqBtn').addEventListener('click', () => {
    const id = document.getElementById('modalInqBtn').dataset.id;
    closeModal();
    inquire(id);
  });
}

function buildInquiryText() {
  const f = new FormData(document.getElementById('inquiryForm'));
  return [
    'New Product Inquiry from JIASEN website',
    '',
    'Name: ' + (f.get('name') || ''),
    'Email: ' + (f.get('email') || ''),
    'Company: ' + (f.get('company') || ''),
    'Country: ' + (f.get('country') || ''),
    'Product / Part Number: ' + (f.get('product') || ''),
    'Quantity: ' + (f.get('qty') || ''),
    'Destination Port: ' + (f.get('port') || ''),
    '',
    'Message:',
    f.get('message') || ''
  ].join('\n');
}

/* ============ RENDER ============ */
function render() {
  let list = PRODUCTS.filter(p => {
    if (state.cat && p.cat !== state.cat) return false;
    if (state.brand && p.brand !== state.brand) return false;
    if (state.search) {
      const hay = (p.en + ' ' + p.brand + ' ' + p.model + ' ' + p.cat + ' ' + p.zh).toLowerCase();
      if (!hay.includes(state.search)) return false;
    }
    return true;
  });

  if (state.sort === 'asc') list.sort((a,b) => a.usd - b.usd);
  if (state.sort === 'desc') list.sort((a,b) => b.usd - a.usd);

  document.getElementById('resultCount').textContent = `Showing ${list.length} of ${PRODUCTS.length} products`;
  document.getElementById('noResults').style.display = list.length ? 'none' : 'block';

  document.getElementById('productGrid').innerHTML = list.map(p => `
    <div class="pcard" data-id="${p.id}" onclick="openModal('${p.id}')">
      <div class="pcard-img">
        <img src="${p.img}" alt="${p.en} ${p.model}" loading="lazy">
        <span class="brand-badge">${p.brand.toUpperCase()}</span>
      </div>
      <div class="pcard-body">
        <div class="pcard-cat">${p.cat}</div>
        <div class="pcard-title">${p.en}</div>
        <div class="pcard-model">Part No. ${p.model}</div>
        <div class="pcard-bottom">
          <div class="pcard-price">
            <strong>$${p.usd.toFixed(2)}</strong>
            <small>Indicative unit price</small>
          </div>
          <button class="pcard-inq" onclick="event.stopPropagation(); inquire('${p.id}')">Inquiry</button>
        </div>
      </div>
    </div>
  `).join('');
}

/* ============ PRODUCT MODAL ============ */
function openModal(id) {
  const p = PRODUCTS.find(x => x.id === id);
  if (!p) return;
  document.getElementById('modalImg').src = p.img;
  document.getElementById('modalImg').alt = p.en + ' ' + p.model;
  document.getElementById('modalCat').textContent = p.cat;
  document.getElementById('modalTitle').textContent = p.en;
  document.getElementById('modalModel').textContent = p.model;
  document.getElementById('modalPrice').innerHTML = `<strong>$${p.usd.toFixed(2)}</strong> <span>Indicative unit price · ${p.brand.toUpperCase()}</span>`;
  document.getElementById('modalInqBtn').dataset.id = id;
  const waText = `Hello JIASEN, I am interested in ${p.en} (Part No. ${p.model}). Could you please send me a quotation?`;
  document.getElementById('modalWaBtn').href = `https://wa.me/${WA_NUMBER}?text=${encodeURIComponent(waText)}`;
  const modal = document.getElementById('productModal');
  modal.classList.add('open');
  modal.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';
}

function closeModal() {
  const modal = document.getElementById('productModal');
  modal.classList.remove('open');
  modal.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
}

/* ============ QUICK INQUIRY ============ */
function inquire(id) {
  const p = PRODUCTS.find(x => x.id === id);
  const label = p ? `${p.en} ${p.model}` : '';
  document.getElementById('inqProduct').value = label;
  document.getElementById('contact').scrollIntoView({behavior:'smooth'});
  setTimeout(() => document.querySelector('#inquiryForm input[name="name"]').focus(), 600);
}

document.addEventListener('DOMContentLoaded', init);
