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

  // ── Mode papier : feuille sur la table par défaut, désactivable (clé sf_papier) ──
  const PAPER = ['table', 'off'];
  const PAPER_TXT = {
    fr: { t: 'Papier', off: 'Désactivé', table: 'Feuille sur la table' },
    en: { t: 'Paper', off: 'Off', table: 'Sheet on the table' },
    es: { t: 'Papel', off: 'Desactivado', table: 'Hoja sobre la mesa' }
  };
  function paperMode() { const m = localStorage.getItem('sf_papier'); return PAPER.includes(m) ? m : 'table'; }
  function applyPaper() {
    const m = paperMode(), b = document.body;
    if (!b) return;
    b.classList.toggle('bk-paper', m !== 'off');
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
    ghostL.querySelectorAll('[id]').forEach(n => { n.dataset.id = n.id; n.removeAttribute('id'); });
    place(ghostL, lr); ghostL.scrollTop = left.scrollTop;

    // La feuille : recto = page de droite actuelle, verso = page blanche
    const leaf = document.createElement('div');
    leaf.className = 'bk-leaf';
    place(leaf, rr);
    const front = right.cloneNode(true);
    front.classList.add('bk-face', 'bk-front');
    front.querySelectorAll('[id]').forEach(n => { n.dataset.id = n.id; n.removeAttribute('id'); });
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
    quillEnd();                       // la plume se range à chaque changement de page
    if (animOff()) { cb(); return; }
    if (active()) turnPage(cb); else inkFade(cb);
  }

  // ── Portail d'entrée : cercle de runes (2026-11-08, direction mystique) ──
  // Un anneau = deux cercles fins + une couronne de runes sur un chemin circulaire (+ étoile à n branches au centre)
  function runeRing(id, r, runes, size, rOut, rIn, star) {
    const circ = (rr) => `M100,${100 - rr} a${rr},${rr} 0 1,1 0,${2 * rr} a${rr},${rr} 0 1,1 0,${-2 * rr}`;
    let st = '';
    if (star) {
      const pts = [];
      for (let k = 0; k < star; k++) {
        const a = -Math.PI / 2 + k * 3 * 2 * Math.PI / star;      // relie un point sur trois → étoile
        pts.push((100 + rIn * .92 * Math.cos(a)).toFixed(1) + ',' + (100 + rIn * .92 * Math.sin(a)).toFixed(1));
      }
      st = `<polygon points="${pts.join(' ')}" fill="none" stroke-width=".7" pathLength="1"/>`;
    }
    // Calques séparés pour la fluidité sur téléphone : les traits (tracés en stroke-dashoffset, dessin léger)
    // et les runes en GROUPS calques figés qui ne font que s'allumer (opacité = travail du compositeur,
    // aucun redessin du texte à chaque image).
    const GROUPS = 8, all = [...runes.repeat(2)], per = Math.ceil(all.length / GROUPS);
    const path = `<defs><path id="${id}" d="${circ(r)}"/></defs>`;
    const tl = (2 * Math.PI * r - 4).toFixed(0);
    let out = `<svg class="rc" viewBox="0 0 200 200" aria-hidden="true">` +
      `<g fill="none" stroke-width=".9"><circle cx="100" cy="100" r="${rOut}" pathLength="1"/><circle cx="100" cy="100" r="${rIn}" pathLength="1"/></g>${st}</svg>`;
    for (let g = 0; g < GROUPS; g++) {
      const tsp = all.map((c, k) => Math.floor(k / per) === g ? c : `<tspan fill-opacity="0">${c}</tspan>`).join('');
      out += `<svg class="rn" style="--g:${g}" viewBox="0 0 200 200" aria-hidden="true">${g === 0 ? path : ''}` +
        `<text font-size="${size}" letter-spacing="2.2"><textPath href="#${id}" textLength="${tl}">${tsp}</textPath></text></svg>`;
    }
    return out;
  }

  // ── Portail d'entrée ────────────────────────────────────────
  function portal(onOpen) {
    const el = document.getElementById('loading');
    if (!el || animOff()) { onOpen && onOpen(); return false; }
    buildRing(el);
    el.classList.add('portal');
    if (window.SFHaptics) SFHaptics.portal();
    // La scène se prépare derrière le portail, puis on « atterrit » dedans
    setTimeout(() => {
      document.body.classList.add('portal-arrive');
      el.classList.add('portal-end');
      onOpen && onOpen();
    }, 1560);
    setTimeout(() => { el.style.display = 'none'; el.classList.remove('rite', 'portal', 'portal-end'); }, 1950);
    setTimeout(() => document.body.classList.remove('portal-arrive'), 2800);
    return true;
  }
  function buildRing(el) {
    if (!el.querySelector('.portal-ring')) {
      const ring = document.createElement('div');
      ring.className = 'portal-ring';
      ring.innerHTML = '<i>' + runeRing('po', 89, 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ', 9.5, 96, 82, 0) + '</i>' +
                       '<i>' + runeRing('pi', 87, 'ᛟᛞᛜᛚᛗᛖᛒᛏᛊᛉᛈᛇᛃᛁᚾᚺ', 11, 97, 77, 7) + '</i><b></b>';
      const flash = document.createElement('div');
      flash.className = 'portal-flash';
      el.append(ring, flash);
    }
  }
  // ── Rituel d'ouverture (2026-11-08) : avant le portail, le cercle se trace à l'encre d'or,
  // les runes s'allument une à une et le titre de l'histoire s'écrit en son centre.
  // Renvoie la durée à attendre avant d'ouvrir le portail (rien si animations coupées).
  function rite() {
    const el = document.getElementById('loading');
    if (!el || animOff()) return 0;
    buildRing(el);
    el.classList.remove('rite', 'portal', 'fade'); void el.offsetWidth;
    el.classList.add('rite');
    return 2900;
  }

  // ── Mode papier : la feuille se déroule à chaque scène (2026-11-08) ──
  // La feuille qui se déroule : portrait seulement (en paysage, c'est la page qui tourne)
  function paperOn() { return document.body.classList.contains('bk-paper') && !active() && !animOff(); }
  // La plume : portrait ET paysage
  function quillOn() { return document.body.classList.contains('bk-paper') && !animOff(); }
  function unroll() {
    const content = document.getElementById('content');
    const area = document.getElementById('scroll-area');
    if (!content || !area || !paperOn()) return;
    content.classList.remove('pp-unroll'); void content.offsetWidth; content.classList.add('pp-unroll');
    area.querySelector('.pp-roll')?.remove();
    const roll = document.createElement('div');
    roll.className = 'pp-roll';
    Object.assign(roll.style, { left: (content.offsetLeft - 6) + 'px', width: (content.offsetWidth + 12) + 'px',
      top: content.offsetTop + 'px', '--pp-travel': content.offsetHeight + 'px' });
    area.appendChild(roll);
    roll.addEventListener('animationend', () => roll.remove(), { once: true });
    setTimeout(() => content.classList.remove('pp-unroll'), 900);
  }

  // ── La plume qui écrit le récit (mode papier) ──
  // Plume 3D (Meshy → plume_render.py), plume d'écriture plume5 (lisse, longue) : bec à 9,2 % / 98,5 % de l'image (assets/livre/plume.webp)
  let quillEl = null, quillHide = null, quillN = 0, lastX = 0, lastY = 0;
  function quill(cursor) {
    if (!cursor || !quillOn()) return 0;
    // Choix de Yannick (2026-11-08) : la plume n'écrit que la voix du narrateur ;
    // le récit lui-même s'affiche sans elle.
    if (!cursor.closest('.narrator-text')) { quillEnd(); return 0; }
    if (!quillEl) {
      quillEl = document.createElement('div');
      quillEl.className = 'pp-quill';
      quillEl.innerHTML = '<div class="pp-quill-in"></div>';
      document.body.appendChild(quillEl);
    }
    clearTimeout(quillHide);
    let r = cursor.getBoundingClientRect(), x = r.left + 1, y = r.bottom - 2, hold = 0;
    // Lettrine : la première lettre est flottante et haute de 3 lignes — la plume la trace
    // (pointe au pied de la grande lettre) et s'y attarde avant de passer à la suite.
    const box = cursor.closest('.scene-text');
    if (box && box.textContent.length === 1) {
      const w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
      const tn = w.nextNode();
      if (tn) {
        const rg = document.createRange(); rg.setStart(tn, 0); rg.setEnd(tn, 1);
        const lr = rg.getBoundingClientRect();
        if (lr.height > r.height * 1.6) { x = lr.left + lr.width * .62; y = lr.bottom - lr.height * .16; hold = 420; }
      }
    }
    // Saut de ligne ou de paragraphe : glissement plus lent, sinon la plume suit la lettre
    const jump = x < lastX - 40 || Math.abs(y - lastY) > 4;
    quillEl.style.transitionDuration = hold ? '.28s' : jump ? '.2s' : '.07s';
    const para = Math.abs(y - lastY) > r.height * 2.1;   // nouveau paragraphe (ligne + espace)
    lastX = x; lastY = y;
    quillEl.style.transform = `translate3d(${x}px, ${y}px, 0)`;
    quillEl.classList.add('on');
    if (++quillN % 4 === 0) {          // poussière d'or sous la pointe
      const g = document.createElement('i');
      g.className = 'pp-glint';
      g.style.left = (x + Math.random() * 6 - 3) + 'px'; g.style.top = (y - Math.random() * 6) + 'px';
      document.body.appendChild(g);
      g.addEventListener('animationend', () => g.remove(), { once: true });
    }
    return hold || (para ? 220 : 0);       // pause demandée au typewriter : le temps que la plume arrive
  }
  function quillEnd() {
    if (!quillEl) return;
    clearTimeout(quillHide);
    quillHide = setTimeout(() => quillEl && quillEl.classList.remove('on'), 120);
  }

  // Changement d'orientation : on remet le texte en haut de la bonne zone
  MQ.addEventListener?.('change', () => {
    const s = scroller();
    if (s) s.scrollTop = 0;
  });

  // Le portail couvre encore l'écran : le typewriter attend (sinon la 1re ligne — souvent le narrateur,
  // donc la plume — s'écrit derrière le portail sans que personne ne la voie)
  function holding() {
    const el = document.getElementById('loading');
    return !!el && el.classList.contains('portal') && el.style.display !== 'none';
  }

  return { active, scroller, askLabel, setFolio, transition, portal, rite, unroll, quill, quillEnd, holding };
})();
