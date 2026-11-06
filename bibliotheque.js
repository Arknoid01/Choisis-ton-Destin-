/* ══════════════════════════════════════════════════════════════
   Ma bibliothèque — bibliothèque personnelle (bibliotheque.html)
   Onglets : En cours · Terminées · De côté · Fins découvertes · Séries
   Données : SFLibrary (sf-shared.js) + games.json (+ fichiers d'histoire
   pour les titres des fins).
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  const TXT = {
    fr: {
      title: 'Ma bibliothèque', trophy: 'Succès',
      sub: (c) => `${c.finished} terminée${c.finished > 1 ? 's' : ''} · ${c.endings} fin${c.endings > 1 ? 's' : ''} découverte${c.endings > 1 ? 's' : ''}`,
      tabs: { reading: 'En cours', finished: 'Terminées', aside: 'De côté', endings: 'Fins découvertes', series: 'Séries' },
      intro: {
        reading: 'Les histoires que tu as ouvertes et pas encore achevées.',
        finished: 'Les histoires que tu as menées jusqu\'à une fin. Il en reste peut-être d\'autres à découvrir…',
        aside: 'Les livres que tu as posés sur le côté, pour plus tard.',
        endings: 'Chaque fin trouvée est gravée ici. Les autres attendent encore leur lecteur.',
        series: 'Ta progression, univers par univers.'
      },
      empty: {
        reading: ['Aucune lecture en cours', 'Ouvre un livre : il t\'attendra ici, à la page où tu l\'as laissé.'],
        finished: ['Aucune histoire terminée', 'Va jusqu\'au bout d\'une histoire et elle rejoindra cette étagère.'],
        aside: ['Rien de côté', 'Depuis « En cours », tu peux mettre un livre de côté pour plus tard.'],
        endings: ['Aucune fin découverte', 'Chaque fin que tu atteins sera inscrite ici.'],
        series: ['Aucune série', '']
      },
      browse: 'Parcourir les histoires',
      resume: 'Reprendre', restart: 'Recommencer', aside: 'Mettre de côté', unaside: 'Reprendre la lecture',
      replay: 'Rejouer', forget: 'Retirer', forgetSure: 'Sûr ? Retirer',
      lastScene: 'Dernière page : ', scenes: (n) => `${n} page${n > 1 ? 's' : ''} lue${n > 1 ? 's' : ''}`,
      endsFound: (f, t) => t ? `${f} fin${f > 1 ? 's' : ''} sur ${t}` : `${f} fin${f > 1 ? 's' : ''}`,
      replaying: 'RELECTURE', allEnds: 'TOUTES LES FINS',
      storiesDone: (d, t) => `${d} / ${t} terminée${t > 1 ? 's' : ''}`,
      locked: 'À débloquer', unknownEnd: '???',
      ago: { now: 'à l\'instant', min: (n) => `il y a ${n} min`, h: (n) => `il y a ${n} h`, yday: 'hier', d: (n) => `il y a ${n} jours` },
      st: { done: 'Terminée', read: 'En cours', new: 'Pas commencée', lock: 'Pack à débloquer' }
    },
    en: {
      title: 'My library', trophy: 'Achievements',
      sub: (c) => `${c.finished} finished · ${c.endings} ending${c.endings > 1 ? 's' : ''} found`,
      tabs: { reading: 'Reading', finished: 'Finished', aside: 'Set aside', endings: 'Endings found', series: 'Series' },
      intro: {
        reading: 'Stories you have opened and not finished yet.',
        finished: 'Stories you have taken to an ending. There may be others left to find…',
        aside: 'Books you have put aside for later.',
        endings: 'Every ending you find is engraved here. The others still await their reader.',
        series: 'Your progress, world by world.'
      },
      empty: {
        reading: ['Nothing in progress', 'Open a book: it will wait for you here, on the page where you left it.'],
        finished: ['No finished story', 'Reach the end of a story and it will join this shelf.'],
        aside: ['Nothing set aside', 'From "Reading", you can put a book aside for later.'],
        endings: ['No ending found', 'Every ending you reach will be written here.'],
        series: ['No series', '']
      },
      browse: 'Browse stories',
      resume: 'Resume', restart: 'Restart', aside: 'Set aside', unaside: 'Back to reading',
      replay: 'Replay', forget: 'Remove', forgetSure: 'Sure? Remove',
      lastScene: 'Last page: ', scenes: (n) => `${n} page${n > 1 ? 's' : ''} read`,
      endsFound: (f, t) => t ? `${f} of ${t} endings` : `${f} ending${f > 1 ? 's' : ''}`,
      replaying: 'REREADING', allEnds: 'ALL ENDINGS',
      storiesDone: (d, t) => `${d} / ${t} finished`,
      locked: 'Locked', unknownEnd: '???',
      ago: { now: 'just now', min: (n) => `${n} min ago`, h: (n) => `${n} h ago`, yday: 'yesterday', d: (n) => `${n} days ago` },
      st: { done: 'Finished', read: 'Reading', new: 'Not started', lock: 'Pack locked' }
    },
    es: {
      title: 'Mi biblioteca', trophy: 'Logros',
      sub: (c) => `${c.finished} terminada${c.finished > 1 ? 's' : ''} · ${c.endings} final${c.endings > 1 ? 'es' : ''} descubierto${c.endings > 1 ? 's' : ''}`,
      tabs: { reading: 'Leyendo', finished: 'Terminadas', aside: 'Apartadas', endings: 'Finales', series: 'Series' },
      intro: {
        reading: 'Las historias que abriste y aún no terminaste.',
        finished: 'Las historias que llevaste hasta un final. Quizá queden otros por descubrir…',
        aside: 'Los libros que dejaste a un lado para más tarde.',
        endings: 'Cada final encontrado queda grabado aquí. Los demás aún esperan a su lector.',
        series: 'Tu progreso, mundo por mundo.'
      },
      empty: {
        reading: ['Nada en curso', 'Abre un libro: te esperará aquí, en la página donde lo dejaste.'],
        finished: ['Ninguna historia terminada', 'Llega al final de una historia y se unirá a esta estantería.'],
        aside: ['Nada apartado', 'Desde «Leyendo», puedes apartar un libro para más tarde.'],
        endings: ['Ningún final descubierto', 'Cada final que alcances quedará escrito aquí.'],
        series: ['Ninguna serie', '']
      },
      browse: 'Ver las historias',
      resume: 'Continuar', restart: 'Empezar de nuevo', aside: 'Apartar', unaside: 'Volver a leer',
      replay: 'Volver a jugar', forget: 'Quitar', forgetSure: '¿Seguro? Quitar',
      lastScene: 'Última página: ', scenes: (n) => `${n} página${n > 1 ? 's' : ''} leída${n > 1 ? 's' : ''}`,
      endsFound: (f, t) => t ? `${f} de ${t} finales` : `${f} final${f > 1 ? 'es' : ''}`,
      replaying: 'RELECTURA', allEnds: 'TODOS LOS FINALES',
      storiesDone: (d, t) => `${d} / ${t} terminada${t > 1 ? 's' : ''}`,
      locked: 'Bloqueado', unknownEnd: '???',
      ago: { now: 'ahora mismo', min: (n) => `hace ${n} min`, h: (n) => `hace ${n} h`, yday: 'ayer', d: (n) => `hace ${n} días` },
      st: { done: 'Terminada', read: 'Leyendo', new: 'Sin empezar', lock: 'Pack bloqueado' }
    }
  };
  const PACKS = {
    free:       { icon: '✦',  c: '#6b4a26', name: { fr: 'Histoires gratuites', en: 'Free stories', es: 'Historias gratuitas' } },
    kids:       { icon: '🧒', c: '#7a6420', name: { fr: 'Fableris Enfants', en: 'Fableris Kids', es: 'Fableris Niños' } },
    cinq_lames: { icon: '⚔',  c: '#5b2f73', name: { fr: 'Les Cinq Lames', en: 'The Five Blades', es: 'Las Cinco Espadas' } },
    cosmos:     { icon: '🪐', c: '#1f4a78', name: { fr: 'Cosmos', en: 'Cosmos', es: 'Cosmos' } },
    abysses:    { icon: '🌊', c: '#1a5a6a', name: { fr: 'Les Profondeurs', en: 'The Depths', es: 'Las Profundidades' } }
  };
  const ORDER = ['reading', 'finished', 'aside', 'endings', 'series'];

  const lang = (window.SFShared?.currentLang?.() || localStorage.getItem('sf_lang') || 'fr');
  const t = TXT[lang] || TXT.fr;
  const L = TXT[lang] ? lang : 'fr';
  document.documentElement.lang = L;
  let catalog = {}, games = [], tab = 'reading', armedForget = null;

  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const kids = () => window.SFShared?.isKidsMode?.() || false;
  const unlocked = (pack) => !pack || pack === 'free' || pack === 'kids' || (window.SFShared?.isPackUnlocked?.(pack) ?? true);
  const play = (file) => 'game.html?story=' + encodeURIComponent(file);

  function ago(ts) {
    if (!ts) return '';
    const m = Math.round((Date.now() - ts) / 60000);
    if (m < 2) return t.ago.now;
    if (m < 60) return t.ago.min(m);
    const h = Math.round(m / 60);
    if (h < 24) return t.ago.h(h);
    const d = Math.round(h / 24);
    return d <= 1 ? t.ago.yday : t.ago.d(d);
  }
  function titleOf(e) {
    const g = catalog[e.file];
    return (g && g.title) || e.name || e.file.split('/').pop().replace(/\.json$/, '').replace(/_/g, ' ');
  }
  function coverOf(file) {
    const g = catalog[file] || {};
    const p = PACKS[g.pack] || PACKS.free;
    return `<div class="cover" style="--c:${p.c}">${esc((g.icon || p.icon || '📖').trim())}</div>`;
  }

  // ── Listes ─────────────────────────────────────────────────
  function lists() {
    const all = SFLibrary.all().filter(e => e.file && (e.scenes || e.finished || e.hasSave || e.aside));
    const byRecent = (a, b) => (b.lastAt || 0) - (a.lastAt || 0);
    return {
      all,
      reading: all.filter(e => (!e.finished || e.replaying) && !e.aside).sort(byRecent),
      finished: all.filter(e => e.finished).sort(byRecent),
      aside: all.filter(e => e.aside).sort(byRecent),
      endings: all.filter(e => (e.endIds || []).length).sort(byRecent)
    };
  }

  function renderTabs(ls) {
    const c = SFLibrary.counts();
    const n = { reading: ls.reading.length, finished: ls.finished.length, aside: ls.aside.length, endings: c.endings, series: '' };
    $('#tabs').innerHTML = ORDER.map(k => `<button class="tab${k === tab ? ' on' : ''}" data-tab="${k}">${esc(t.tabs[k])}${n[k] !== '' ? `<span class="n">${n[k]}</span>` : ''}</button>`).join('');
    $('#tabs').querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => go(b.dataset.tab)));
    $('#t-sub').textContent = t.sub(c);
    const on = $('#tabs .tab.on'); if (on) on.scrollIntoView({ inline: 'nearest', block: 'nearest' });
  }

  function emptyHtml(k) {
    const [b, p] = t.empty[k];
    return `<div class="empty"><b>${esc(b)}</b>${esc(p)}<br><a href="stories.html">${esc(t.browse)}</a></div>`;
  }

  function card(e, i, kind) {
    const g = catalog[e.file] || {};
    const total = g.endings || 0;
    const found = (e.endIds || []).length;
    const meta = [];
    let acts = '';
    if (kind === 'reading' || kind === 'aside') {
      if (e.sceneTitle) meta.push(esc(t.lastScene) + '<em>' + esc(e.sceneTitle) + '</em>');
      meta.push([e.scenes ? t.scenes(e.scenes) : '', ago(e.lastAt)].filter(Boolean).join(' · '));
      acts = `<button class="act main" data-act="resume">${esc(kind === 'aside' ? t.unaside : t.resume)}</button>`
        + (kind === 'reading' ? `<button class="act" data-act="aside">${esc(t.aside)}</button>` : '')
        + `<button class="act ghost" data-act="forget">${esc(t.forget)}</button>`;
    } else {
      meta.push(t.endsFound(found, total) + (ago(e.lastAt) ? ' · ' + ago(e.lastAt) : ''));
      acts = `<button class="act main" data-act="replay">${esc(t.replay)}</button>`;
    }
    const tag = kind === 'reading' && e.replaying ? `<span class="tag">${esc(t.replaying)}</span>`
      : kind === 'finished' && total && found >= total ? `<span class="tag">${esc(t.allEnds)}</span>` : '';
    const pct = kind === 'finished' ? (total ? Math.min(100, found / total * 100) : 100)
      : Math.min(95, (e.scenes || 0) * 6);
    return `<article class="book" style="--i:${i}" data-file="${esc(e.file)}">
      ${coverOf(e.file)}
      <div class="info">
        <h3>${esc(titleOf(e))}${tag}</h3>
        ${meta.map(m => `<div class="meta">${m}</div>`).join('')}
        <div class="bar"><i style="--p:${pct}%"></i></div>
        <div class="acts">${acts}</div>
      </div>
    </article>`;
  }

  // Fins : liste nommée (titres lus dans le fichier de l'histoire)
  const storyCache = {};
  async function endScenes(file) {
    if (!storyCache[file]) storyCache[file] = fetch(file).then(r => r.ok ? r.json() : null).catch(() => null);
    const s = await storyCache[file];
    if (!s || !s.scenes) return null;
    return Object.entries(s.scenes).filter(([, sc]) => sc && sc.isEnd).map(([id, sc]) => ({ id: sc.id || id, key: id, title: sc.title || id }));
  }
  function endingsCard(e, i) {
    return `<article class="book" style="--i:${i}" data-file="${esc(e.file)}">
      ${coverOf(e.file)}
      <div class="info">
        <h3>${esc(titleOf(e))}</h3>
        <div class="meta">${esc(t.endsFound((e.endIds || []).length, (catalog[e.file] || {}).endings || 0))}</div>
        <div class="ends" data-ends="${esc(e.file)}"></div>
        <div class="acts"><button class="act" data-act="replay">${esc(t.replay)}</button></div>
      </div>
    </article>`;
  }
  async function fillEndings(ls) {
    for (const e of ls.endings) {
      const box = document.querySelector(`.ends[data-ends="${CSS.escape(e.file)}"]`);
      if (!box) continue;
      const ends = await endScenes(e.file);
      const found = new Set(e.endIds || []);
      if (!ends) { box.innerHTML = [...found].map(id => `<div class="end"><i>✦</i>${esc(id)}</div>`).join(''); continue; }
      box.innerHTML = ends.map(x => {
        const ok = found.has(x.id) || found.has(x.key);
        const name = String(x.title).replace(/^\s*(fin|end|final)\s*[—:-]\s*/i, '');
        return ok ? `<div class="end"><i>✦</i>${esc(name)}</div>` : `<div class="end lock"><i>◇</i>${esc(t.unknownEnd)}</div>`;
      }).join('');
    }
  }

  // Séries : progression par pack (langue en cours)
  function seriesHtml(ls) {
    const byFile = {};
    ls.all.forEach(e => { byFile[e.file] = e; });
    const packs = {};
    games.filter(g => g.lang === L && !g.community && (!kids() || g.kids)).forEach(g => {
      (packs[g.pack] = packs[g.pack] || []).push(g);
    });
    const order = Object.keys(PACKS).filter(p => packs[p]);
    if (!order.length) return emptyHtml('series');
    return order.map((p, i) => {
      const list = packs[p];
      const meta = PACKS[p];
      const done = list.filter(g => byFile[g.file]?.finished).length;
      const endsTot = list.reduce((n, g) => n + (g.endings || 0), 0);
      const endsFound = list.reduce((n, g) => n + ((byFile[g.file]?.endIds) || []).length, 0);
      const pct = list.length ? done / list.length * 100 : 0;
      const open = unlocked(p);
      const chaps = list.map(g => {
        const e = byFile[g.file];
        const st = !open ? 'lock' : e?.finished ? 'done' : (e && (e.scenes || e.hasSave)) ? 'read' : 'new';
        const ico = { done: '✓', read: '◐', new: '○', lock: '🔒' }[st];
        const ef = (e?.endIds || []).length;
        return `<button class="chap" data-open="${esc(open ? play(g.file) : 'stories.html#pack-' + p)}" title="${esc(t.st[st])}">
          <span class="st ${st}">${ico}</span><span>${esc(g.title)}</span><small>${g.endings ? `${ef}/${g.endings}` : ''}</small></button>`;
      }).join('');
      return `<section class="serie" style="--i:${i}">
        <button class="serie-head" type="button">
          <div class="cover" style="--c:${meta.c}">${esc(meta.icon)}</div>
          <div class="info">
            <h3>${esc(meta.name[L] || meta.name.fr)}${open ? '' : `<span class="tag">${esc(t.locked)}</span>`}</h3>
            <div class="meta">${esc(t.storiesDone(done, list.length))} · ${esc(t.endsFound(endsFound, endsTot))}</div>
            <div class="bar"><i style="--p:${pct}%"></i></div>
          </div>
          <span class="chev">›</span>
        </button>
        <div class="serie-body">${chaps}</div>
      </section>`;
    }).join('');
  }

  // ── Rendu ──────────────────────────────────────────────────
  function render() {
    const ls = lists();
    renderTabs(ls);
    $('#intro').textContent = t.intro[tab];
    const box = $('#list');
    if (tab === 'series') box.innerHTML = seriesHtml(ls);
    else if (tab === 'endings') box.innerHTML = ls.endings.length ? ls.endings.map(endingsCard).join('') : emptyHtml('endings');
    else box.innerHTML = ls[tab].length ? ls[tab].map((e, i) => card(e, i, tab)).join('') : emptyHtml(tab);
    if (tab === 'endings') fillEndings(ls);
    armedForget = null;
  }

  function go(k) {
    if (!ORDER.includes(k)) k = 'reading';
    tab = k;
    try { window.history.replaceState(null, '', '#' + k); } catch (e) {}
    if (window.SFHaptics) SFHaptics.tap();
    render();
    $('#scroll').scrollTop = 0;
  }

  // ── Actions ────────────────────────────────────────────────
  document.addEventListener('click', (ev) => {
    const head = ev.target.closest('.serie-head');
    if (head) { head.parentElement.classList.toggle('open'); if (window.SFHaptics) SFHaptics.tap(); return; }
    const chap = ev.target.closest('.chap');
    if (chap) { location.href = chap.dataset.open; return; }
    const btn = ev.target.closest('[data-act]');
    if (!btn) return;
    const file = btn.closest('[data-file]')?.dataset.file;
    if (!file) return;
    const act = btn.dataset.act;
    if (window.SFHaptics) SFHaptics.tap();
    if (act === 'resume') {
      if (tab === 'aside') SFLibrary.setAside(file, false);
      location.href = play(file);
    } else if (act === 'replay') {
      try { localStorage.removeItem('sf_save_' + file.replace(/[^a-z0-9]/gi, '_')); } catch (e) {}
      location.href = play(file);
    } else if (act === 'aside') {
      SFLibrary.setAside(file, true); render();
    } else if (act === 'forget') {
      if (armedForget !== file) { armedForget = file; btn.textContent = t.forgetSure; return; }
      SFLibrary.forget(file); render();
    }
  });

  // ── Démarrage ──────────────────────────────────────────────
  $('#t-title').textContent = t.title;
  $('#t-trophy span').textContent = t.trophy;
  document.title = t.title + ' — Fableris';
  tab = ORDER.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'reading';
  window.addEventListener('hashchange', () => {
    const k = location.hash.slice(1);
    if (ORDER.includes(k) && k !== tab) { tab = k; render(); $('#scroll').scrollTop = 0; }
  });
  render();
  fetch('games.json').then(r => r.json()).then(list => {
    games = list || [];
    games.forEach(g => { catalog[g.file] = g; });
    render();
  }).catch(() => {});
})();
