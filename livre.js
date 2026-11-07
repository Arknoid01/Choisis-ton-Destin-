/* ══════════════════════════════════════════════════════════════
   Lecture « livre ouvert » (game.html) — voir livre.css
   SFLivre.active()      → true en paysage (double page)
   SFLivre.scroller()    → l'élément qui défile pour le texte
   SFLivre.transition(cb)→ tourne la page (paysage) ou fondu d'encre (portrait)
   SFLivre.portal(cb)    → portail d'entrée dans l'histoire
   ══════════════════════════════════════════════════════════════ */
window.SFLivre = (function () {
  'use strict';
  const MQ = window.matchMedia('(orientation: landscape) and (min-aspect-ratio: 5/4) and (min-width: 560px)');
  const ASK = { fr: 'Que fais-tu ?', en: 'What do you do?', es: '¿Qué haces?' };

  function lang() { return localStorage.getItem('sf_lang') || 'fr'; }
  function animOff() {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return true;
    try { return JSON.parse(localStorage.getItem('sf_options') || '{}').anim === false; } catch (e) { return false; }
  }
  function active() { return MQ.matches; }

  // ── Mode papier (essai) : off → page → table, clé sf_papier ──
  const PAPER = ['off', 'page', 'table'];
  const PAPER_TXT = {
    fr: { t: 'Papier', off: 'Désactivé', page: 'Page de parchemin', table: 'Feuille sur la table' },
    en: { t: 'Paper', off: 'Off', page: 'Parchment page', table: 'Sheet on the table' },
    es: { t: 'Papel', off: 'Desactivado', page: 'Página de pergamino', table: 'Hoja sobre la mesa' }
  };
  function paperMode() { const m = localStorage.getItem('sf_papier'); return PAPER.includes(m) ? m : 'off'; }
  function applyPaper() {
    const m = paperMode(), b = document.body;
    if (!b) return;
    b.classList.toggle('bk-paper', m !== 'off');
    b.classList.toggle('pp-page', m === 'page');
    b.classList.toggle('pp-table', m === 'table');
    const btn = document.getElementById('drawer-paper');
    if (btn) {
      const t = PAPER_TXT[lang()] || PAPER_TXT.fr;
      btn.querySelector('strong').textContent = t.t;
      btn.querySelector('.desc').textContent = t[m];
    }
  }
  function addPaperButton() {
    const after = document.querySelector('#menu-drawer [onclick="toggleBookmarkList()"]');
    if (!after || document.getElementById('drawer-paper')) return;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'drawer-item'; b.id = 'drawer-paper';
    b.innerHTML = '<span class="drawer-icon-wrap">📄</span><span class="drawer-item-text"><strong></strong><span class="desc"></span></span>';
    b.addEventListener('click', () => {
      const m = PAPER[(PAPER.indexOf(paperMode()) + 1) % PAPER.length];
      localStorage.setItem('sf_papier', m);
      applyPaper();
    });
    after.after(b);
    applyPaper();
  }
  document.addEventListener('DOMContentLoaded', () => { addPaperButton(); applyPaper(); });
  function scroller() {
    if (active()) return document.querySelector('#content .bk-left') || document.getElementById('scroll-area');
    return document.getElementById('scroll-area');
  }
  function askLabel() { return ASK[lang()] || ASK.fr; }

  // Numéros de page : deux pages par scène visitée
  function setFolio(sceneIndex) {
    const spread = document.querySelector('#content > .scene-in');
    if (!spread) return;
    const left = sceneIndex * 2 + 1;
    spread.dataset.folioL = '— ' + left + ' —';
    spread.dataset.folioR = '— ' + (left + 1) + ' —';
  }

  // ── Tourner la page (paysage) ───────────────────────────────
  let turning = false;
  function turnPage(cb) {
    const content = document.getElementById('content');
    const left = content.querySelector('.bk-left');
    const right = content.querySelector('.bk-right');
    if (!left || !right || turning) { cb(); return; }
    turning = true;
    const lr = left.getBoundingClientRect(), rr = right.getBoundingClientRect();
    const stage = document.createElement('div');
    stage.className = 'bk-turn-stage';
    stage.style.perspectiveOrigin = `${lr.right}px 50%`;
    const place = (el, r) => Object.assign(el.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' });

    // La page de gauche actuelle reste visible jusqu'à ce que la feuille retombe dessus
    const ghostL = left.cloneNode(true);
    ghostL.classList.add('bk-ghost'); ghostL.removeAttribute('id');
    ghostL.querySelectorAll('[id]').forEach(n => n.removeAttribute('id'));
    place(ghostL, lr); ghostL.scrollTop = left.scrollTop;

    // La feuille : recto = page de droite actuelle, verso = page blanche
    const leaf = document.createElement('div');
    leaf.className = 'bk-leaf';
    place(leaf, rr);
    const front = right.cloneNode(true);
    front.classList.add('bk-face', 'bk-front');
    front.querySelectorAll('[id]').forEach(n => n.removeAttribute('id'));
    front.removeAttribute('id');
    const back = document.createElement('div');
    back.className = 'bk-page bk-left bk-face bk-back';
    leaf.append(front, back);
    stage.append(ghostL, leaf);
    document.body.appendChild(stage);
    requestAnimationFrame(() => { ghostL.scrollTop = left.scrollTop; front.scrollTop = right.scrollTop; });

    content.classList.add('bk-blank');      // sous la feuille : une page vierge
    if (window.SFHaptics) SFHaptics.tap();
    setTimeout(() => {
      content.classList.remove('bk-blank');
      cb();
      stage.remove();
      turning = false;
    }, 780);
  }

  // ── Fondu d'encre (portrait) ────────────────────────────────
  function inkFade(cb) {
    const content = document.getElementById('content');
    content.classList.add('ink-out');
    setTimeout(() => { content.classList.remove('ink-out'); cb(); }, 240);
  }

  function transition(cb) {
    if (animOff()) { cb(); return; }
    if (active()) turnPage(cb); else inkFade(cb);
  }

  // ── Portail d'entrée ────────────────────────────────────────
  function portal(onOpen) {
    const el = document.getElementById('loading');
    if (!el || animOff()) { onOpen && onOpen(); return false; }
    if (!el.querySelector('.portal-ring')) {
      const ring = document.createElement('div');
      ring.className = 'portal-ring';
      ring.innerHTML = '<i></i><i></i><b></b>';
      const flash = document.createElement('div');
      flash.className = 'portal-flash';
      el.append(ring, flash);
    }
    el.classList.add('portal');
    if (window.SFHaptics) SFHaptics.portal();
    // La scène se prépare derrière le portail, puis on « atterrit » dedans
    setTimeout(() => {
      document.body.classList.add('portal-arrive');
      onOpen && onOpen();
    }, 1560);
    setTimeout(() => { el.style.display = 'none'; }, 1950);
    setTimeout(() => document.body.classList.remove('portal-arrive'), 2800);
    return true;
  }

  // Changement d'orientation : on remet le texte en haut de la bonne zone
  MQ.addEventListener?.('change', () => {
    const s = scroller();
    if (s) s.scrollTop = 0;
  });

  return { active, scroller, askLabel, setFolio, transition, portal };
})();
