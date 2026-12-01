/* ============ STATE ============ */
const state = { cat: '', brand: '', search: '', sort: 'default' };

const CAT_ICO_SIMPLE = {
  'Gears & Shafts': '⚙',
  'Synchronizers': '🔩',
  'Bearings': '⭕',
  'Valves & Control': '🎛',
  'Sensors & Electrical': '📡',
  'Seals & Gaskets': '⭕',
  'Housings & Covers': '🛡',
  'Oil Pump & PTO': '⚙',
  'Repair Kits': '🧰'
};

/* ============ INIT ============ */
function init() {
  const cats = [...new Set(PRODUCTS.map(p => p.cat))];
  const brands = [...new Set(PRODUCTS.map(p => p.brand))];

  // category strip
  document.getElementById('catGrid').innerHTML = cats.map(c => {
    const n = PRODUCTS.filter(p => p.cat === c).length;
    return `<div class="cat-card" data-cat="${c}">
      <div class="cat-ico">${CAT_ICO_SIMPLE[c] || '⚙'}</div>
      <h3>${c}</h3><span>${n} products</span>
    </div>`;
  }).join('');

  // filter chips
  document.getElementById('filterChips').innerHTML =
    `<div class="chip active" data-cat="">All (${PRODUCTS.length})</div>` +
    cats.map(c => `<div class="chip" data-cat="${c}">${c}</div>`).join('');

  // sidebar categories
  document.getElementById('sideCats').innerHTML =
    `<li class="active" data-cat="">All Products <span>${PRODUCTS.length}</span></li>` +
    cats.map(c => `<li data-cat="${c}">${c} <span>${PRODUCTS.filter(p=>p.cat===c).length}</span></li>`).join('');

  // brand filter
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
  document.getElementById('searchInput').addEventListener('input', e => { state.search = e.target.value.toLowerCase(); render(); });

  document.getElementById('searchToggle').addEventListener('click', () => {
    document.getElementById('products').scrollIntoView({behavior:'smooth'});
    setTimeout(() => document.getElementById('searchInput').focus(), 500);
  });

  // inquiry form -> mailto
  document.getElementById('inquiryForm').addEventListener('submit', e => {
    e.preventDefault();
    const f = new FormData(e.target);
    const lines = [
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
    ];
    const subject = encodeURIComponent('Product Inquiry - ' + (f.get('product') || 'General'));
    const body = encodeURIComponent(lines.join('\n'));
    window.location.href = `mailto:sales@jiasenautoparts.com?subject=${subject}&body=${body}`;
  });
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
    <div class="pcard">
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
            <small>Reference price / FOB</small>
          </div>
          <button class="pcard-inq" onclick="inquire('${p.en} ${p.model}')">Inquiry</button>
        </div>
      </div>
    </div>
  `).join('');
}

/* ============ QUICK INQUIRY ============ */
function inquire(product) {
  document.getElementById('inqProduct').value = product;
  document.getElementById('contact').scrollIntoView({behavior:'smooth'});
  setTimeout(() => document.querySelector('#inquiryForm input[name="name"]').focus(), 600);
}

document.addEventListener('DOMContentLoaded', init);
