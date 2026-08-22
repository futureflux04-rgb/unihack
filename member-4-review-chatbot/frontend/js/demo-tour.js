/* ============================================================
   CatalogIQ — Interactive 1-Minute Demo Script & Auto-Tour
   Automated presenter tour & interactive presentation modal
   ============================================================ */

const demoTour = {
  active: false,
  currentStep: 0,
  timer: null,

  steps: [
    {
      title: 'Step 1: Multi-Category Review Queue (Feature 4)',
      speech: 'Here is our Review Queue covering 10 industrial categories with live progress rings and confidence scoring.',
      action: async () => {
        navigateTo('review');
        document.querySelector('.filter-chip[data-filter="conflicts"]')?.click();
        showDemoSpotlight('#queue-list', 'Filtering queue for multi-source conflict fields...');
      }
    },
    {
      title: 'Step 2: Inspect Conflicted Product (SKU-6604)',
      speech: 'We select the 6-Axis Collaborative Robot Arm. Notice the low-confidence pulse alert on Payload Capacity.',
      action: async () => {
        selectProduct('prod-005');
        await delay(350);
        const card = document.querySelector('.field-card[data-field-id="f-005-01"]');
        if (card) {
          card.click();
          showDemoSpotlight(card, 'Focusing on conflicted Payload Capacity field (5kg nominal vs 7kg peak)...');
        }
      }
    },
    {
      title: 'Step 3: Visual Grounding & Live Diff (Traceability)',
      speech: 'On the right, our Live Extraction Diff and Visual OCR Bounding Box show the exact PDF source snippet and coordinate grounding.',
      action: async () => {
        showDemoSpotlight('#evidence-content', 'Live Extraction Diff & Optical Bounding Box active in Evidence panel.');
      }
    },
    {
      title: 'Step 4: AI Auto-Resolve with Groq Llama 3.3 70B',
      speech: 'Watch our AI Auto-Resolve synthesize the conflict in real time using Groq Llama 3.3 70B and log the correction to Active Learning.',
      action: async () => {
        await autoResolveField('f-005-01');
        showDemoSpotlight('.field-card[data-field-id="f-005-01"]', 'Groq synthesized the canonical 5kg payload and logged Active Learning correction!');
      }
    },
    {
      title: 'Step 5: RAG Chatbot with Citation Chips (Feature 6)',
      speech: 'Now switching to the AI Assistant. Watch token streaming from Groq with clickable source citation chips.',
      action: async () => {
        navigateTo('chatbot');
        await delay(300);
        const input = document.getElementById('chat-input');
        if (input) {
          input.value = 'What is the ATEX hazardous zone rating for the flame detector (SKU-1845)?';
          sendMessage();
        }
        showDemoSpotlight('.chat-main', 'Streaming factual answer with interactive citation chip [[SKU-1845]]...');
      }
    },
    {
      title: 'Step 6: Batch Accept & Celebration Milestone',
      speech: 'Reviewers can batch-approve high confidence items and receive instant celebratory feedback!',
      action: async () => {
        navigateTo('review');
        selectProduct('prod-002');
        await delay(400);
        handleBatchAccept();
        showDemoSpotlight('#stats-bar', 'Batch accepted high confidence fields with live confetti explosion!');
      }
    }
  ],

  openModal() {
    let modal = document.getElementById('demo-script-modal');
    if (!modal) {
      this.createModalDOM();
      modal = document.getElementById('demo-script-modal');
    }
    modal.classList.remove('hidden');
    if (typeof soundFX !== 'undefined') soundFX.edit();
  },

  closeModal() {
    document.getElementById('demo-script-modal')?.classList.add('hidden');
  },

  createModalDOM() {
    const modal = document.createElement('div');
    modal.id = 'demo-script-modal';
    modal.className = 'modal-overlay hidden';
    modal.innerHTML = `
      <div class="modal demo-modal" style="max-width: 600px;">
        <div class="modal-header" style="background: linear-gradient(90deg, var(--clr-primary-dim), transparent);">
          <div style="display:flex;align-items:center;gap:var(--sp-2)">
            <span style="font-size:20px">🎙️</span>
            <div>
              <h3 style="font-size:var(--text-md)">1-Minute Presentation Guide</h3>
              <div style="font-size:var(--text-xs);color:var(--clr-text-3)">Live demo cheatsheet for presenting Member 4 features</div>
            </div>
          </div>
          <button class="icon-btn" onclick="demoTour.closeModal()">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
        <div class="modal-body" style="max-height: 440px; overflow-y: auto; display: flex; flex-direction: column; gap: var(--sp-3);">
          
          <div style="background: hsla(220, 82%, 60%, 0.1); border: 1px solid var(--clr-primary-glow); padding: 12px; border-radius: var(--r-md); display: flex; align-items: center; justify-content: space-between;">
            <div>
              <div style="font-size:var(--text-sm);font-weight:700;color:var(--clr-text-1)">⚡ Autopilot Mode</div>
              <div style="font-size:var(--text-xs);color:var(--clr-text-2)">Runs the entire 1-minute live walkthrough automatically</div>
            </div>
            <button class="btn btn-primary btn-sm" onclick="demoTour.startAutoTour()" style="box-shadow: 0 0 16px var(--clr-primary-glow);">
              ▶ Run Auto-Tour
            </button>
          </div>

          ${this.steps.map((s, idx) => `
            <div class="demo-step-card">
              <div class="demo-step-header">
                <span class="demo-step-num">${idx + 1}</span>
                <span class="demo-step-title">${s.title}</span>
                <button class="btn btn-ghost btn-sm" onclick="demoTour.runStep(${idx})" style="padding: 3px 8px; font-size: 11px; margin-left: auto;">
                  ⚡ Run Step
                </button>
              </div>
              <div class="demo-step-speech">
                <span style="color:var(--clr-primary);font-weight:600">💬 Say:</span> "${s.speech}"
              </div>
            </div>
          `).join('')}

        </div>
        <div class="modal-footer" style="justify-content: space-between;">
          <span style="font-size:var(--text-xs);color:var(--clr-text-3)">Press ESC or Close to exit guide</span>
          <button class="btn btn-ghost" onclick="demoTour.closeModal()">Close</button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
  },

  async runStep(stepIndex) {
    this.closeModal();
    if (this.steps[stepIndex]) {
      if (typeof soundFX !== 'undefined') soundFX.edit();
      await this.steps[stepIndex].action();
    }
  },

  async startAutoTour() {
    this.closeModal();
    this.active = true;
    showToast('info', '🎬 Auto-Tour Started', 'Running 1-minute interactive walkthrough...');

    for (let i = 0; i < this.steps.length; i++) {
      if (!this.active) break;
      await this.steps[i].action();
      await delay(4500); // 4.5 seconds per step
    }

    this.active = false;
    hideDemoSpotlight();
    showToast('success', '🎉 Demo Tour Complete', 'Member 4 presentation walkthrough finished!');
    if (typeof launchConfetti === 'function') launchConfetti();
  }
};

/* ── Interactive Spotlight Tooltip ──────────────────────────── */
function showDemoSpotlight(targetSelectorOrEl, message) {
  hideDemoSpotlight();
  const el = typeof targetSelectorOrEl === 'string' ? document.querySelector(targetSelectorOrEl) : targetSelectorOrEl;
  if (!el) return;

  el.classList.add('demo-highlighted');

  const tooltip = document.createElement('div');
  tooltip.id = 'demo-spotlight-tooltip';
  tooltip.className = 'demo-spotlight-box';
  tooltip.innerHTML = `
    <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">
      <span style="font-size:14px">🎙️</span>
      <strong style="font-size:12px;color:var(--clr-primary);text-transform:uppercase;letter-spacing:0.06em">Demo Step</strong>
    </div>
    <div style="font-size:12px;line-height:1.5;color:#fff">${message}</div>
  `;

  document.body.appendChild(tooltip);

  const rect = el.getBoundingClientRect();
  const top = Math.max(16, Math.min(window.innerHeight - 100, rect.bottom + 10));
  const left = Math.max(16, Math.min(window.innerWidth - 320, rect.left));

  tooltip.style.top = `${top}px`;
  tooltip.style.left = `${left}px`;

  setTimeout(() => hideDemoSpotlight(), 4200);
}

function hideDemoSpotlight() {
  document.querySelectorAll('.demo-highlighted').forEach(e => e.classList.remove('demo-highlighted'));
  document.getElementById('demo-spotlight-tooltip')?.remove();
}
