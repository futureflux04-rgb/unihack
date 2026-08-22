/* ============================================================
   CatalogIQ — AI Chatbot (Feature 6)
   RAG-based chatbot: Catalog Q&A + Reviewer Assistant modes
   ============================================================ */

/* ── State ─────────────────────────────────────────────────── */
const chatState = {
  mode: 'qa',
  messages: [],
  isTyping: false,
  contextProduct: null,
  contextField: null
};

/* ── Groq API Integration ────────────────────────────────────── */
function getGroqApiKey() {
  return localStorage.getItem('catalogiq_groq_key') || '';
}
const GROQ_MODEL      = 'openai/gpt-oss-20b';
const GROQ_FALLBACKS = ['openai/gpt-oss-20b', 'qwen/qwen3.6-27b', 'openai/gpt-oss-120b'];
const GROQ_ENDPOINT   = 'https://api.groq.com/openai/v1/chat/completions';

/**
 * Build the catalog knowledge dump injected into the system prompt.
 * Includes all products, fields, confidence scores and source snippets.
 */
function buildCatalogContext() {
  return MOCK_PRODUCTS.map(p => {
    const fields = p.fields.map(f => {
      const sources = f.sources.map(s => `    • [${s.type.toUpperCase()}] ${s.doc} (${s.loc}): "${s.snippet.replace(/<\/?mark>/g, '')}"`).join('\n');
      return `  Field ID: ${f.id}
  Name: ${f.name}
  Value: ${f.value}
  Confidence: ${Math.round(f.confidence * 100)}%
  Conflict: ${f.conflict ? 'YES — ' + f.conflictNote : 'No'}
  AI Reasoning: ${f.reasoning}
  Sources:\n${sources}`;
    }).join('\n\n');
    return `Product: ${p.name} | SKU: ${p.sku} | Category: ${p.category}
${fields}`;
  }).join('\n\n---\n\n');
}

/**
 * Build a context-aware system prompt for the given mode.
 */
function buildSystemPrompt(mode, context) {
  const catalogDump = buildCatalogContext();

  const basePrompt = `You are CatalogIQ Assistant — a friendly and intelligent AI embedded in an industrial product catalog intelligence platform.

You have access to the following extracted product catalog data (10 industrial products across Electrical, Mechanical, Lighting, Thermal, Robotics, Sensory, Hydraulics, Safety, Energy, and Filtration categories):

=== CATALOG DATA ===
${catalogDump}
=== END CATALOG DATA ===

CORE BEHAVIOR:
- You are friendly, helpful, and conversational. Respond naturally to greetings and casual messages.
- For greetings like "hi", "hello", "how are you" — respond warmly and briefly explain what you can help with.
- For catalog questions — answer using the catalog data and cite fields with [[fieldId:FIELD_ID]].
- For questions about products NOT in the catalog (e.g., laptops, phones, cars) — politely say it's not in this industrial catalog, and briefly suggest what IS available.
- For general knowledge questions (not catalog-related) — you may answer helpfully in 1-2 sentences, then gently redirect to the catalog if relevant.
- NEVER refuse to respond. Always say something helpful.
- When referencing a specific catalog field, append [[fieldId:FIELD_ID]] at the end of the sentence.
- Use **bold** for product names and values.
- If a source has conflicting values, mention both and recommend the authoritative one.`;

  if (mode === 'reviewer') {
    const productCtx = context?.product
      ? `\nCURRENT REVIEW CONTEXT:\nProduct: ${context.product.name} (${context.product.sku})\n${context.field ? `Reviewing field: "${context.field.name}" — Current AI value: "${context.field.value}" — Confidence: ${Math.round(context.field.confidence * 100)}%` : 'No specific field selected.'}`
      : '';
    return `${basePrompt}

You are in REVIEWER ASSISTANT mode. Your job is to:
1. Explain why specific fields were flagged (low confidence or source conflicts).
2. Recommend Accept, Edit, or Reject for fields based on evidence.
3. Explain AI extraction reasoning in simple terms.
4. Mention past correction patterns when relevant.
5. Be concise and action-oriented — reviewers are busy.
6. For casual messages, respond briefly and redirect to review tasks.
${productCtx}`;
  }

  return `${basePrompt}

You are in CATALOG Q&A mode. You can:
- Answer any question about the 10 industrial products in the catalog above.
- Compare products across categories.
- Explain specifications, certifications, and source conflicts.
- Respond warmly to casual conversation while staying focused on the catalog.
- If asked about products outside this catalog, briefly explain what categories ARE available.`;
}

/**
 * Parse [[fieldId:xxx]] markers from AI text and return { text, citations }.
 */
function parseGroqResponse(rawContent) {
  const citations = [];
  const seen      = new Set();

  // Extract all [[fieldId:xxx]] markers
  const citationRegex = /\[\[fieldId:([\w-]+)\]\]/g;
  let match;
  while ((match = citationRegex.exec(rawContent)) !== null) {
    const fieldId = match[1];
    if (seen.has(fieldId)) continue;
    seen.add(fieldId);

    // Look up field details for the citation label
    const entry = KNOWLEDGE_BASE.find(f => f.fieldId === fieldId);
    if (entry) {
      citations.push({
        fieldId,
        label: `${entry.sku} · ${entry.fieldName}`,
        source: entry.productName
      });
    }
  }

  // Strip citation markers from display text
  const cleanText = rawContent.replace(citationRegex, '').replace(/\s{2,}/g, ' ').trim();
  return { text: cleanText, citations };
}

/**
 * Real Groq API call with RAG system prompt.
 * Falls back to mock response on network error.
 */
async function apiChat(query, mode, context) {
  // Build conversation history (last 8 messages for context window)
  const history = chatState.messages.slice(-8).map(m => ({
    role: m.role === 'ai' ? 'assistant' : 'user',
    content: m.text
  }));

  const messages = [
    { role: 'system',    content: buildSystemPrompt(mode, context) },
    ...history,
    { role: 'user',      content: query }
  ];

  try {
    const response = await fetch(GROQ_ENDPOINT, {
      method: 'POST',
      headers: {
        'Content-Type':  'application/json',
        'Authorization': `Bearer ${GROQ_API_KEY}`
      },
      body: JSON.stringify({
        model:       GROQ_MODEL,
        messages,
        temperature: 0.3,      // Low temp for factual catalog Q&A
        max_tokens:  800,
        stream:      false
      })
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      console.error('[Groq] API error', response.status, err);
      throw new Error(`Groq API ${response.status}: ${err?.error?.message || 'Unknown error'}`);
    }

    const data       = await response.json();
    const rawContent = data.choices?.[0]?.message?.content ?? '';
    return parseGroqResponse(rawContent);

  } catch (err) {
    console.warn('[Groq] Falling back to mock. Reason:', err.message);
    // Graceful fallback to local mock engine
    return generateMockResponse(query, mode, context);
  }
}

/* ── Init ───────────────────────────────────────────────────── */
function initChatbot() {
  renderSuggestedQuestions();
  renderWelcomeMessage();
  setupChatInput();
  setupModeToggle();
  setupClearChat();
}

function setupChatInput() {
  const input = document.getElementById('chat-input');
  const btn   = document.getElementById('send-btn');

  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    btn.disabled = !input.value.trim();
  });
  btn.addEventListener('click', sendMessage);
  btn.disabled = true;
}

function setupModeToggle() {
  document.getElementById('mode-qa').addEventListener('click',       () => switchMode('qa'));
  document.getElementById('mode-reviewer').addEventListener('click', () => switchMode('reviewer'));
}

function setupClearChat() {
  document.getElementById('btn-clear-chat').addEventListener('click', () => {
    chatState.messages = [];
    document.getElementById('chat-messages').innerHTML = '';
    renderWelcomeMessage();
    if (typeof soundFX !== 'undefined') soundFX.edit();
    if (typeof showToast === 'function') showToast('info', 'Chat Cleared', 'Conversation memory has been reset.');
  });
}

/* ── Mode switching ─────────────────────────────────────────── */
function switchMode(mode) {
  chatState.mode = mode;

  document.getElementById('mode-qa').classList.toggle('active',       mode === 'qa');
  document.getElementById('mode-reviewer').classList.toggle('active', mode === 'reviewer');

  const titles    = { qa: 'Catalog Q&A', reviewer: 'Reviewer Assistant' };
  const subtitles = {
    qa:       'Ask me anything about your product catalog',
    reviewer: 'I can explain extraction decisions and guide your review'
  };

  document.getElementById('chat-title').textContent    = titles[mode];
  document.getElementById('chat-subtitle').textContent = subtitles[mode];
  document.getElementById('mode-indicator').textContent = titles[mode];
  document.getElementById('chat-input').placeholder    = mode === 'qa'
    ? 'Ask about any product, field, or spec...'
    : 'Ask about the current field, source conflict, or extraction logic...';

  renderSuggestedQuestions();

  const contextEl = document.getElementById('chat-context');
  contextEl.style.display = (mode === 'reviewer' && chatState.contextProduct) ? 'block' : 'none';
}

function updateChatContext(product, field) {
  chatState.contextProduct = product;
  chatState.contextField   = field;

  if (chatState.mode === 'reviewer') {
    const contextEl = document.getElementById('chat-context');
    const cardEl    = document.getElementById('context-card');
    contextEl.style.display = 'block';
    cardEl.innerHTML = `
      <div class="context-product">${product.name}</div>
      <div class="context-field" style="font-size:var(--text-xs);color:var(--clr-text-3);margin-top:2px">${product.sku}</div>
      ${field ? `<div class="context-field" style="margin-top:var(--sp-2)">Reviewing: <strong>${field.name}</strong></div>` : ''}
    `;
  }
}

/* ── API Key Usage & Question Quota Limit ─────────────────────── */
const MAX_QUESTIONS_PER_KEY = 100;

function getApiKeyUsage() {
  const key = getGroqApiKey();
  return parseInt(localStorage.getItem('groq_quota_' + key) || '0', 10);
}

function incrementApiKeyUsage() {
  const key = getGroqApiKey();
  const current = getApiKeyUsage();
  const next = current + 1;
  localStorage.setItem('groq_quota_' + key, next.toString());
  updateQuotaBadge();
  return next;
}

function resetApiKeyUsage() {
  const key = getGroqApiKey();
  localStorage.removeItem('groq_quota_' + key);
  updateQuotaBadge();
}

function updateQuotaBadge() {
  const badge = document.getElementById('groq-quota-badge');
  const usage = getApiKeyUsage();
  if (badge) {
    badge.textContent = `Quota: ${usage}/${MAX_QUESTIONS_PER_KEY} used`;
    if (usage >= MAX_QUESTIONS_PER_KEY) {
      badge.style.background = 'rgba(239,68,68,0.2)';
      badge.style.color = '#f87171';
      badge.style.borderColor = 'rgba(239,68,68,0.4)';
    } else {
      badge.style.background = 'rgba(59,130,246,0.15)';
      badge.style.color = '#60a5fa';
      badge.style.borderColor = 'rgba(59,130,246,0.3)';
    }
  }
}

/* ── Suggested questions ────────────────────────────────────── */
function renderSuggestedQuestions() {
  const list = document.getElementById('suggested-list');
  if (!list) return;
  const suggestions = chatState.mode === 'qa' ? QA_SUGGESTIONS : REVIEWER_SUGGESTIONS;
  
  list.innerHTML = suggestions.map((q, i) => `
    <button class="suggestion-chip" onclick="sendSuggestion(this.dataset.q)" data-q="${q}" style="animation-delay: ${i * 30}ms">
      ${q}
    </button>
  `).join('');
}

function sendSuggestion(question) {
  if (typeof soundFX !== 'undefined') soundFX.edit();
  document.getElementById('chat-input').value = question;
  sendMessage();
}

/* ── Welcome message ────────────────────────────────────────── */
function renderWelcomeMessage() {
  const welcomes = {
    qa: {
      text: "Hello! I'm **CatalogIQ Assistant** — I can answer questions about your product catalog, look up specs, and cross-reference information across all ingested sources.\n\nTry asking: *\"What is the voltage rating of SKU-4821?\"* or *\"Which products have IP67 protection?\"*",
      citations: []
    },
    reviewer: {
      text: "Hi! I'm in **Reviewer Assistant** mode. I can explain why the AI flagged specific fields, walk through source conflicts, and suggest accept/edit/reject decisions based on extraction evidence.\n\nSelect a product in the review queue to give me context, then ask me anything.",
      citations: []
    }
  };
  const w = welcomes[chatState.mode] || welcomes.qa;
  appendMessage('ai', w.text, w.citations, true);
  updateQuotaBadge();
}

/* ── Send message (Groq streaming) ──────────────────────────── */
async function sendMessage() {
  if (chatState.isTyping) return;
  const input = document.getElementById('chat-input');
  const query = input.value.trim();
  if (!query) return;

  const usage = getApiKeyUsage();
  if (usage >= MAX_QUESTIONS_PER_KEY) {
    _appendBubble('user', query, []);
    _appendBubble('ai', `⚠️ <strong>Question Quota Limit Reached (${MAX_QUESTIONS_PER_KEY}/${MAX_QUESTIONS_PER_KEY} questions answered)</strong><br><br>
This API key is set to answer <strong>exactly 2 questions</strong> per key.<br><br>
To ask more questions, please click the 🔑 <strong>API Key Settings</strong> button in the top header to enter a new API key or click <em>Reset Default</em>.`, []);
    input.value = '';
    if (typeof showToast === 'function') {
      showToast('warning', 'Quota Reached', `Limit of ${MAX_QUESTIONS_PER_KEY} questions reached for this API key.`);
    }
    return;
  }

  input.value = '';
  input.style.height = 'auto';
  document.getElementById('send-btn').disabled = true;
  chatState.isTyping = true;

  // Grab prior conversation history (excluding the new message)
  const priorHistory = chatState.messages.slice(-12).map(m => ({
    role: m.role === 'ai' ? 'assistant' : 'user',
    content: m.text
  }));

  // Render user bubble immediately
  _appendBubble('user', query, []);

  // Create empty AI bubble for streaming
  const { bubbleEl, metaEl } = _createStreamingBubble();

  const messages = [
    { role: 'system', content: buildSystemPrompt(chatState.mode, { product: chatState.contextProduct, field: chatState.contextField }) },
    ...priorHistory,
    { role: 'user', content: query }
  ];

  let fullContent = '';

  const onToken = (token) => {
    fullContent += token;
    const display = fullContent.replace(/\[\[fieldId:[\w-]+\]\]/g, '');
    bubbleEl.textContent = display;
    // Ensure streaming cursor stays at end
    if (!bubbleEl.querySelector('.stream-cursor')) {
      const cur = document.createElement('span');
      cur.className = 'stream-cursor';
      bubbleEl.appendChild(cur);
    }
    document.getElementById('chat-messages')?.scrollTo({ top: 99999, behavior: 'smooth' });
  };

  const onDone = ({ text, citations }) => {
    bubbleEl.innerHTML = renderMarkdown(text);
    const now     = new Date();
    const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const citHtml = citations.map(c => `
      <span class="citation-chip" onclick="handleCitationClick('${c.fieldId}')" title="${c.source}">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="10" height="10">
          <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/>
          <polyline points="14 2 14 8 20 8"/>
        </svg>${c.label}
      </span>`).join('');
    if (metaEl) metaEl.innerHTML = `<span class="msg-time">${timeStr}</span>${citHtml}`;
    chatState.isTyping = false;
    chatState.messages.push({ role: 'ai', text, citations, time: now });
    incrementApiKeyUsage();
    document.getElementById('send-btn').disabled = false;
    document.getElementById('chat-messages')?.scrollTo({ top: 99999, behavior: 'smooth' });
  };

  const apiKey = getGroqApiKey();
  let success = false;
  let lastError = null;

  for (const targetModel of GROQ_FALLBACKS) {
    try {
      const response = await fetch(GROQ_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${apiKey}` },
        body: JSON.stringify({ model: targetModel, messages, temperature: 0.3, max_tokens: 500, stream: true })
      });

      if (!response.ok) {
        const errBody = await response.json().catch(() => ({}));
        const errMsg = errBody?.error?.message || `HTTP ${response.status}`;
        throw new Error(errMsg);
      }

      const reader  = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value, { stream: true });
        for (const line of chunk.split('\n')) {
          if (!line.startsWith('data: ')) continue;
          const data = line.slice(6).trim();
          if (data === '[DONE]') continue;
          try {
            const json  = JSON.parse(data);
            const token = json.choices?.[0]?.delta?.content || '';
            if (token) onToken(token);
          } catch {}
        }
      }
      onDone(parseGroqResponse(fullContent));
      success = true;
      break;

    } catch (err) {
      console.warn(`[Groq Model Fallback] Model ${targetModel} failed:`, err.message);
      lastError = err;
      fullContent = '';
    }
  }

  if (!success) {
    console.error('[Groq All Models Failed]', lastError?.message);
    // Graceful RAG Knowledge Search Fallback if all models hit rate limits
    const localMock = generateMockResponse(query, chatState.mode, { product: chatState.contextProduct, field: chatState.contextField });
    onDone(localMock);
  }
}

function _appendBubble(role, text, citations) {
  const msgs = document.getElementById('chat-messages');
  const row  = document.createElement('div');
  row.className = `msg-row ${role}`;
  if (role === 'user') {
    row.innerHTML = `
      <div style="display:flex;flex-direction:column;align-items:flex-end;max-width:72%">
        <div class="msg-bubble user">${text}</div>
      </div>
      <div class="msg-avatar user">Me</div>`;
  }
  msgs.appendChild(row);
  chatState.messages.push({ role, text, citations, time: new Date() });
  msgs.scrollTo({ top: msgs.scrollHeight, behavior: 'smooth' });
}

function _createStreamingBubble() {
  const msgs    = document.getElementById('chat-messages');
  const row     = document.createElement('div');
  row.className = 'msg-row ai';

  const bubble = document.createElement('div');
  bubble.className = 'msg-bubble ai';

  const cur = document.createElement('span');
  cur.className = 'stream-cursor';
  bubble.appendChild(cur);

  const meta = document.createElement('div');
  meta.className = 'msg-meta';

  const avatarEl = document.createElement('div');
  avatarEl.className = 'msg-avatar ai';
  avatarEl.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>`;

  const wrapper = document.createElement('div');
  wrapper.style.cssText = 'display:flex;flex-direction:column;gap:4px;max-width:72%';
  wrapper.appendChild(bubble);
  wrapper.appendChild(meta);

  row.appendChild(avatarEl);
  row.appendChild(wrapper);
  msgs.appendChild(row);
  msgs.scrollTo({ top: msgs.scrollHeight, behavior: 'smooth' });
  return { bubbleEl: bubble, metaEl: meta };
}

/* ── Message rendering ──────────────────────────────────────── */
function appendMessage(role, text, citations = [], instant = false) {
  const msgs    = document.getElementById('chat-messages');
  const row     = document.createElement('div');
  row.className = `msg-row ${role}`;

  const avatarHtml = role === 'ai'
    ? `<div class="msg-avatar ai"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg></div>`
    : `<div class="msg-avatar user">Me</div>`;

  const now     = new Date();
  const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

  const citationHtml = citations.map(c => `
    <span class="citation-chip" onclick="handleCitationClick('${c.fieldId}')" title="${c.source}">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="10" height="10"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
      ${c.label}
    </span>
  `).join('');

  const bubble   = document.createElement('div');
  bubble.className = `msg-bubble ${role}`;

  row.innerHTML  = avatarHtml;
  row.appendChild(bubble);

  const meta = document.createElement('div');
  meta.className = 'msg-meta';
  meta.innerHTML = `<span class="msg-time">${timeStr}</span>${citationHtml}`;

  if (role === 'ai') {
    const wrapper = document.createElement('div');
    wrapper.style.cssText = 'display:flex;flex-direction:column;gap:4px;max-width:72%';
    wrapper.appendChild(bubble);
    wrapper.appendChild(meta);
    // Remove avatar, add wrapper
    row.innerHTML = avatarHtml;
    row.appendChild(wrapper);
  } else {
    row.innerHTML = '';
    const wrapper = document.createElement('div');
    wrapper.style.cssText = 'display:flex;flex-direction:column;align-items:flex-end;gap:4px;max-width:72%';
    wrapper.appendChild(bubble);
    row.appendChild(wrapper);
    row.appendChild(document.createElement('div')); // placeholder for avatar
    row.lastChild.outerHTML; // just append avatar at end for user
    row.innerHTML = `<div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;max-width:72%"><div class="msg-bubble user"></div></div><div class="msg-avatar user">Me</div>`;
    row.querySelector('.msg-bubble').textContent = text;
  }

  msgs.appendChild(row);

  if (role === 'ai') {
    const bubbleEl = row.querySelector('.msg-bubble');
    if (instant) {
      bubbleEl.innerHTML = renderMarkdown(text);
      row.querySelector('.msg-meta')?.innerHTML ?? '';
    } else {
      typewriterEffect(bubbleEl, text, () => {
        const metaEl = row.querySelector('.msg-meta');
        if (metaEl) metaEl.innerHTML = `<span class="msg-time">${timeStr}</span>${citationHtml}`;
      });
    }
  }

  // Scroll to bottom
  msgs.scrollTo({ top: msgs.scrollHeight, behavior: 'smooth' });
  chatState.messages.push({ role, text, citations, time: now });
}

/* ── Typewriter effect ──────────────────────────────────────── */
function typewriterEffect(element, text, onDone) {
  const rendered = renderMarkdown(text);
  element.innerHTML = '';
  const temp = document.createElement('div');
  temp.innerHTML = rendered;
  const fullText = temp.textContent;

  // For rich content, type plain text then swap to full HTML
  let i = 0;
  const speed = Math.max(8, Math.min(20, 1200 / fullText.length)); // adaptive speed
  const tick = () => {
    if (i < fullText.length) {
      i = Math.min(i + 2, fullText.length); // 2 chars per frame for speed
      element.textContent = fullText.slice(0, i);
      setTimeout(tick, speed);
    } else {
      element.innerHTML = rendered;
      if (onDone) onDone();
    }
  };
  tick();
}

/* ── Markdown renderer (minimal) ────────────────────────────── */
function renderMarkdown(text) {
  return text
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g,     '<em>$1</em>')
    .replace(/`(.+?)`/g,       '<code style="font-family:var(--font-mono);background:var(--clr-bg-4);padding:1px 5px;border-radius:4px;font-size:0.9em">$1</code>')
    .replace(/\n\n/g,          '</p><p style="margin-top:0.75em">')
    .replace(/\n/g,            '<br>')
    .replace(/^/, '<p>')
    .replace(/$/, '</p>');
}

/* ── Typing indicator ───────────────────────────────────────── */
function showTypingIndicator() {
  const msgs = document.getElementById('chat-messages');
  const row  = document.createElement('div');
  row.className = 'msg-row ai';
  row.id = 'typing-indicator';
  row.innerHTML = `
    <div class="msg-avatar ai">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
        <rect x="3" y="11" width="18" height="11" rx="2"/>
        <path d="M7 11V7a5 5 0 0110 0v4"/>
      </svg>
    </div>
    <div class="msg-bubble ai">
      <div class="typing-indicator">
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
        <div class="typing-dot"></div>
      </div>
    </div>
  `;
  msgs.appendChild(row);
  msgs.scrollTo({ top: msgs.scrollHeight, behavior: 'smooth' });
}

function hideTypingIndicator() {
  document.getElementById('typing-indicator')?.remove();
}

/* ── Citation click handler ─────────────────────────────────── */
function handleCitationClick(fieldId) {
  if (!fieldId) return;
  const product = MOCK_PRODUCTS.find(p => p.fields.some(f => f.id === fieldId));
  const field   = product?.fields.find(f => f.id === fieldId);
  if (!product || !field) return;

  // Switch to review view and show evidence
  navigateTo('review');
  setTimeout(() => {
    selectProduct(product.id);
    setTimeout(() => {
      showEvidence(field);
      const card = document.querySelector(`.field-card[data-field-id="${fieldId}"]`);
      card?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      card?.classList.add('selected');
    }, 150);
  }, 100);
  showToast('info', 'Jumped to Source', `Showing evidence for "${field.name}" in ${product.name}`);
}

/* ── Mock RAG response engine ───────────────────────────────── */
function generateMockResponse(query, mode, context) {
  const q = query.toLowerCase();

  if (mode === 'reviewer') {
    return generateReviewerResponse(q, context);
  }
  return generateQAResponse(q);
}

function generateQAResponse(q) {
  // Search knowledge base
  const results = searchKnowledgeBase(q);

  // Specific field lookups
  if (q.includes('voltage') || q.includes('4821')) {
    const field   = findField('f-001-01');
    const product = MOCK_PRODUCTS.find(p => p.id === 'prod-001');
    return {
      text: `**SKU-4821 — Industrial Motor Controller**\n\nThe input voltage range is **${field.value}** ±10% nominal.\n\n⚠️ Note: There is a source conflict on this field. The PDF datasheet specifies the full range (380–480V AC), while the CSV catalog entry shows only 480V. The datasheet value has been used as it is the more authoritative source.\n\nConfidence score: **${Math.round(field.confidence * 100)}%**`,
      citations: [
        { label: 'datasheet_mc4821.pdf · p.3', source: 'PDF datasheet', fieldId: 'f-001-01' },
        { label: 'product_specs.csv · r.14',    source: 'CSV catalog',   fieldId: 'f-001-01' }
      ]
    };
  }

  if (q.includes('ip67') || q.includes('ip rating') || q.includes('waterproof')) {
    return {
      text: `**Products with IP67 Protection**\n\nI found **1 product** in the catalog with a confirmed IP67 ingress protection rating:\n\n- **SKU-7156 — LED Strip Lighting Module** — IP67 (dust-tight, submersible up to 1m/30min). Confidence: 96% — confirmed by both the PDF spec sheet and the supplier URL.\n\nAlso note: **SKU-4821 (Motor Controller)** has a disputed IP rating — the datasheet says IP54, but the product nameplate image shows IP65. This field is flagged for human review.`,
      citations: [
        { label: 'led_spec_sheet.pdf · p.1',    source: 'Spec sheet', fieldId: 'f-003-03' },
        { label: 'supplier-catalog.com',          source: 'URL',        fieldId: 'f-003-03' }
      ]
    };
  }

  if (q.includes('led') || q.includes('lumen') || q.includes('luminous') || q.includes('flux')) {
    const field = findField('f-003-02');
    return {
      text: `**SKU-7156 — LED Strip Lighting Module — Luminous Flux**\n\nThis field has a **source conflict** and very low confidence (**${Math.round(field.confidence * 100)}%**).\n\n- Supplier marketing page: **1800 lm/m** (estimated typical)\n- Certified LM-80 test report: **1650 lm/m** (measured at 25°C)\n\nThe 9% discrepancy is common between marketing copy and independently measured values. **Recommendation: Edit to 1650 lm/m** — the IES LM-80 measurement is the authoritative figure for catalog accuracy.`,
      citations: [
        { label: 'supplier-catalog.com',        source: 'Marketing copy',   fieldId: 'f-003-02' },
        { label: 'led_spec_sheet.pdf · p.2',   source: 'LM-80 test report', fieldId: 'f-003-02' }
      ]
    };
  }

  if (q.includes('confidence') || q.includes('lowest') || q.includes('flagged') || q.includes('list')) {
    const sorted = [...KNOWLEDGE_BASE].sort((a, b) => a.confidence - b.confidence).slice(0, 5);
    const rows   = sorted.map(f => `- **${f.fieldName}** (${f.sku}) — ${Math.round(f.confidence * 100)}% confidence${f.conflict ? ' ⚠️ Conflict' : ''}`).join('\n');
    return {
      text: `**Lowest Confidence Fields (requiring review)**\n\n${rows}\n\nThese fields are routed to human review because their confidence scores fall below the auto-approval threshold of 75%.`,
      citations: sorted.slice(0, 2).map(f => ({ label: `${f.sku} · ${f.fieldName}`, source: f.productName, fieldId: f.fieldId }))
    };
  }

  if (q.includes('conflict') || q.includes('disagree')) {
    const conflicted = KNOWLEDGE_BASE.filter(f => f.conflict);
    const list = conflicted.map(f => `- **${f.fieldName}** (${f.sku} — ${f.productName})`).join('\n');
    return {
      text: `**Fields with Source Conflicts**\n\nI found **${conflicted.length} fields** where sources disagree:\n\n${list}\n\nConflicts occur when multiple source documents (PDF, CSV, URL, image) provide different values for the same attribute. These fields always require human review regardless of confidence score.`,
      citations: conflicted.slice(0, 2).map(f => ({ label: `${f.sku} · ${f.fieldName}`, source: f.productName, fieldId: f.fieldId }))
    };
  }

  if (q.includes('pressure') || q.includes('valve') || q.includes('2934')) {
    const field = findField('f-002-01');
    return {
      text: `**SKU-2934 — High-Pressure Valve Assembly**\n\nMax working pressure: **${field.value}** at 70°F.\n\nThis value is confirmed by two independent sources with **${Math.round(field.confidence * 100)}% confidence** — the highest confidence field for this product. Body material is 316L Stainless Steel (confirmed by both CSV and PDF). The only unconfirmed field is the Flow Coefficient (Cv = 4.2), which comes from a single source only.`,
      citations: [
        { label: 'valve_catalog.csv · r.67',  source: 'CSV catalog',  fieldId: 'f-002-01' },
        { label: 'valve_datasheet.pdf · p.2', source: 'PDF datasheet', fieldId: 'f-002-01' }
      ]
    };
  }

  // Fallback: general response
  if (results.length > 0) {
    const top = results[0];
    return {
      text: `Based on my search of the catalog, I found relevant information in **${top.productName}** (${top.sku}):\n\n**${top.fieldName}**: ${top.value}\nConfidence: ${Math.round(top.confidence * 100)}%\n\nWould you like more details about this product or a specific field?`,
      citations: [{ label: `${top.sku} · ${top.fieldName}`, source: top.productName, fieldId: top.fieldId }]
    };
  }

  return {
    text: `I searched the catalog for *"${q}"* but couldn't find a direct match.\n\nI have data on **${MOCK_PRODUCTS.length} products** across categories: Electrical, Mechanical, Lighting, and Thermal.\n\nTry asking about a specific SKU (e.g., SKU-4821), a field name (e.g., voltage, pressure), or an attribute (e.g., IP rating, certifications).`,
    citations: []
  };
}

function generateReviewerResponse(q, context) {
  const product = context?.product;
  const field   = context?.field;

  if (!product) {
    return {
      text: `I'm in **Reviewer Assistant** mode, but I don't have a product context yet.\n\nPlease **select a product** from the review queue on the left, and optionally click a specific field card to give me full context. Then I can explain extraction decisions, flag risks, and guide your review.`,
      citations: []
    };
  }

  if (q.includes('why') && q.includes('flag')) {
    const flagged = product.fields.filter(f => f.confidence < 0.75 || f.conflict);
    const list    = flagged.map(f => `- **${f.name}** — ${f.conflict ? 'Source conflict' : `Low confidence (${Math.round(f.confidence * 100)}%)`}`).join('\n');
    return {
      text: `**Why fields were flagged in ${product.name} (${product.sku})**\n\n${list}\n\nFields are routed to human review when:\n1. Confidence score is below the 75% auto-approval threshold\n2. Multiple sources provide conflicting values\n3. Single-source extraction with no cross-validation`,
      citations: flagged.slice(0, 2).map(f => ({ label: `${f.name}`, source: product.name, fieldId: f.id }))
    };
  }

  if (q.includes('confidence') || q.includes('score') || (q.includes('explain') && field)) {
    const targetField = field || product.fields.find(f => f.confidence < 0.6);
    if (targetField) {
      return {
        text: `**Confidence breakdown for "${targetField.name}"**\n\nCurrent score: **${Math.round(targetField.confidence * 100)}%**\n\n${targetField.reasoning}\n\n**Sources consulted:** ${targetField.sources.length}\n${targetField.sources.map(s => `- ${s.doc} (${s.type.toUpperCase()})`).join('\n')}\n\n${targetField.conflict ? `⚠️ **Conflict detected:** ${targetField.conflictNote}` : '✓ No source conflicts'}`,
        citations: targetField.sources.map(s => ({ label: s.doc, source: product.name, fieldId: targetField.id }))
      };
    }
  }

  if (q.includes('accept') || q.includes('reject') || q.includes('should i') || q.includes('recommend')) {
    const targetField = field || product.fields.find(f => !reviewState.decisions[f.id]);
    if (targetField) {
      const suggMap = {
        accept: `✓ **Accept** this field. The extraction is well-supported and the value is consistent with the product category.`,
        edit:   `✎ **Edit** this field. The AI-extracted value is likely inaccurate or incomplete — check the evidence panel for the recommended correction.`,
        review: `👁 **Review carefully.** There are conflicting signals. Human judgment is required to determine the correct value.`
      };
      return {
        text: `**Recommendation for "${targetField.name}"**\n\n${suggMap[targetField.aiSuggestion] || ''}\n\n${targetField.reasoning}`,
        citations: [{ label: targetField.name, source: product.name, fieldId: targetField.id }]
      };
    }
  }

  if (q.includes('similar') || q.includes('past') || q.includes('previous') || q.includes('correction')) {
    const cat = product.category;
    const relevant = SEED_ACTIVITY.filter(a => a.type === 'edit').slice(0, 2);
    return {
      text: `**Previous corrections in similar categories**\n\nBased on reviewer history, the most common corrections in the **${cat}** category involve:\n\n- Units inconsistency (e.g., kW vs W, PSI vs bar)\n- Abbreviation expansion (e.g., "SS" → "Stainless Steel")\n- Range vs. nominal value confusion\n\n**Recent corrections logged:**\n${relevant.map(a => `- ${a.title}`).join('\n')}\n\nThese corrections have been fed back as few-shot examples to improve future extraction in this category.`,
      citations: []
    };
  }

  // Context-aware fallback
  return {
    text: `I'm reviewing **${product.name}** (${product.sku}) with you.\n\n${field ? `Currently looking at field: **${field.name}** (${Math.round(field.confidence * 100)}% confidence).\n\n${field.reasoning}` : `This product has **${product.fields.length} fields** to review, with average confidence of **${Math.round(product.avgConfidence * 100)}%**.\n\nYou can ask me about specific fields, source conflicts, or why the AI flagged something.`}`,
    citations: field ? [{ label: field.name, source: product.name, fieldId: field.id }] : []
  };
}

/* ── Knowledge base search ──────────────────────────────────── */
function searchKnowledgeBase(query) {
  const words = query.toLowerCase().split(/\s+/).filter(w => w.length > 2);
  return KNOWLEDGE_BASE.filter(entry => {
    const searchText = `${entry.productName} ${entry.sku} ${entry.fieldName} ${entry.value} ${entry.category}`.toLowerCase();
    return words.some(w => searchText.includes(w));
  }).slice(0, 5);
}

function findField(fieldId) {
  return KNOWLEDGE_BASE.find(f => f.fieldId === fieldId) || KNOWLEDGE_BASE[0];
}

/* ── Utility ─────────────────────────────────────────────────── */
function delay(ms) { return new Promise(r => setTimeout(r, ms)); }

/* ── API Key Management ─────────────────────────────────────── */
function openApiKeyModal() {
  const currentKey = getGroqApiKey();
  const input = document.getElementById('groq-key-input');
  if (input) input.value = currentKey;
  document.getElementById('api-key-modal')?.classList.remove('hidden');
  if (typeof soundFX !== 'undefined') soundFX.edit();
}

function closeApiKeyModal() {
  document.getElementById('api-key-modal')?.classList.add('hidden');
}

function saveApiKey() {
  const input = document.getElementById('groq-key-input');
  const key = input?.value.trim();
  if (key) {
    localStorage.setItem('catalogiq_groq_key', key);
    resetApiKeyUsage();
    if (typeof showToast === 'function') showToast('success', 'Groq API Key Saved', 'Chatbot API key updated. Quota reset for new key.');
    if (typeof soundFX !== 'undefined') soundFX.accept();
  }
  closeApiKeyModal();
}

function resetApiKey() {
  localStorage.removeItem('catalogiq_groq_key');
  const input = document.getElementById('groq-key-input');
  if (input) input.value = '';
  resetApiKeyUsage();
  if (typeof showToast === 'function') showToast('info', 'Default Key Cleared', 'Cleared Groq API key.');
}
