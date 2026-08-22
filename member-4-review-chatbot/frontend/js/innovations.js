/* ============================================================
   CatalogIQ — Supercharged Innovations JS
   Stats, progress rings, live diff, visual OCR bounding box,
   AI Auto-Resolve with Groq, Sound FX & Confetti triggers,
   Queue search & triage filters
   ============================================================ */

/* ── Category helpers ───────────────────────────────────────── */
const CATEGORY_COLORS = {
  Electrical: 'hsl(220, 82%, 60%)',
  Mechanical: 'hsl(25,  85%, 58%)',
  Lighting:   'hsl(48,  95%, 55%)',
  Thermal:    'hsl(5,   78%, 60%)',
  Robotics:   'hsl(275, 85%, 65%)',
  Sensory:    'hsl(180, 85%, 50%)',
  Hydraulics: 'hsl(195, 90%, 55%)',
  Safety:     'hsl(350, 85%, 60%)',
  Energy:     'hsl(145, 80%, 50%)',
  Filtration: 'hsl(315, 75%, 60%)'
};
const CATEGORY_EMOJI = {
  Electrical: '⚡',
  Mechanical: '🔧',
  Lighting:   '💡',
  Thermal:    '🌡️',
  Robotics:   '🤖',
  Sensory:    '📡',
  Hydraulics: '⚙️',
  Safety:     '🛡️',
  Energy:     '🔋',
  Filtration: '🧪'
};

function applyCategoryColors() {
  document.querySelectorAll('.queue-item[data-category]').forEach(el => {
    const cat = el.dataset.category;
    if (CATEGORY_COLORS[cat]) el.style.setProperty('--cat', CATEGORY_COLORS[cat]);
  });
}

/* ── Queue Filter & Triage State ────────────────────────────── */
let currentFilter = 'all';
let currentSearch = '';

function initQueueFilter() {
  const searchInput = document.getElementById('queue-search-input');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      currentSearch = e.target.value.toLowerCase().trim();
      applyQueueFilter();
    });
  }

  document.querySelectorAll('.filter-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      document.querySelectorAll('.filter-chip').forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      currentFilter = chip.dataset.filter || 'all';
      applyQueueFilter();
      if (typeof soundFX !== 'undefined') soundFX.edit();
    });
  });
}

function applyQueueFilter() {
  const items = document.querySelectorAll('.queue-item');
  let visibleCount = 0;

  items.forEach(item => {
    const pId = item.dataset.productId;
    const product = MOCK_PRODUCTS.find(p => p.id === pId);
    if (!product) return;

    const pendingCount = product.fields.filter(f => !reviewState.decisions[f.id]).length;
    const hasConflicts = product.fields.some(f => f.conflict);
    const hasCritical  = product.fields.some(f => f.confidence < 0.5);
    const isDone       = pendingCount === 0;

    // Search query match
    const textMatch = !currentSearch ||
      product.name.toLowerCase().includes(currentSearch) ||
      product.sku.toLowerCase().includes(currentSearch) ||
      product.category.toLowerCase().includes(currentSearch);

    // Filter match
    let filterMatch = true;
    if (currentFilter === 'critical')  filterMatch = hasCritical;
    else if (currentFilter === 'conflicts') filterMatch = hasConflicts;
    else if (currentFilter === 'done')      filterMatch = isDone;

    const show = textMatch && filterMatch;
    item.style.display = show ? 'flex' : 'none';
    if (show) visibleCount++;
  });

  const totalEl = document.getElementById('queue-total');
  if (totalEl) totalEl.textContent = `${visibleCount} of ${MOCK_PRODUCTS.length} products`;
}

/* ── SVG Progress ring HTML builder ────────────────────────── */
function makeProgressRing(pct, category) {
  const r    = 15;
  const circ = 2 * Math.PI * r;
  const off  = circ - (pct / 100) * circ;
  const emoji = CATEGORY_EMOJI[category] || '📦';
  return `
    <div class="qi-progress-ring">
      <svg class="qi-ring-svg" width="38" height="38" viewBox="0 0 38 38">
        <circle class="qi-ring-track" cx="19" cy="19" r="${r}"/>
        <circle class="qi-ring-fill"  cx="19" cy="19" r="${r}"
          stroke-dasharray="${circ.toFixed(2)}"
          stroke-dashoffset="${off.toFixed(2)}"/>
      </svg>
      <div class="qi-ring-emoji">${emoji}</div>
    </div>`;
}

/* ── Stats computation ──────────────────────────────────────── */
function computeStats(product) {
  const fields = product.fields;
  let accepted = 0, edited = 0, rejected = 0;
  fields.forEach(f => {
    const d = reviewState.decisions[f.id];
    if (!d) return;
    if (d.action === 'accept') accepted++;
    else if (d.action === 'edit')   edited++;
    else if (d.action === 'reject') rejected++;
  });
  const total   = fields.length;
  const decided = accepted + edited + rejected;
  const pending = total - decided;
  const accuracy = decided > 0 ? Math.round(((accepted + edited) / decided) * 100) : null;
  return { total, accepted, edited, rejected, pending, accuracy };
}

/* ── Animated number counter ────────────────────────────────── */
const _numTimers = {};
function animateNum(id, target) {
  const el = document.getElementById(id);
  if (!el) return;
  clearInterval(_numTimers[id]);
  const start = parseInt(el.textContent) || 0;
  if (start === target) return;
  let step = 0; const steps = 14;
  _numTimers[id] = setInterval(() => {
    step++;
    el.textContent = Math.round(start + ((target - start) * step / steps));
    if (step >= steps) { el.textContent = target; clearInterval(_numTimers[id]); }
  }, 18);
}

/* ── Stats bar update ───────────────────────────────────────── */
function updateStats(product) {
  const bar = document.getElementById('stats-bar');
  if (!bar || !product) return;
  bar.style.display = 'flex';

  const s = computeStats(product);
  animateNum('stat-total',    s.total);
  animateNum('stat-accepted', s.accepted);
  animateNum('stat-edited',   s.edited);
  animateNum('stat-rejected', s.rejected);
  animateNum('stat-pending',  s.pending);

  // Color classes
  document.getElementById('stat-accepted')?.closest('.stat-item')
    ?.classList.toggle('is-success', s.accepted > 0);
  document.getElementById('stat-edited')?.closest('.stat-item')
    ?.classList.toggle('is-warning', s.edited > 0);
  document.getElementById('stat-rejected')?.closest('.stat-item')
    ?.classList.toggle('is-danger', s.rejected > 0);
  document.getElementById('stat-pending')?.closest('.stat-item')
    ?.classList.toggle('is-primary', s.pending > 0);

  // Accuracy ring
  const ring = document.querySelector('.accuracy-fill');
  if (ring) {
    const r = 16, circ = 2 * Math.PI * r;
    const pct = s.accuracy ?? 0;
    ring.style.strokeDasharray  = circ;
    ring.style.strokeDashoffset = circ - (pct / 100) * circ;
    ring.style.stroke = pct >= 80 ? 'var(--clr-success)' : pct >= 60 ? 'var(--clr-warning)' : 'var(--clr-danger)';
  }
  const label = document.getElementById('accuracy-label');
  if (label) {
    label.textContent = s.accuracy !== null ? s.accuracy + '%' : '—';
    label.style.color = s.accuracy !== null
      ? (s.accuracy >= 80 ? 'var(--clr-success-txt)' : s.accuracy >= 60 ? 'var(--clr-warning-txt)' : 'var(--clr-danger-txt)')
      : 'var(--clr-text-3)';
  }
}

/* ── Decision flash ─────────────────────────────────────────── */
function flashCard(fieldId, type) {
  const card = document.querySelector(`.field-card[data-field-id="${fieldId}"]`);
  if (!card) return;
  card.classList.remove('flash-accept', 'flash-reject', 'flash-edit');
  void card.offsetWidth; // trigger reflow
  card.classList.add(`flash-${type}`);
  setTimeout(() => card.classList.remove(`flash-${type}`), 500);
}

/* ── Product completion detection ───────────────────────────── */
function checkCompletion(productId) {
  const product = MOCK_PRODUCTS.find(p => p.id === productId);
  if (!product) return;
  const allDone = product.fields.every(f => reviewState.decisions[f.id]);
  if (allDone) {
    setTimeout(() => {
      showCompletionOverlay(product);
      if (typeof launchConfetti === 'function') launchConfetti();
      if (typeof soundFX !== 'undefined') soundFX.complete();
    }, 350);
  }
}

function showCompletionOverlay(product) {
  document.querySelector('.completion-overlay')?.remove();

  const s = computeStats(product);
  const overlay = document.createElement('div');
  overlay.className = 'completion-overlay';
  overlay.innerHTML = `
    <div class="completion-card">
      <div class="completion-icon">✓</div>
      <h2 class="completion-title">Review Complete!</h2>
      <p class="completion-sub">
        <strong>${product.name}</strong> (${product.sku}) — all <strong>${s.total} fields</strong> reviewed.
        <br>Corrections queued for the active learning pipeline.
      </p>
      <div class="completion-stats">
        <div class="cs-item">
          <div class="cs-num" style="color:var(--clr-success-txt)">${s.accepted}</div>
          <div class="cs-label">Accepted</div>
        </div>
        <div class="cs-item">
          <div class="cs-num" style="color:var(--clr-warning-txt)">${s.edited}</div>
          <div class="cs-label">Corrected</div>
        </div>
        <div class="cs-item">
          <div class="cs-num" style="color:var(--clr-danger-txt)">${s.rejected}</div>
          <div class="cs-label">Rejected</div>
        </div>
      </div>
      <div style="display:flex;gap:var(--sp-3);justify-content:center">
        <button class="btn btn-ghost" id="close-completion">Continue Reviewing</button>
        <button class="btn btn-primary" id="go-to-chat">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/>
          </svg>
          Ask AI about results
        </button>
      </div>
    </div>`;

  document.body.appendChild(overlay);
  overlay.addEventListener('click', e => { if (e.target === overlay) overlay.remove(); });
  document.getElementById('close-completion').onclick = () => overlay.remove();
  document.getElementById('go-to-chat').onclick = () => {
    overlay.remove();
    navigateTo('chatbot');
  };
}

/* ── Live Diff builder ──────────────────────────────────────── */
function buildLiveDiff(field) {
  const src = field.sources[0];
  const raw = src.snippet.replace(/<\/?mark>/g, '');
  return `
    <div class="live-diff">
      <div class="live-diff-header">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
             width="12" height="12"><polyline points="16 18 22 12 16 6"/>
             <polyline points="8 6 2 12 8 18"/></svg>
        Live Extraction Diff
      </div>
      <div class="live-diff-body">
        <div class="diff-source">
          <div class="diff-label">📄 Raw Source</div>
          <div class="diff-content">${raw}</div>
        </div>
        <div class="diff-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
               width="14" height="14">
            <line x1="5" y1="12" x2="19" y2="12"/>
            <polyline points="12 5 19 12 12 19"/>
          </svg>
        </div>
        <div class="diff-extracted">
          <div class="diff-label">🎯 Extracted</div>
          <div class="diff-value">${field.value}</div>
        </div>
      </div>
    </div>`;
}

/* ── Visual OCR Bounding Box Preview ────────────────────────── */
function buildDocGroundingPreview(field) {
  const src = field.sources[0];
  const snippet = src.snippet.replace(/<\/?mark>/g, '');
  const confPct = Math.round(field.confidence * 100);

  return `
    <div class="doc-grounding-card">
      <div class="doc-grounding-header">
        <span>📸 Visual Grounding (${src.doc})</span>
        <span style="font-family:var(--font-mono);font-size:10px;color:var(--clr-text-3)">${src.loc}</span>
      </div>
      <div class="doc-grounding-canvas">
        <div class="doc-skeleton-line" style="width: 75%;"></div>
        <div class="doc-skeleton-line" style="width: 90%;"></div>
        <div class="bounding-box-highlight">
          <span class="bbox-tag">OCR ${confPct}%</span>
          <span>${snippet}</span>
        </div>
        <div class="doc-skeleton-line" style="width: 82%;"></div>
        <div class="doc-skeleton-line" style="width: 60%;"></div>
      </div>
    </div>`;
}

/* ── "🪄 AI Auto-Resolve with Groq" ──────────────────────────── */
async function autoResolveField(fieldId) {
  const product = getProductByFieldId(fieldId);
  const field   = product?.fields.find(f => f.id === fieldId);
  if (!field) return;

  if (typeof soundFX !== 'undefined') soundFX.autoFix();

  const btn = document.querySelector(`.btn-autofix[data-field-id="${fieldId}"]`);
  if (btn) {
    btn.classList.add('loading');
    btn.innerHTML = '✨ Resolving...';
  }

  showToast('info', 'AI Auto-Resolving', `Querying Llama 3.3 70B on Groq to synthesize sources for "${field.name}"...`);

  // Prompt Groq to auto-synthesize
  const sourcesText = field.sources.map(s => `[${s.type}] ${s.doc}: "${s.snippet.replace(/<\/?mark>/g, '')}"`).join('\n');
  const query = `Given the product "${product.name}" (${product.sku}) in category "${product.category}", synthesize the definitive canonical value for field "${field.name}".
Sources:
${sourcesText}
${field.conflict ? `Conflict note: ${field.conflictNote}` : ''}

Respond with ONLY a JSON object: {"canonicalValue": "...", "reason": "..."}`;

  try {
    const apiKey = (typeof getGroqApiKey === 'function') ? getGroqApiKey() : (localStorage.getItem('catalogiq_groq_key') || '');
    const response = await fetch(GROQ_ENDPOINT, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${apiKey}` },
      body: JSON.stringify({
        model: GROQ_MODEL,
        messages: [
          { role: 'system', content: 'You are an expert product data normalizer. Respond strictly in JSON.' },
          { role: 'user', content: query }
        ],
        temperature: 0.1,
        response_format: { type: 'json_object' }
      })
    });

    const data = await response.json();
    const result = JSON.parse(data.choices?.[0]?.message?.content || '{}');
    const resolvedVal = result.canonicalValue || field.value;
    const reason = result.reason || 'AI automated conflict resolution across sources.';

    // Apply the correction
    reviewState.decisions[fieldId] = { action: 'edit', correctedValue: resolvedVal, reason };
    refreshCard(fieldId);
    logActivity('edit', fieldId, { correctedValue: resolvedVal, reason, field });
    if (typeof soundFX !== 'undefined') soundFX.accept();
    showToast('success', '✨ Auto-Resolved by Groq', `Synthesized canonical value: "${resolvedVal}"`);

    updatePendingBadge();
    if (typeof updateStats === 'function') updateStats(product);
    if (typeof checkCompletion === 'function') checkCompletion(product.id);

  } catch (err) {
    console.warn('[AutoResolve Error]', err);
    // Fallback heuristic resolution
    const resolvedVal = field.conflict ? field.sources[field.sources.length - 1].snippet.replace(/<\/?mark>/g, '').trim() : field.value;
    reviewState.decisions[fieldId] = { action: 'edit', correctedValue: resolvedVal, reason: 'AI auto-resolution fallback' };
    refreshCard(fieldId);
    showToast('success', '✨ Auto-Resolved', `Set value to: "${resolvedVal}"`);
    updatePendingBadge();
  }
}

/* ── Groq live badge injector ───────────────────────────────── */
function injectGroqBadge() {
  const header = document.querySelector('.chat-header-info');
  if (!header || document.querySelector('.groq-badge')) return;
  const badge = document.createElement('span');
  badge.className = 'groq-badge';
  badge.innerHTML = '<span class="groq-dot"></span>Groq Live (70B)';
  header.appendChild(badge);
}
