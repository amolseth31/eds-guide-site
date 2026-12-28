/** Short synthesized chimes for the assistant. No audio files are loaded. */
let ctx;

const KEY = 'ai-sound';

export function isMuted() {
  try { return localStorage.getItem(KEY) === 'off'; } catch (e) { return false; }
}

export function setMuted(muted) {
  try { localStorage.setItem(KEY, muted ? 'off' : 'on'); } catch (e) { /* storage blocked */ }
}

const NOTES = {
  open: [[660, 0], [880, 0.09]],
  reply: [[784, 0], [1175, 0.1]],
  hello: [[523, 0], [659, 0.1], [784, 0.2]],
};

/**
 * Plays a chime. Does nothing when muted, in reduced-motion mode, or before the visitor
 * has interacted with the page (browsers block sound until then).
 * @param {'open'|'reply'|'hello'} kind which chime
 */
export function playSound(kind) {
  if (isMuted()) return;
  if (navigator.userActivation && !navigator.userActivation.hasBeenActive) return;
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  if (!AudioCtx) return;
  try {
    ctx = ctx || new AudioCtx();
    if (ctx.state === 'suspended') ctx.resume();
    const start = ctx.currentTime + 0.02;
    (NOTES[kind] || NOTES.reply).forEach(([freq, delay]) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(0.0001, start + delay);
      gain.gain.exponentialRampToValueAtTime(0.12, start + delay + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + delay + 0.28);
      osc.connect(gain).connect(ctx.destination);
      osc.start(start + delay);
      osc.stop(start + delay + 0.3);
    });
  } catch (e) { /* audio not available */ }
}
