// Fixes for corner cases in the original shifts. Each one is a wrapper, the rules stay as they are.
const $ = q => document.querySelector(q), W = window, hide = o => { o.classList.add('hidden'); o.innerHTML = ''; };

export function setupGuards() {
  // A countdown belongs to the shift that started it, so a leftover one can never touch the next shift or its pause menu.
  const count = (box, mine, begin) => {
    const ov = $(box); ov.classList.remove('hidden'); let n = 3;
    (function step() {
      if (!mine()) return;
      if (n > 0) { ov.innerHTML = '<div class="cd num">' + n + '</div>'; sfx('tick'); n--; setTimeout(step, 650); }
      else { ov.innerHTML = '<div class="cd">Go!</div>'; sfx('select'); setTimeout(() => { if (mine()) { hide(ov); begin(); } }, 500); }
    })();
  };
  W.beginCountdown = () => { const g = G; count('#game-overlay', () => g && G === g && !g.running, () => { g.running = true; g.last = performance.now(); if (RAF === null) RAF = requestAnimationFrame(gameLoop); }); };
  W.cfCountdown = () => { const g = CF; count('#cf-overlay', () => g && CF === g && !g.run, () => { g.run = true; g.last = performance.now(); g.raf = requestAnimationFrame(cfLoop); }); };

  // Leaving during a countdown ends that shift instead of letting it run unseen.
  const show = W.showScreen; W.showScreen = id => {
    if (id !== 'game' && G) { G = null; hide($('#game-overlay')); document.body.classList.remove('in-game'); }
    if (id !== 'cafe' && CF) { if (CF.raf) cancelAnimationFrame(CF.raf); CF = null; hide($('#cf-overlay')); document.body.classList.remove('in-game'); }
    show(id);
  };

  // The pause button always brings its menu back, and the café bell waits while the game is paused.
  const pg = W.pauseGame; W.pauseGame = () => { if (G && G.paused && $('#game-overlay').classList.contains('hidden')) G.paused = false; pg(); };
  const pause = W.cafePause, resume = W.cafeResume;
  W.cafePause = () => { if (CF && CF.paused && $('#cf-overlay').classList.contains('hidden')) CF.paused = false; if (CF && CF.run && !CF.paused) CF.bellHeld = CF.bellUp; pause(); };
  W.cafeResume = () => {
    const g = CF; resume(); if (!g || !g.bellHeld) return; g.bellHeld = false; g.bellUp = true; $('#cf-bell').classList.remove('hidden');
    clearTimeout(g.bellOff); g.bellOff = setTimeout(() => { if (CF === g && !g.paused && g.bellUp) { g.bellUp = false; $('#cf-bell').classList.add('hidden'); } }, 3000);
  };

  // A countdown that finished while the tab was hidden waits for the player.
  document.addEventListener('visibilitychange', () => { if (document.hidden) return; if (G && G.running && !G.paused) W.pauseGame(); if (CF && CF.run && !CF.paused) W.cafePause(); });
}
