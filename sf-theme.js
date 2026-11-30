/** Thème visuel saisonnier Fableris (toutes pages sauf éditeur).
 *  Changer UNE ligne pour une MàJ saisonnière — rien d'autre à toucher.
 *
 *  Valeurs : 'default' | 'halloween' | 'christmas'
 *
 *  Ex. après Halloween → 'default'
 *  Ex. octobre 2027   → 'halloween'
 *  Ex. décembre       → 'christmas' (neige + guirlande sur la Maison, palette rouge/vert)
 */
window.SF_THEME = 'christmas';
window.SF_HOME_THEME = window.SF_THEME;

window.SFTheme = {
  get() {
    return window.SF_THEME || window.SF_HOME_THEME || 'default';
  },
  apply() {
    const theme = this.get();
    document.documentElement.dataset.sfTheme = theme;
    document.documentElement.dataset.homeTheme = theme;
  },
  starColor(alpha) {
    if (this.get() === 'halloween') return `rgba(232,147,74,${alpha})`;
    if (this.get() === 'christmas') return `rgba(220,232,240,${alpha})`;
    return `rgba(200,169,110,${alpha})`;
  },
  sparkPalette() {
    if (this.get() === 'halloween') {
      return {
        primary: { core:'rgba(255,200,117,0.95)', glow:'rgba(232,147,74,0.65)' },
        ai:      { core:'rgba(196,184,255,0.92)', glow:'rgba(124,109,250,0.55)' },
        default: { core:'rgba(232,147,74,0.88)',  glow:'rgba(255,130,50,0.55)' },
      };
    }
    if (this.get() === 'christmas') {
      return {
        primary: { core:'rgba(255,224,190,0.95)', glow:'rgba(196,48,58,0.55)' },
        ai:      { core:'rgba(190,226,200,0.92)', glow:'rgba(60,120,80,0.5)' },
        default: { core:'rgba(235,240,248,0.9)',  glow:'rgba(180,200,230,0.45)' },
      };
    }
    return {
      primary: { core:'rgba(232,212,160,0.95)', glow:'rgba(200,169,110,0.65)' },
      ai:      { core:'rgba(196,184,255,0.92)', glow:'rgba(124,109,250,0.55)' },
      default: { core:'rgba(200,169,110,0.88)', glow:'rgba(200,169,110,0.55)' },
    };
  },
  /* Neige (thème christmas) : un canvas léger, sans clic, posé dans `host`
     (ou en plein écran fixe). Coupée si les animations sont désactivées,
     en pause quand l'appli passe en arrière-plan. Renvoie le canvas ou null. */
  animOff() {
    try {
      if (document.body && document.body.classList.contains('no-anim')) return true;
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) return true;
      return JSON.parse(localStorage.getItem('sf_options') || '{}').anim === false;
    } catch (e) { return false; }
  },
  snow(host, opts = {}) {
    if (this.get() !== 'christmas' || this.animOff()) return null;
    const cv = document.createElement('canvas');
    cv.className = 'sf-snow' + (opts.className ? ' ' + opts.className : '');
    cv.setAttribute('aria-hidden', 'true');
    if (!host) {
      cv.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:' + (opts.z || 3);
      document.body.appendChild(cv);
    } else host.appendChild(cv);
    const ctx = cv.getContext('2d');
    const dens = opts.density || 1;
    let W = 0, H = 0, flakes = [], last = 0, raf = 0;
    // ~1 flocon sur 6 = cristal à 6 branches (plus gros, tourne lentement) ; les autres = points ronds.
    // Profondeur : les gros tombent plus vite et sont plus opaques (effet de parallaxe).
    const mk = (y) => {
      const crystal = Math.random() < (opts.big ? 0.2 : 0.12), d = Math.random();
      return {
        x: Math.random() * W, y: y ?? Math.random() * H, crystal,
        r: crystal ? (opts.big ? 4.5 : 3.5) + d * (opts.big ? 4.5 : 3) : (opts.big ? 1.3 : 0.9) + d * (opts.big ? 2.8 : 2.2),
        v: 14 + d * 30, a: Math.random() * 6.28, s: 0.4 + Math.random() * 0.9, o: 0.4 + d * 0.5,
        rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 0.8,
      };
    };
    const crystal = (f) => {
      ctx.save(); ctx.translate(f.x, f.y); ctx.rotate(f.rot);
      ctx.beginPath();
      for (let k = 0; k < 6; k++) {
        const c = Math.cos(k * 1.0472), si = Math.sin(k * 1.0472), b = f.r * 0.55, t = f.r * 0.32;
        ctx.moveTo(0, 0); ctx.lineTo(c * f.r, si * f.r);
        // petites barbes en V sur chaque branche
        const bx = c * b, by = si * b;
        ctx.moveTo(bx, by); ctx.lineTo(bx + Math.cos(k * 1.0472 + 0.8) * t, by + Math.sin(k * 1.0472 + 0.8) * t);
        ctx.moveTo(bx, by); ctx.lineTo(bx + Math.cos(k * 1.0472 - 0.8) * t, by + Math.sin(k * 1.0472 - 0.8) * t);
      }
      if (opts.outline) { ctx.lineWidth = 3.2; ctx.strokeStyle = 'rgba(120,160,215,.9)'; ctx.stroke(); }
      ctx.lineWidth = 1.4; ctx.strokeStyle = '#fff'; ctx.stroke();
      ctx.restore();
    };
    const size = () => {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      W = cv.clientWidth || innerWidth; H = cv.clientHeight || innerHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.min(140, Math.round(W * H / 9000 * dens));
      while (flakes.length < n) flakes.push(mk());
      flakes.length = n;
    };
    const tick = (t) => {
      raf = requestAnimationFrame(tick);
      const dt = Math.min(0.05, (t - (last || t)) / 1000); last = t;
      ctx.clearRect(0, 0, W, H);
      for (const f of flakes) {
        f.a += dt * f.s; f.y += f.v * dt; f.x += Math.sin(f.a) * 14 * dt; f.rot += f.vr * dt;
        if (f.y > H + 10) { Object.assign(f, mk(-10)); }
        if (f.x < -10) f.x = W + 10; else if (f.x > W + 10) f.x = -10;
        ctx.globalAlpha = f.o;
        if (f.crystal) { crystal(f); continue; }
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832);
        if (opts.outline) {
          // Fond clair (Kids) : un rond blanc cerné disparaît ou fait « bulle » → boule bleu pâle + reflet blanc
          ctx.fillStyle = '#b8cfee'; ctx.fill();
          ctx.beginPath(); ctx.arc(f.x - f.r * 0.25, f.y - f.r * 0.25, f.r * 0.7, 0, 6.2832);
        }
        ctx.fillStyle = '#fff'; ctx.fill();
      }
    };
    size();
    addEventListener('resize', size);
    document.addEventListener('visibilitychange', () => {
      cancelAnimationFrame(raf); last = 0;
      if (!document.hidden) raf = requestAnimationFrame(tick);
    });
    raf = requestAnimationFrame(tick);
    return cv;
  },
};

SFTheme.apply();

/* Neige légère sur les pages de navigation (pas en lecture ni dans l'éditeur :
   game.html garde un texte sans distraction ; la Maison pose sa propre neige). */
(function () {
  if (SFTheme.get() !== 'christmas') return;
  const page = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  if (!/^(stories|bibliotheque|news|progress)\.html$/.test(page)) return;
  const go = () => SFTheme.snow(null, { density: 0.6, z: 1, outline: document.documentElement.dataset.sfKids === '1' });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();

/* Fableris Kids (2026-11-09) : univers à part. Marqueur posé tout de suite sur <html>
   (avant l'affichage, pas de clignotement) → sf-kids.css change toute la peau. */
(function () {
  try {
    const o = JSON.parse(localStorage.getItem('sf_options') || '{}') || {};
    if (o.kids === true || o.kids === 'true') document.documentElement.dataset.sfKids = '1';
  } catch (e) {}
})();
