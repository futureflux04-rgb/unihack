/* ============================================================
   CatalogIQ — Review Board (Feature 4)
   Human-in-the-Loop review logic
   ============================================================ */

/* ── State ─────────────────────────────────────────────────── */
const reviewState = {
  selectedProductId: null,
  selectedFieldId: null,
  decisions: {},      // fieldId → { action, correctedValue, reason }
  focusedCardIndex: 0
};

/* ── API stubs ─────────────────────────────────────────────── */
async function apiPostCorrection(payload) {
  // TODO: replace with real endpoint → POST /api/corrections
  console.log('[API] POST /api/corrections', payload);
  return Promise.resolve({ ok: true });
}
async function apiPublishField(fieldId) {
  // TODO: replace with real endpoint → POST /api/publish
  console.log('[API] POST /api/publish', { fieldId });
  return Promise.resolve({ ok: true });
}

/* ── Init ──────────────────────────────────────────────────── */
function initReviewBoard() {
  renderQueue();
  setupKeyboardShortcuts();
  updatePendingBadge();
}

/* ── Queue rendering ───────────────────────────────────────── */
function renderQueue() {
  const list = document.getElementById('queue-list');
  list.innerHTML = '';

  MOCK_PRODUCTS.forEach((product, i) => {
    const pendingCount  = product.fields.filter(f => !reviewState.decisions[f.id]).length;
    const totalFields   = product.fields.length;
    const allDone       = pendingCount === 0;
    const avgConf       = product.avgConfidence;
    const confClass     = avgConf >= 0.75 ? 'high' : avgConf >= 0.5 ? 'mid' : 'low';
    const confColor     = avgConf >= 0.75 ? 'var(--clr-success)' : avgConf >= 0.5 ? 'var(--clr-warning)' : 'var(--clr-danger)';

    const decidedCount = product.fields.filter(f => reviewState.decisions[f.id]).length;
    const ringPct      = totalFields > 0 ? Math.round((decidedCount / totalFields) * 100) : 0;

    const item = document.createElement('div');
    item.className = `queue-item${allDone ? ' completed' : ''}${product.id === reviewState.selectedProductId ? ' selected' : ''}`;
    item.dataset.productId = product.id;
    item.dataset.category  = product.category;
    item.style.animationDelay = `${i * 60}ms`;

    item.innerHTML = `
      <div class="qi-header-row">
        ${makeProgressRing(ringPct, product.category)}
        <div style="flex:1;min-width:0">
          <div class="qi-name truncate">${product.name}</div>
          <div class="qi-sku">${product.sku}</div>
        </div>
        <span class="qi-badge ${allDone ? 'done' : 'pending'}">
          ${allDone ? '✓' : `${pendingCount}`}
        </span>
      </div>
      <div class="qi-meta">
        <span class="qi-source">
          ${sourceIcon(product.sourceType)}
          ${product.sourceName.length > 22 ? product.sourceName.slice(0,22)+'…' : product.sourceName}
        </span>
      </div>
      <div class="qi-conf-bar">
        <div class="qi-conf-bar-fill" style="width:${Math.round(avgConf * 100)}%; background:${confColor};"></div>
      </div>
    `;
    item.addEventListener('click', () => selectProduct(product.id));
    list.appendChild(item);
  });

  document.getElementById('queue-total').textContent = `${MOCK_PRODUCTS.length} products`;
  // Apply category CSS vars after render
  if (typeof applyCategoryColors === 'function') applyCategoryColors();
}

function sourceIcon(type) {
  const icons = {
    pdf:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>`,
    csv:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/></svg>`,
    url:   `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 010 20M12 2a15.3 15.3 0 000 20"/></svg>`,
    image: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>`
  };
  return icons[type] || icons.pdf;
}

/* ── Product selection ─────────────────────────────────────── */
function selectProduct(productId) {
  reviewState.selectedProductId = productId;
  reviewState.selectedFieldId   = null;
  reviewState.focusedCardIndex  = 0;

  // Update queue items
  document.querySelectorAll('.queue-item').forEach(el => {
    el.classList.toggle('selected', el.dataset.productId === productId);
  });

  const product = MOCK_PRODUCTS.find(p => p.id === productId);
  if (!product) return;

  // Update header
  const breadcrumb = document.getElementById('review-breadcrumb');
  breadcrumb.innerHTML = `
    <span>${product.category}</span>
    <span class="breadcrumb-sep">›</span>
    <span class="breadcrumb-product">${product.name}</span>
    <span class="breadcrumb-sep">·</span>
    <span style="font-family:var(--font-mono);font-size:var(--text-xs);color:var(--clr-text-3)">${product.sku}</span>
  `;

  document.getElementById('review-actions').style.display = 'flex';
  document.getElementById('shortcut-bar').style.display   = 'flex';

  // Show + update stats bar
  const statsBar = document.getElementById('stats-bar');
  if (statsBar) statsBar.style.display = 'flex';
  if (typeof updateStats === 'function') updateStats(product);

  renderFields(product);
  clearEvidence();

  // Sync chatbot context
  if (typeof updateChatContext === 'function') updateChatContext(product, null);
}

/* ── Field cards rendering ─────────────────────────────────── */
function renderFields(product) {
  const container = document.getElementById('field-cards');
  container.innerHTML = '';

  product.fields.forEach((field, i) => {
    const card = createFieldCard(field, i);
    container.appendChild(card);
  });
}

function createFieldCard(field, index) {
  const decision = reviewState.decisions[field.id];
  const conf     = field.confidence;
  const confPct  = Math.round(conf * 100);
  const confClass = conf >= 0.75 ? 'high' : conf >= 0.5 ? 'mid' : 'low';

  const displayValue = decision?.action === 'edit'   ? decision.correctedValue
                     : decision?.action === 'reject' ? field.value
                     : field.value;

  const card = document.createElement('div');
  const isCritical = !decision && conf < 0.5;
  card.className = `field-card${decision ? ' ' + decision.action : ''}${isCritical ? ' critical-field' : ''}`;
  card.dataset.fieldId = field.id;
  card.tabIndex = 0;
  card.setAttribute('aria-label', `Field: ${field.name}, Value: ${displayValue}`);
  card.style.animationDelay = `${index * 50}ms`;

  const sourceChips = field.sources.map(s => `
    <span class="source-chip">
      ${sourceIcon(s.type)}
      ${s.doc.length > 28 ? s.doc.slice(0, 28) + '…' : s.doc}
    </span>
  `).join('');

  const actionArea = decision
    ? `<div class="status-banner ${decision.action}">
        ${decision.action === 'accept' ? '✓ Accepted' : decision.action === 'reject' ? '✕ Rejected' : `✎ Edited → <span class="mono" style="margin-left:4px">${decision.correctedValue}</span>`}
        <button class="undo-btn" onclick="undoDecision('${field.id}')">undo</button>
       </div>`
    : `<button class="btn btn-success action-accept" onclick="handleAccept('${field.id}')">
         <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="13" height="13"><path d="M20 6L9 17l-5-5"/></svg>Accept
       </button>
       <button class="btn btn-warning action-edit" onclick="handleEdit('${field.id}')">
         <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>Edit
       </button>
       <button class="btn btn-danger action-reject" onclick="handleReject('${field.id}')">
         <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="13" height="13"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>Reject
       </button>`;

  const autoResolveBtn = (!decision && (field.conflict || conf < 0.75))
    ? `<button class="btn-autofix" data-field-id="${field.id}" onclick="event.stopPropagation(); autoResolveField('${field.id}')">
         🪄 Auto-Resolve
       </button>`
    : '';

  card.innerHTML = `
    <div class="field-card-top">
      <div class="field-info">
        <div class="field-name">${field.name}</div>
        <div class="field-value ${decision?.action === 'edit' ? 'edited-val' : decision?.action === 'reject' ? 'rejected-val' : ''}">${displayValue}</div>
      </div>
      <div class="field-right">
        <span class="conf-badge ${confClass}">${confPct}%</span>
        ${field.conflict ? `<span class="conflict-chip"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="10" height="10"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>Conflict</span>` : ''}
        ${autoResolveBtn}
      </div>
    </div>
    <div class="field-card-bar">
      <div class="conf-track">
        <div class="conf-fill ${confClass}" style="width:${confPct}%"></div>
      </div>
    </div>
    <div class="field-card-sources">${sourceChips}</div>
    <div class="field-card-actions">${actionArea}</div>
  `;

  // Click anywhere on card body to show evidence (not on buttons)
  card.addEventListener('click', (e) => {
    if (!e.target.closest('.field-card-actions')) {
      showEvidence(field);
      document.querySelectorAll('.field-card').forEach(c => c.classList.remove('selected'));
      card.classList.add('selected');
      reviewState.selectedFieldId = field.id;
    }
  });

  card.addEventListener('focus', () => {
    reviewState.focusedCardIndex = index;
  });

  return card;
}

/* ── Actions ───────────────────────────────────────────────── */
function handleAccept(fieldId) {
  if (typeof flashCard === 'function') flashCard(fieldId, 'accept');
  if (typeof soundFX !== 'undefined') soundFX.accept();
  reviewState.decisions[fieldId] = { action: 'accept' };
  refreshCard(fieldId);
  logActivity('accept', fieldId);
  showToast('success', 'Field Accepted', 'Value marked as correct and queued for publish.');
  apiPublishField(fieldId);
  updatePendingBadge();
  const product = getProductByFieldId(fieldId);
  if (typeof updateStats === 'function' && product) updateStats(product);
  if (typeof checkCompletion === 'function' && product) checkCompletion(product.id);
}

function handleEdit(fieldId) {
  const product = getProductByFieldId(fieldId);
  const field   = product?.fields.find(f => f.id === fieldId);
  if (!field) return;

  openEditModal(field, (correctedValue, reason) => {
    if (typeof flashCard === 'function') flashCard(fieldId, 'edit');
    if (typeof soundFX !== 'undefined') soundFX.edit();
    reviewState.decisions[fieldId] = { action: 'edit', correctedValue, reason };
    refreshCard(fieldId);
    logActivity('edit', fieldId, { correctedValue, reason, field });
    showToast('warning', 'Correction Saved', 'This will improve future extractions in this category.');
    apiPostCorrection({
      fieldId,
      productId: product.id,
      category: product.category,
      fieldName: field.name,
      originalValue: field.value,
      correctedValue,
      reason,
      timestamp: new Date().toISOString()
    });
    updatePendingBadge();
    if (typeof updateStats === 'function' && product) updateStats(product);
    if (typeof checkCompletion === 'function' && product) checkCompletion(product.id);
  });
}

function handleReject(fieldId) {
  if (typeof flashCard === 'function') flashCard(fieldId, 'reject');
  reviewState.decisions[fieldId] = { action: 'reject' };
  refreshCard(fieldId);
  logActivity('reject', fieldId);
  showToast('error', 'Field Rejected', 'Field will not be published. Flagged for re-extraction.');
  updatePendingBadge();
  const product = getProductByFieldId(fieldId);
  if (typeof updateStats === 'function' && product) updateStats(product);
  if (typeof checkCompletion === 'function' && product) checkCompletion(product.id);
}

function undoDecision(fieldId) {
  delete reviewState.decisions[fieldId];
  const product = getProductByFieldId(fieldId);
  if (product) {
    const field   = product.fields.find(f => f.id === fieldId);
    const newCard = createFieldCard(field, product.fields.indexOf(field));
    const oldCard = document.querySelector(`.field-card[data-field-id="${fieldId}"]`);
    if (oldCard) oldCard.replaceWith(newCard);
  }
  updatePendingBadge();
}

function refreshCard(fieldId) {
  const product = getProductByFieldId(fieldId);
  if (!product) return;
  const field   = product.fields.find(f => f.id === fieldId);
  const index   = product.fields.indexOf(field);
  const newCard = createFieldCard(field, index);
  const oldCard = document.querySelector(`.field-card[data-field-id="${fieldId}"]`);
  if (oldCard) oldCard.replaceWith(newCard);
  renderQueue();
}

function handleBatchAccept() {
  const product = MOCK_PRODUCTS.find(p => p.id === reviewState.selectedProductId);
  if (!product) return;
  let count = 0;
  product.fields.forEach(f => {
    if (!reviewState.decisions[f.id] && f.confidence >= 0.75) {
      reviewState.decisions[f.id] = { action: 'accept' };
      count++;
    }
  });
  if (count === 0) {
    showToast('info', 'Nothing to batch accept', 'No unreviewed fields with confidence ≥ 75%.');
    return;
  }
  if (typeof soundFX !== 'undefined') soundFX.batch();
  if (typeof launchConfetti === 'function') launchConfetti();
  renderFields(product);
  renderQueue();
  updatePendingBadge();
  if (typeof updateStats === 'function') updateStats(product);
  if (typeof checkCompletion === 'function') checkCompletion(product.id);
  showToast('success', `${count} Fields Accepted`, `All fields ≥ 75% confidence have been accepted.`);
}

function handleSubmitReview() {
  const product = MOCK_PRODUCTS.find(p => p.id === reviewState.selectedProductId);
  if (!product) return;
  const undecided = product.fields.filter(f => !reviewState.decisions[f.id]);
  if (undecided.length > 0) {
    showToast('warning', 'Incomplete Review', `${undecided.length} field(s) still need a decision.`);
    return;
  }
  if (typeof soundFX !== 'undefined') soundFX.complete();
  if (typeof launchConfetti === 'function') launchConfetti();
  showToast('success', 'Review Submitted', 'All corrections sent to the active learning pipeline.');
  logActivity('publish', null, { productName: product.name, sku: product.sku });
}

/* ── Evidence panel ────────────────────────────────────────── */
function showEvidence(field) {
  const container = document.getElementById('evidence-content');
  // Live diff at the top
  const diffHtml = (typeof buildLiveDiff === 'function') ? buildLiveDiff(field) : '';
  const groundingHtml = (typeof buildDocGroundingPreview === 'function') ? buildDocGroundingPreview(field) : '';

  const sourcesHtml = field.sources.map(s => `
    <div class="evidence-source">
      <div class="evidence-source-header">
        <span class="ev-source-icon">${sourceIcon(s.type)}</span>
        <span class="ev-source-name truncate">${s.doc}</span>
        <span class="ev-source-loc">${s.loc}</span>
      </div>
      <div class="evidence-snippet">${s.snippet}</div>
      <div class="conf-row">
        <span class="conf-label">Source confidence</span>
        <span class="conf-mini" style="color:${field.confidence >= 0.75 ? 'var(--clr-success-txt)' : field.confidence >= 0.5 ? 'var(--clr-warning-txt)' : 'var(--clr-danger-txt)'}">
          ${Math.round(field.confidence * 100)}%
        </span>
      </div>
    </div>
  `).join('');

  const conflictHtml = field.conflict ? `
    <div class="ev-conflict">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
      <p><strong>Source Conflict:</strong> ${field.conflictNote}</p>
    </div>
  ` : '';

  const suggestionMap = {
    accept: 'AI recommends accepting this field. Value is well-supported by available sources.',
    review: 'AI flags this field for mandatory human review. Conflicting signals detected.',
    edit:   'AI recommends editing this field. Extracted value may be incomplete or inaccurate.'
  };
  const suggestionColor = {
    accept: 'var(--clr-success-txt)',
    review: 'var(--clr-warning-txt)',
    edit:   'var(--clr-danger-txt)'
  };

  container.innerHTML = `
    <div class="evidence-block">
      <div class="evidence-field-name">Evidence for: ${field.name}</div>
      ${diffHtml}
      ${groundingHtml}
      ${sourcesHtml}
      ${conflictHtml}
      <div class="ev-reasoning">
        <h4>AI Reasoning</h4>
        <p>${field.reasoning}</p>
      </div>
      <div class="ai-suggestion-box">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
        <p style="color:${suggestionColor[field.aiSuggestion] || 'var(--clr-primary)'}">
          <strong>Suggestion:</strong> ${suggestionMap[field.aiSuggestion] || ''}
        </p>
      </div>
    </div>
  `;

  // Sync chatbot context
  const product = getProductByFieldId(field.id);
  if (product && typeof updateChatContext === 'function') updateChatContext(product, field);
}

function clearEvidence() {
  document.getElementById('evidence-content').innerHTML = `
    <div class="evidence-empty">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="36" height="36"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/></svg>
      <p>Click any field to see its source evidence</p>
    </div>`;
}

/* ── Keyboard shortcuts ─────────────────────────────────────── */
function setupKeyboardShortcuts() {
  document.addEventListener('keydown', (e) => {
    if (document.getElementById('edit-modal').classList.contains('hidden') === false) return;
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    if (!reviewState.selectedProductId) return;

    const product = MOCK_PRODUCTS.find(p => p.id === reviewState.selectedProductId);
    if (!product) return;

    const cards = document.querySelectorAll('.field-card');
    if (!cards.length) return;

    let focused = reviewState.focusedCardIndex;

    switch (e.key.toLowerCase()) {
      case 'tab':
        e.preventDefault();
        focused = (focused + 1) % cards.length;
        reviewState.focusedCardIndex = focused;
        cards[focused]?.focus();
        cards[focused]?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        break;
      case 'a': {
        const fId = cards[focused]?.dataset.fieldId;
        if (fId && !reviewState.decisions[fId]) handleAccept(fId);
        break;
      }
      case 'e': {
        const fId = cards[focused]?.dataset.fieldId;
        if (fId && !reviewState.decisions[fId]) handleEdit(fId);
        break;
      }
      case 'r': {
        const fId = cards[focused]?.dataset.fieldId;
        if (fId && !reviewState.decisions[fId]) handleReject(fId);
        break;
      }
    }
  });
}

/* ── Helpers ───────────────────────────────────────────────── */
function getProductByFieldId(fieldId) {
  return MOCK_PRODUCTS.find(p => p.fields.some(f => f.id === fieldId));
}

function updatePendingBadge() {
  let total = 0;
  MOCK_PRODUCTS.forEach(p => {
    p.fields.forEach(f => {
      if (!reviewState.decisions[f.id]) total++;
    });
  });
  const badge = document.getElementById('pending-count');
  if (badge) badge.textContent = total;
}

/* ── Edit Modal ─────────────────────────────────────────────── */
let _editCallback = null;

function openEditModal(field, callback) {
  _editCallback = callback;
  document.getElementById('modal-field-name').textContent = `Edit: ${field.name}`;
  document.getElementById('modal-original').textContent   = field.value;
  document.getElementById('modal-input').value            = field.value;
  document.getElementById('modal-reason').value           = '';
  document.getElementById('edit-modal').classList.remove('hidden');
  setTimeout(() => document.getElementById('modal-input').focus(), 50);
}

function closeEditModal() {
  document.getElementById('edit-modal').classList.add('hidden');
  _editCallback = null;
}

function saveEditModal() {
  const correctedValue = document.getElementById('modal-input').value.trim();
  const reason         = document.getElementById('modal-reason').value.trim();
  if (!correctedValue) {
    document.getElementById('modal-input').focus();
    return;
  }
  if (_editCallback) _editCallback(correctedValue, reason);
  closeEditModal();
}

/* ── Activity Log ───────────────────────────────────────────── */
const activityLog = [...SEED_ACTIVITY];

function logActivity(type, fieldId, extra = {}) {
  const product = fieldId ? getProductByFieldId(fieldId) : null;
  const field   = product?.fields.find(f => f.id === fieldId);

  const icons = { accept: '✓', edit: '✎', reject: '✕', publish: '↑' };
  const titles = {
    accept:  `Accepted: ${field?.name} → ${field?.value}`,
    reject:  `Rejected: ${field?.name}`,
    edit:    `Corrected: ${field?.name} → ${extra.correctedValue}`,
    publish: `Submitted review for ${extra.productName} (${extra.sku})`
  };
  const details = {
    accept:  `${product?.name} · ${product?.sku} · Confidence: ${Math.round((field?.confidence || 0) * 100)}%`,
    reject:  `${product?.name} · ${product?.sku} · Value was not found in sources`,
    edit:    `${product?.name} · AI predicted "${field?.value}" — corrected to "${extra.correctedValue}"${extra.reason ? ` · Reason: ${extra.reason}` : ''}`,
    publish: `All field decisions submitted. Active learning pipeline notified.`
  };

  const entry = {
    id: `act-${Date.now()}`,
    type,
    icon: icons[type] || '·',
    title: titles[type] || type,
    detail: details[type] || '',
    time: new Date().toISOString(),
    learnFlag: type === 'edit'
  };
  activityLog.unshift(entry);
  renderActivityLog();
}

function renderActivityLog() {
  const list = document.getElementById('activity-list');
  if (!list) return;
  list.innerHTML = activityLog.map(item => `
    <div class="activity-item">
      <div class="activity-dot ${item.type}">${item.icon}</div>
      <div class="activity-body">
        <div class="activity-title">
          ${item.title}
          ${item.learnFlag ? `<span class="activity-tag learn">⚡ Active Learning</span>` : ''}
        </div>
        <div class="activity-detail">${item.detail}</div>
        <div class="activity-time">${formatRelativeTime(item.time)}</div>
      </div>
    </div>
  `).join('');
}

function formatRelativeTime(isoString) {
  const diff = Date.now() - new Date(isoString).getTime();
  const mins  = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  if (mins < 1)    return 'just now';
  if (mins < 60)   return `${mins}m ago`;
  if (hours < 24)  return `${hours}h ago`;
  return new Date(isoString).toLocaleDateString();
}
