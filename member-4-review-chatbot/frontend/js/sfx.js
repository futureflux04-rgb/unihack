/* ============================================================
   CatalogIQ — Web Audio Synthesizer (Zero External Assets)
   Pure procedural sound effects for instant satisfying UI feedback
   ============================================================ */

const soundFX = {
  enabled: true,
  ctx: null,

  init() {
    try {
      const saved = localStorage.getItem('catalogiq_sfx');
      if (saved !== null) this.enabled = saved === 'true';
    } catch {}
  },

  getCtx() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) this.ctx = new AudioCtx();
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
    return this.ctx;
  },

  toggle() {
    this.enabled = !this.enabled;
    try { localStorage.setItem('catalogiq_sfx', this.enabled); } catch {}
    this.updateIcon();
    if (this.enabled) this.playTone(523.25, 'sine', 0.12, 0.08); // Pleasant C5 blip
  },

  updateIcon() {
    const btn = document.getElementById('btn-sound-toggle');
    if (!btn) return;
    btn.innerHTML = this.enabled
      ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 010 14.14M15.54 8.46a5 5 0 010 7.07"/></svg>`
      : `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="15" height="15"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/></svg>`;
    btn.setAttribute('title', this.enabled ? 'Sound Effects: ON (Click to mute)' : 'Sound Effects: MUTED (Click to unmute)');
  },

  playTone(freq, type = 'sine', duration = 0.1, gainVal = 0.05, decay = true) {
    if (!this.enabled) return;
    const ctx = this.getCtx();
    if (!ctx) return;

    try {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = type;
      osc.frequency.setValueAtTime(freq, ctx.currentTime);

      gain.gain.setValueAtTime(gainVal, ctx.currentTime);
      if (decay) {
        gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + duration);
      } else {
        gain.gain.setValueAtTime(0, ctx.currentTime + duration);
      }

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start();
      osc.stop(ctx.currentTime + duration);
    } catch {}
  },

  accept() {
    if (!this.enabled) return;
    const ctx = this.getCtx();
    if (!ctx) return;
    // Ascending dual chime (E5 -> A5)
    this.playTone(659.25, 'sine', 0.12, 0.05);
    setTimeout(() => this.playTone(880.00, 'sine', 0.18, 0.06), 60);
  },

  reject() {
    if (!this.enabled) return;
    const ctx = this.getCtx();
    if (!ctx) return;
    // Subtle low blip (G3 -> E3)
    this.playTone(196.00, 'triangle', 0.14, 0.06);
    setTimeout(() => this.playTone(164.81, 'triangle', 0.16, 0.05), 50);
  },

  edit() {
    if (!this.enabled) return;
    // Crisp click (C6)
    this.playTone(1046.50, 'triangle', 0.08, 0.04);
  },

  batch() {
    if (!this.enabled) return;
    // Harmonic triad (C5 -> E5 -> G5)
    [523.25, 659.25, 783.99].forEach((freq, i) => {
      setTimeout(() => this.playTone(freq, 'sine', 0.22, 0.05), i * 70);
    });
  },

  autoFix() {
    if (!this.enabled) return;
    // Futuristic cyber sweep
    [440, 554, 659, 880, 1108].forEach((freq, i) => {
      setTimeout(() => this.playTone(freq, 'sine', 0.15, 0.035), i * 45);
    });
  },

  complete() {
    if (!this.enabled) return;
    // Grand celebratory arpeggio
    const notes = [523.25, 659.25, 783.99, 1046.50, 1318.51];
    notes.forEach((freq, i) => {
      setTimeout(() => this.playTone(freq, 'sine', 0.35, 0.06), i * 80);
    });
  }
};

soundFX.init();
