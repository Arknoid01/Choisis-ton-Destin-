/* ══════════════════════════════════════════════════════════════
   La Maison des Histoires — accueil immersif (index.html)
   - Hall en vue subjective : on glisse pour regarder, on touche une porte,
     la caméra avance vers elle (zoom + flou + vibration) puis la pièce apparaît.
   - L'Archiviste remplace les popups d'accueil (langue, démo, astuces) :
     il parle dans une boîte de dialogue, on touche pour continuer.
   - Les pièces réutilisent les fonctions existantes de l'accueil
     (openOptions, SFCommunity.open, openSubmitPopup…) et les autres pages.
   ══════════════════════════════════════════════════════════════ */
// SFHaptics (vibrations) : défini dans sf-shared.js

window.SFMaison = (function () {
  'use strict';

  // ── Décors (générés par scripts/maison_art, sélection du 2026-11-06) ──
  const ART = {
    portrait: 'assets/maison/archiviste.webp',
    hall: {
      src: 'assets/maison/hall.webp',
      // x, y = centre de la porte ; w, h = taille, en fraction de l'image
      doors: {
        bibliotheque: { x: .235, y: .48, w: .08, h: .46 },
        galerie:      { x: .507, y: .50, w: .07, h: .22 },
        salon:        { x: .706, y: .50, w: .045, h: .40 },
        bureau:       { x: .786, y: .48, w: .07, h: .46 }
      },
      start: .5
    },
    bibliotheque: 'assets/maison/bibliotheque.webp',
    galerie: 'assets/maison/galerie.webp',
    bureau: 'assets/maison/bureau.webp',
    salon: 'assets/maison/salon.webp'
  };
  const PLACEHOLDER = {};   // repli si un décor manque (vide : fond sombre)

  // Icônes dessinées (trait doré, currentColor) — cohérentes avec le décor
  const svg = d => `<svg viewBox="0 0 24 24" width="1em" height="1em" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const ICONS = {
    hall: svg('<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5a2 2 0 0 1 4 0v5"/>'),
    bibliotheque: svg('<path d="M12 6c-2-1.5-5-2-8-1.5V19c3-.5 6 0 8 1.5 2-1.5 5-2 8-1.5V4.5c-3-.5-6 0-8 1.5Z"/><path d="M12 6v14.5"/>'),
    galerie: svg('<path d="M12 12a1.5 1.5 0 1 1 1.5-1.5c0 2.5-3 4-5 3S5.5 10 7 7.5 12 4 15 5s5 4.5 4 8-5.5 6.5-9 5.5"/>'),
    bureau: svg('<path d="M20 4c-6 1-11 6-13 12l-2 4 4-2c6-2 11-7 11-14Z"/><path d="M7 16c2-3 5-6 8-8"/>'),
    salon: svg('<circle cx="9" cy="8" r="3"/><path d="M3.5 19c.5-3 2.8-5 5.5-5s5 2 5.5 5"/><circle cx="17" cy="9" r="2.3"/><path d="M15.5 14.3c2.6-.4 4.6 1.4 5 4.2"/>')
  };

  // ── Textes ─────────────────────────────────────────────────
  const TXT = {
    fr: {
      tagline: 'La Maison des Histoires',
      lookHint: '← Glisse pour regarder autour →',
      archivist: "L'Archiviste",
      rooms: { hall: 'Hall', bibliotheque: 'Bibliothèque', galerie: 'Galerie des Mondes', bureau: 'Bureau', salon: 'Salon des Voyageurs' },
      navShort: { hall: 'Hall', bibliotheque: 'Biblio', galerie: 'Galerie', bureau: 'Bureau', salon: 'Salon' },
      subs: {
        bibliotheque: 'Tes lectures, tes fins, ton chemin.',
        galerie: 'Chaque portail ouvre un univers.',
        bureau: 'Ton journal et les réglages de ton voyage.',
        salon: 'Nouvelles, communauté et autres voyageurs.'
      },
      say: {
        hallBack: ['Te revoilà. La maison t\'attendait.', 'Les histoires s\'impatientaient. Où allons-nous ?', 'Bon retour parmi nous, voyageur.'],
        hallResume: 'Te revoilà. « {story} » t\'attend là où tu l\'as laissée.',
        bibliotheque: 'Voici ta bibliothèque. Toutes les histoires que tu as commencées, terminées ou découvertes t\'attendent ici.',
        galerie: 'Approche-toi d\'un portail. Chacun mène à un monde différent… lequel appelle ton imagination ?',
        bureau: 'Un voyageur oublie parfois le chemin parcouru. Ici, tu en retrouves les traces, et tu règles ton voyage.',
        salon: 'Les plus belles histoires deviennent plus riches lorsqu\'on les partage. Installe-toi.'
      },
      intro: [
        'Bienvenue dans la Maison des Histoires. Je suis l\'Archiviste, le gardien de ces lieux.',
        'Ici, chaque livre est un monde dont tu es le héros. Tes choix décident de la suite… et de la fin.',
        'Glisse le doigt pour regarder autour de toi. Chaque porte ouvre une pièce : la Galerie des Mondes, la Bibliothèque, le Bureau et le Salon.',
        'Pendant une lecture, touche le point doré en haut de l\'écran pour ouvrir le menu, et le marque-page 🔖 pour garder ta place.',
        'Veux-tu commencer par une histoire courte ? Un quart d\'heure à peine, et elle t\'est offerte.'
      ],
      introStart: 'Commencer « {story} »',
      introVisit: 'Visiter la maison',
      resume: 'Reprendre',
      items: {
        resume: ['Reprendre ma lecture', '{story}'],
        reading: ['En cours', 'Les livres ouverts, à la page laissée'],
        finished: ['Terminées', 'Les histoires menées jusqu\'à une fin'],
        aside: ['Mises de côté', 'Les livres gardés pour plus tard'],
        endings: ['Fins découvertes', 'Les dénouements que tu as trouvés'],
        series: ['Par séries', 'Ta progression, univers par univers'],
        library: ['Toutes les histoires', 'Les étagères de la maison'],
        progress: ['Succès et statistiques', 'Badges, temps de lecture, records'],
        starter: ['Première histoire', '{story} · ~15 min, offerte'],
        packFree: ['Histoires gratuites', 'Pour commencer le voyage'],
        packKids: ['Fableris Enfants', 'De grandes aventures pour les petits'],
        packLames: ['Les Cinq Lames', 'Fantasy · alliances et trahisons'],
        packCosmos: ['Cosmos', 'Science-fiction · au-delà des étoiles'],
        packAbysses: ['Les Profondeurs', 'Mystère · sous la surface'],
        options: ['Paramètres', 'Langue, vitesse du texte, mode enfant'],
        code: ['Code créateur', 'Débloquer un contenu'],
        ai: ['Créer avec l\'IA', 'Imagine ta propre histoire'],
        submit: ['Écrire une histoire', 'Proposer ton récit à la maison'],
        replay: ['Revoir la visite', 'L\'Archiviste te refait le tour'],
        news: ['Actualités', 'Les nouvelles du studio'],
        community: ['Communauté', 'Les créations des autres voyageurs'],
        multiplayer: ['Multijoueur', 'Une histoire à plusieurs, en wifi local'],
        contact: ['Nous écrire', 'Une idée, un souci ? Écris-nous']
      },
      tagBeta: 'BÊTA', tagNew: 'OFFERT'
    },
    en: {
      tagline: 'The House of Stories',
      lookHint: '← Swipe to look around →',
      archivist: 'The Archivist',
      rooms: { hall: 'Hall', bibliotheque: 'Library', galerie: 'Gallery of Worlds', bureau: 'Study', salon: 'Travellers\' Lounge' },
      navShort: { hall: 'Hall', bibliotheque: 'Library', galerie: 'Gallery', bureau: 'Study', salon: 'Lounge' },
      subs: {
        bibliotheque: 'Your reads, your endings, your path.',
        galerie: 'Every portal opens a universe.',
        bureau: 'Your journal and your journey\'s settings.',
        salon: 'News, community and fellow travellers.'
      },
      say: {
        hallBack: ['There you are. The house was waiting for you.', 'The stories grew restless. Where shall we go?', 'Welcome back, traveller.'],
        hallResume: 'There you are. "{story}" is waiting right where you left it.',
        bibliotheque: 'This is your library. Every story you have started, finished or discovered is waiting for you here.',
        galerie: 'Step closer to a portal. Each one leads to a different world… which one calls to you?',
        bureau: 'Travellers sometimes forget the road behind them. Here you will find its traces, and tune your journey.',
        salon: 'The finest stories grow richer when shared. Make yourself at home.'
      },
      intro: [
        'Welcome to the House of Stories. I am the Archivist, keeper of this place.',
        'Here, every book is a world where you are the hero. Your choices decide what comes next… and how it ends.',
        'Swipe to look around. Each door opens a room: the Gallery of Worlds, the Library, the Study and the Lounge.',
        'While reading, tap the golden dot at the top of the screen to open the menu, and the 🔖 bookmark to keep your place.',
        'Shall we begin with a short story? Barely fifteen minutes, and it is on the house.'
      ],
      introStart: 'Start "{story}"',
      introVisit: 'Explore the house',
      resume: 'Resume',
      items: {
        resume: ['Continue reading', '{story}'],
        reading: ['Reading', 'Open books, at the page you left'],
        finished: ['Finished', 'Stories taken to an ending'],
        aside: ['Set aside', 'Books kept for later'],
        endings: ['Endings found', 'The outcomes you have discovered'],
        series: ['By series', 'Your progress, world by world'],
        library: ['All stories', 'The shelves of the house'],
        progress: ['Achievements & stats', 'Badges, reading time, records'],
        starter: ['First story', '{story} · ~15 min, free'],
        packFree: ['Free stories', 'To begin the journey'],
        packKids: ['Fableris Kids', 'Big adventures for little ones'],
        packLames: ['The Five Blades', 'Fantasy · alliances and betrayals'],
        packCosmos: ['Cosmos', 'Sci-fi · beyond the stars'],
        packAbysses: ['The Depths', 'Mystery · beneath the surface'],
        options: ['Settings', 'Language, text speed, kids mode'],
        code: ['Creator code', 'Unlock content'],
        ai: ['Create with AI', 'Imagine your own story'],
        submit: ['Write a story', 'Offer your tale to the house'],
        replay: ['Replay the tour', 'The Archivist shows you around again'],
        news: ['News', 'Word from the studio'],
        community: ['Community', 'Creations by fellow travellers'],
        multiplayer: ['Multiplayer', 'One story, several players, local wifi'],
        contact: ['Write to us', 'An idea, a problem? Tell us']
      },
      tagBeta: 'BETA', tagNew: 'FREE'
    },
    es: {
      tagline: 'La Casa de las Historias',
      lookHint: '← Desliza para mirar alrededor →',
      archivist: 'El Archivero',
      rooms: { hall: 'Vestíbulo', bibliotheque: 'Biblioteca', galerie: 'Galería de los Mundos', bureau: 'Despacho', salon: 'Salón de los Viajeros' },
      navShort: { hall: 'Vestíbulo', bibliotheque: 'Biblioteca', galerie: 'Galería', bureau: 'Despacho', salon: 'Salón' },
      subs: {
        bibliotheque: 'Tus lecturas, tus finales, tu camino.',
        galerie: 'Cada portal abre un universo.',
        bureau: 'Tu diario y los ajustes de tu viaje.',
        salon: 'Noticias, comunidad y otros viajeros.'
      },
      say: {
        hallBack: ['Aquí estás. La casa te esperaba.', 'Las historias se impacientaban. ¿Adónde vamos?', 'Bienvenido de nuevo, viajero.'],
        hallResume: 'Aquí estás. «{story}» te espera donde la dejaste.',
        bibliotheque: 'Esta es tu biblioteca. Todas las historias que empezaste, terminaste o descubriste te esperan aquí.',
        galerie: 'Acércate a un portal. Cada uno lleva a un mundo distinto… ¿cuál llama a tu imaginación?',
        bureau: 'A veces un viajero olvida el camino recorrido. Aquí encontrarás sus huellas y ajustarás tu viaje.',
        salon: 'Las mejores historias se enriquecen al compartirlas. Ponte cómodo.'
      },
      intro: [
        'Bienvenido a la Casa de las Historias. Soy el Archivero, guardián de este lugar.',
        'Aquí, cada libro es un mundo en el que tú eres el héroe. Tus decisiones deciden lo que sigue… y el final.',
        'Desliza el dedo para mirar alrededor. Cada puerta abre una sala: la Galería de los Mundos, la Biblioteca, el Despacho y el Salón.',
        'Durante la lectura, toca el punto dorado arriba para abrir el menú, y el marcapáginas 🔖 para guardar tu lugar.',
        '¿Empezamos con una historia corta? Apenas un cuarto de hora, y es un regalo de la casa.'
      ],
      introStart: 'Empezar «{story}»',
      introVisit: 'Visitar la casa',
      resume: 'Continuar',
      items: {
        resume: ['Seguir leyendo', '{story}'],
        reading: ['Leyendo', 'Libros abiertos, en la página que dejaste'],
        finished: ['Terminadas', 'Historias llevadas hasta un final'],
        aside: ['Apartadas', 'Libros guardados para más tarde'],
        endings: ['Finales descubiertos', 'Los desenlaces que encontraste'],
        series: ['Por series', 'Tu progreso, mundo por mundo'],
        library: ['Todas las historias', 'Las estanterías de la casa'],
        progress: ['Logros y estadísticas', 'Insignias, tiempo de lectura, récords'],
        starter: ['Primera historia', '{story} · ~15 min, gratis'],
        packFree: ['Historias gratuitas', 'Para empezar el viaje'],
        packKids: ['Fableris Niños', 'Grandes aventuras para los pequeños'],
        packLames: ['Las Cinco Espadas', 'Fantasía · alianzas y traiciones'],
        packCosmos: ['Cosmos', 'Ciencia ficción · más allá de las estrellas'],
        packAbysses: ['Las Profundidades', 'Misterio · bajo la superficie'],
        options: ['Ajustes', 'Idioma, velocidad del texto, modo niños'],
        code: ['Código de creador', 'Desbloquear contenido'],
        ai: ['Crear con IA', 'Imagina tu propia historia'],
        submit: ['Escribir una historia', 'Ofrece tu relato a la casa'],
        replay: ['Repetir la visita', 'El Archivero te enseña la casa otra vez'],
        news: ['Noticias', 'Novedades del estudio'],
        community: ['Comunidad', 'Creaciones de otros viajeros'],
        multiplayer: ['Multijugador', 'Una historia entre varios, wifi local'],
        contact: ['Escríbenos', '¿Una idea, un problema? Cuéntanos']
      },
      tagBeta: 'BETA', tagNew: 'GRATIS'
    }
  };
  const LANG_PICK = {
    line: 'Bienvenue, voyageur · Welcome, traveller · Bienvenido, viajero',
    sub: 'En quelle langue veux-tu lire ? · Which language? · ¿En qué idioma?',
    names: { fr: 'Français', en: 'English', es: 'Español' }
  };

  // ── État ───────────────────────────────────────────────────
  let root, current = 'hall', busy = false, lineQueue = [], typing = null, onLinesDone = null;
  const ROOM_ORDER = ['hall', 'galerie', 'bibliotheque', 'bureau', 'salon'];

  function lang() {
    const l = (typeof currentLang === 'string' && currentLang) || localStorage.getItem('sf_lang') || 'fr';
    return TXT[l] ? l : 'fr';
  }
  function T() { return TXT[lang()]; }
  function fill(s, vars) { return String(s).replace(/\{(\w+)\}/g, (_, k) => vars?.[k] ?? ''); }
  function esc(s) { return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
  function animOff() {
    if (document.body.classList.contains('no-anim') || matchMedia('(prefers-reduced-motion: reduce)').matches) return true;
    try { return JSON.parse(localStorage.getItem('sf_options') || '{}').anim === false; } catch (e) { return false; }
  }
  function kids() { return window.SFShared?.isKidsMode?.() || false; }
  function lastBookmark() {
    // Dernière lecture en cours (registre SFLibrary), sinon dernier marque-page
    try {
      if (window.SFLibrary) {
        const e = SFLibrary.all()
          .filter(x => (!x.finished || x.replaying) && !x.aside && (x.hasSave || x.scenes > 1))
          .sort((a, b) => (b.lastAt || 0) - (a.lastAt || 0))[0];
        if (e) return { storyFile: e.file, storyName: e.name || '' };
      }
      const list = JSON.parse(localStorage.getItem('sf_bookmarks') || '[]');
      return list.find(b => b && b.storyFile && !b.reachedEnd) || null;
    } catch (e) { return null; }
  }

  function starterTitle() { return window.SFShared?.getStarterTitle?.(lang()) || ''; }
  function starterUrl() { return window.SFShared?.getStarterGameUrl?.(lang()) || 'stories.html'; }

  // Charge l'image définitive, sinon le provisoire.
  function artImg(key, src) {
    const img = new Image();
    img.alt = ''; img.decoding = 'async'; img.draggable = false;
    img.onerror = () => { if (PLACEHOLDER[key] && img.dataset.fb !== '1') { img.dataset.fb = '1'; img.src = PLACEHOLDER[key]; } };
    img.src = src;
    return img;
  }

  // ── Actions des pièces ─────────────────────────────────────
  function goPage(url) {
    try { sessionStorage.setItem('sf_maison_room', current); } catch (e) {}
    SFHaptics.tap();
    root.classList.add('leaving-page');
    setTimeout(() => { window.location.href = url; }, 180);
  }
  function call(fn) { SFHaptics.tap(); try { fn(); } catch (e) { console.error(e); } }

  function roomItems(room) {
    const it = T().items, out = [];
    const add = (key, ic, action, opts = {}) => out.push({ key, ic, action, ...opts });
    if (room === 'bibliotheque') {
      const bm = lastBookmark();
      if (bm) add('resume', '▶', () => goPage('game.html?story=' + encodeURIComponent(bm.storyFile)), { vars: { story: bm.storyName || '…' }, featured: true });
      if (!bm && window.SFShared?.shouldShowStarterHint?.()) add('starter', '✦', () => goPage(starterUrl()), { vars: { story: starterTitle() }, tag: T().tagNew });
      const c = window.SFLibrary ? SFLibrary.counts() : { reading: 0, finished: 0, aside: 0, endings: 0 };
      add('reading', '📖', () => goPage('bibliotheque.html#reading'), { tag: c.reading ? String(c.reading) : '' });
      add('finished', '✓', () => goPage('bibliotheque.html#finished'), { tag: c.finished ? String(c.finished) : '' });
      add('aside', '🔖', () => goPage('bibliotheque.html#aside'), { tag: c.aside ? String(c.aside) : '' });
      add('endings', '✦', () => goPage('bibliotheque.html#endings'), { tag: c.endings ? String(c.endings) : '' });
      add('series', '❖', () => goPage('bibliotheque.html#series'));
      add('library', '📚', () => goPage('stories.html'));
    } else if (room === 'galerie') {
      const packs = kids()
        ? [['packKids', '🧒', 'kids'], ['packFree', '✦', 'free']]
        : [['packLames', '⚔', 'cinq_lames', true], ['packCosmos', '🪐', 'cosmos'], ['packAbysses', '🌊', 'abysses'], ['packFree', '✦', 'free'], ['packKids', '🧒', 'kids']];
      packs.forEach(([k, ic, id, feat]) => add(k, ic, () => goPage('stories.html#pack-' + id), { featured: !!feat }));
    } else if (room === 'bureau') {
      add('progress', '🏆', () => goPage('progress.html'));
      add('options', '⚙', () => call(() => openOptions()));
      if (!kids()) add('ai', '✨', () => goPage('ai-guide.html'));
      if (!kids()) add('submit', '✍', () => call(() => openSubmitPopup()));
      add('code', '🔑', () => call(() => openCodePopup()));
      add('replay', '🕯', () => call(() => startIntro(true)));
    } else if (room === 'salon') {
      add('news', '📰', () => goPage('news.html'));
      add('community', '🏆', () => call(() => SFCommunity.open()));
      add('multiplayer', '👥', () => call(() => openMultiplayerBetaPopup()), { tag: T().tagBeta });
      add('contact', '✉', () => call(() => contactUs()));
    }
    return out;
  }

  // ── Construction ───────────────────────────────────────────
  function build() {
    root = document.createElement('div');
    root.id = 'maison';
    root.innerHTML = `
      <section class="m-view active" data-room="hall">
        <div class="m-pano"><div class="m-stage"></div></div>
        <div class="m-shade"></div><div class="m-dust"></div>
        <div class="m-look-hint"></div>
      </section>
      ${['bibliotheque', 'galerie', 'bureau', 'salon'].map(r => `
      <section class="m-view" data-room="${r}">
        <div class="m-bg"></div><div class="m-shade"></div><div class="m-dust"></div>
        <div class="m-room-ui">
          <div class="m-plaque"><i>${ICONS[r]}</i><span class="m-room-title"></span></div>
          <p class="m-room-sub"></p>
          <div class="m-items"></div>
        </div>
      </section>`).join('')}
      <header class="m-top">
        <button class="m-icon-btn m-home" type="button" aria-label="Hall" hidden>⌂</button>
        <div class="m-brand"><h1>FABLERIS</h1><p class="m-tagline"></p></div>
        <button class="m-icon-btn m-settings" type="button" aria-label="Options">⚙</button>
      </header>
      <div class="m-narrator hidden" role="status" aria-live="polite">
        <div class="m-portrait"></div>
        <b class="m-name"></b><p class="m-line"></p>
        <div class="m-choices"></div><span class="m-next">▼</span>
      </div>
      <nav class="m-nav">${ROOM_ORDER.map(r => `<button type="button" data-room="${r}"><i>${ICONS[r]}</i><span></span></button>`).join('')}</nav>
      <div class="m-veil"></div>`;
    document.body.appendChild(root);
    document.body.classList.add('maison-on');

    // Hall
    const stage = root.querySelector('.m-stage');
    const hallImg = artImg('hall', ART.hall.src);
    const onHall = () => {
      stage.style.setProperty('--m-ar', (hallImg.naturalWidth / hallImg.naturalHeight).toFixed(4));
      centerPano();
    };
    hallImg.addEventListener('load', onHall);
    if (hallImg.complete && hallImg.naturalWidth) onHall();
    // Le WebView calcule la largeur du panorama tard : on recentre dès qu'elle change
    // (tant que le joueur n'a pas encore regardé autour de lui).
    if (window.ResizeObserver) new ResizeObserver(() => { if (!panTouched) centerPano(); }).observe(stage);
    stage.appendChild(hallImg);
    Object.entries(ART.hall.doors).forEach(([room, d]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'm-door'; b.dataset.room = room;
      b.style.cssText = `left:${d.x * 100}%;top:${d.y * 100}%;width:${d.w * 100}%;height:${d.h * 100}%`;
      b.innerHTML = `<span class="m-door-label"><i>${ICONS[room]}</i><span></span></span>`;
      b.addEventListener('click', e => { if (!panMoved) go(room, b); });
      stage.appendChild(b);
    });
    // Pièces
    ['bibliotheque', 'galerie', 'bureau', 'salon'].forEach(r => {
      root.querySelector(`.m-view[data-room="${r}"] .m-bg`).appendChild(artImg(r, ART[r]));
    });
    const portrait = root.querySelector('.m-portrait');
    const p = new Image();
    p.onload = () => portrait.style.setProperty('--m-portrait', `url("${ART.portrait}")`);
    p.onerror = () => { portrait.classList.add('fallback'); portrait.textContent = '✦'; };
    p.src = ART.portrait;

    // Événements
    root.querySelectorAll('.m-nav button').forEach(b => b.addEventListener('click', () => go(b.dataset.room)));
    root.querySelector('.m-home').addEventListener('click', () => go('hall'));
    root.querySelector('.m-settings').addEventListener('click', () => call(() => openOptions()));
    root.querySelector('.m-narrator').addEventListener('click', e => { if (!e.target.closest('.m-choice')) advance(); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && current !== 'hall' && !document.querySelector('#options-panel.open, #submit-overlay.open')) go('hall');
    });
    initPanDrag();
    window.addEventListener('popstate', () => { if (current !== 'hall') go('hall', null, { fromPop: true }); });
    // Bouton retour Android : fermer un panneau ouvert, sinon revenir au hall
    window.SFBackHandler = () => {
      const open = document.querySelector('#options-panel.open, #submit-overlay.open, #mp-beta-overlay.open');
      if (open) { open.classList.remove('open'); return true; }
      for (const id of ['code-overlay', 'pin-overlay']) {
        const el = document.getElementById(id);
        if (el && el.style.display && el.style.display !== 'none') { el.style.display = 'none'; return true; }
      }
      if (current !== 'hall') { go('hall', null, { fromPop: true }); return true; }
      return false;
    };
    applyTexts();
  }

  // Défilement à la souris (au doigt, c'est le scroll natif)
  let panMoved = false, panTouched = false;
  function initPanDrag() {
    const pano = root.querySelector('.m-pano');
    let down = false, sx = 0, sl = 0;
    pano.addEventListener('touchstart', () => { panTouched = true; }, { passive: true });
    pano.addEventListener('pointerdown', e => {
      panMoved = false; panTouched = true;
      if (e.pointerType !== 'mouse') return;
      down = true; sx = e.clientX; sl = pano.scrollLeft; pano.classList.add('dragging');
    });
    window.addEventListener('pointermove', e => {
      if (!down) return;
      const dx = e.clientX - sx;
      if (Math.abs(dx) > 5) panMoved = true;
      pano.scrollLeft = sl - dx;
    });
    window.addEventListener('pointerup', () => { down = false; pano.classList.remove('dragging'); setTimeout(() => { panMoved = false; }, 0); });
    pano.addEventListener('scroll', () => {
      const hint = root.querySelector('.m-look-hint');
      if (hint && Math.abs(pano.scrollLeft - pano._start) > 30) { hint.classList.add('gone'); localStorage.setItem('sf_maison_looked', '1'); }
    }, { passive: true });
  }
  function centerPano(tries = 0) {
    const pano = root.querySelector('.m-pano');
    const room = pano.scrollWidth - pano.clientWidth;
    if (room < 20 && tries < 30) { requestAnimationFrame(() => centerPano(tries + 1)); return; }
    pano.scrollLeft = room * ART.hall.start;
    pano._start = pano.scrollLeft;
    const hint = root.querySelector('.m-look-hint');
    hint.classList.toggle('gone', room < 20 || !!localStorage.getItem('sf_maison_looked'));
  }

  function applyTexts() {
    if (!root) return;
    const t = T();
    root.querySelector('.m-tagline').textContent = t.tagline;
    root.querySelector('.m-look-hint').textContent = t.lookHint;
    root.querySelector('.m-name').textContent = t.archivist;
    root.querySelectorAll('.m-door').forEach(b => { b.querySelector('.m-door-label span').textContent = t.rooms[b.dataset.room]; b.setAttribute('aria-label', t.rooms[b.dataset.room]); });
    root.querySelectorAll('.m-nav button').forEach(b => { b.querySelector('span').textContent = t.navShort[b.dataset.room]; });
    ['bibliotheque', 'galerie', 'bureau', 'salon'].forEach(r => {
      const v = root.querySelector(`.m-view[data-room="${r}"]`);
      v.querySelector('.m-room-title').textContent = t.rooms[r];
      v.querySelector('.m-room-sub').textContent = t.subs[r];
      renderItems(r);
    });
    updateNav();
  }

  function renderItems(room) {
    const box = root.querySelector(`.m-view[data-room="${room}"] .m-items`);
    const t = T();
    box.innerHTML = '';
    roomItems(room).forEach((it, i) => {
      const [title, sub] = t.items[it.key];
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'm-item' + (it.featured ? ' featured' : '');
      b.style.setProperty('--i', i);
      b.innerHTML = `<span class="ic">${it.ic}</span><span><b>${esc(fill(title, it.vars))}</b><small>${esc(fill(sub, it.vars))}</small></span>${it.tag ? `<span class="tag">${esc(it.tag)}</span>` : ''}`;
      b.addEventListener('click', it.action);
      box.appendChild(b);
    });
  }

  function updateNav() {
    root.querySelectorAll('.m-nav button').forEach(b => b.classList.toggle('active', b.dataset.room === current));
    root.querySelector('.m-home').hidden = current === 'hall';
    root.classList.toggle('in-hall', current === 'hall');
  }

  // ── Déplacements ───────────────────────────────────────────
  function go(room, doorEl, opts = {}) {
    if (busy || room === current || !root.querySelector(`.m-view[data-room="${room}"]`)) return;
    busy = true;
    const from = root.querySelector(`.m-view[data-room="${current}"]`);
    const to = root.querySelector(`.m-view[data-room="${room}"]`);
    const backward = room === 'hall';
    stopTalking();
    if (room !== 'hall') renderItems(room);

    // Point visé : la porte (hall) ou le centre de l'écran
    let vx = 50, vy = 50;
    if (current === 'hall') {
      const door = doorEl || root.querySelector(`.m-door[data-room="${room}"]`);
      const stage = root.querySelector('.m-stage');
      if (door) {
        const r = door.getBoundingClientRect(), sr = stage.getBoundingClientRect();
        stage.style.setProperty('--m-ox', ((r.left + r.width / 2 - sr.left) / sr.width * 100) + '%');
        stage.style.setProperty('--m-oy', ((r.top + r.height / 2 - sr.top) / sr.height * 100) + '%');
        vx = (r.left + r.width / 2) / innerWidth * 100; vy = (r.top + r.height / 2) / innerHeight * 100;
        door.classList.add('chosen');
      }
    }
    root.style.setProperty('--m-vx', vx + '%'); root.style.setProperty('--m-vy', vy + '%');
    if (!opts.silent) SFHaptics.door();

    const noAnim = animOff();
    const swap = () => {
      from.classList.remove('active', 'leaving');
      to.classList.add('active', 'arriving');
      root.classList.remove('walking', 'backing');
      root.classList.add('arrived');
      current = room;
      try {
        if (room !== 'hall' && !(history.state && history.state.maison)) history.pushState({ maison: room }, '');
        else if (room !== 'hall') history.replaceState({ maison: room }, '');
        else if (history.state && history.state.maison && !opts.fromPop) history.back();
      } catch (e) {}
      try { room === 'hall' ? sessionStorage.removeItem('sf_maison_room') : sessionStorage.setItem('sf_maison_room', room); } catch (e) {}
      root.querySelectorAll('.m-door.chosen').forEach(d => d.classList.remove('chosen'));
      updateNav();
      setTimeout(() => { to.classList.remove('arriving'); root.classList.remove('arrived'); busy = false; }, noAnim ? 0 : 900);
      if (room === 'hall') requestAnimationFrame(centerPanoIfNeeded);
      greet(room);
    };
    if (noAnim) { swap(); return; }
    from.classList.add('leaving');
    root.classList.add(backward ? 'backing' : 'walking');
    setTimeout(swap, backward ? 560 : 920);
  }
  function centerPanoIfNeeded() {
    const pano = root.querySelector('.m-pano');
    if (pano.scrollLeft === 0 && pano.scrollWidth > pano.clientWidth) centerPano();
  }

  // ── L'Archiviste ───────────────────────────────────────────
  function say(lines, choices, done) {
    lineQueue = Array.isArray(lines) ? lines.slice() : [lines];
    onLinesDone = done || null;
    pendingChoices = choices || null;
    root.querySelector('.m-narrator').classList.remove('hidden');
    root.classList.add('narrating');
    nextLine();
  }
  let pendingChoices = null, fullLine = '';
  function nextLine() {
    const box = root.querySelector('.m-narrator');
    const p = root.querySelector('.m-line');
    const ch = root.querySelector('.m-choices');
    ch.innerHTML = '';
    box.classList.remove('can-next');
    if (!lineQueue.length) return;
    fullLine = lineQueue.shift();
    const last = lineQueue.length === 0;
    let i = 0;
    p.textContent = '';
    root.querySelector('.m-portrait').classList.add('talking');
    clearInterval(typing);
    const noAnim = animOff();
    typing = setInterval(() => {
      i += 2;
      p.textContent = fullLine.slice(0, i);
      if (i % 20 === 0) measureNarrator();
      if (noAnim || i >= fullLine.length) finishLine(last);
    }, 22);
  }
  function finishLine(last) {
    clearInterval(typing); typing = null;
    root.querySelector('.m-line').textContent = fullLine;
    root.querySelector('.m-portrait').classList.remove('talking');
    const box = root.querySelector('.m-narrator');
    if (!last) { box.classList.add('can-next'); measureNarrator(); return; }
    if (pendingChoices) {
      const ch = root.querySelector('.m-choices');
      pendingChoices.forEach(c => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'm-choice' + (c.primary ? ' primary' : '');
        b.textContent = c.label;
        b.addEventListener('click', e => { e.stopPropagation(); SFHaptics.tap(); c.action(); });
        ch.appendChild(b);
      });
    }
    measureNarrator();
    const done = onLinesDone; onLinesDone = null;
    if (done) done();
  }
  function advance() {
    if (typing) { finishLine(lineQueue.length === 0); return; }
    if (lineQueue.length) { SFHaptics.tap(); nextLine(); return; }
    if (!pendingChoices) hideNarrator();
  }
  function hideNarrator() { root.querySelector('.m-narrator').classList.add('hidden'); root.classList.remove('narrating'); }
  function measureNarrator() {
    const box = root.querySelector('.m-narrator');
    root.style.setProperty('--m-narr-h', box.offsetHeight + 'px');
  }
  function stopTalking() { clearInterval(typing); typing = null; lineQueue = []; pendingChoices = null; hideNarrator(); }

  function greet(room) {
    if (introRunning) return;
    const t = T();
    if (room === 'hall') {
      const bm = lastBookmark();
      if (bm) {
        say(fill(t.say.hallResume, { story: bm.storyName || '…' }), [
          { label: t.resume, primary: true, action: () => goPage('game.html?story=' + encodeURIComponent(bm.storyFile)) }
        ]);
      } else {
        const pool = t.say.hallBack;
        say(pool[Math.floor(Math.random() * pool.length)]);
      }
      return;
    }
    // Une pièce ne se présente en entier qu'aux premières visites
    const key = 'sf_maison_seen_' + room;
    const n = +(localStorage.getItem(key) || 0);
    if (n < 2) { say(t.say[room]); localStorage.setItem(key, String(n + 1)); }
  }

  // ── Première visite : langue puis visite guidée ────────────
  let introRunning = false;
  function pickLanguage(done) {
    introRunning = true;
    say([LANG_PICK.line, LANG_PICK.sub], ['fr', 'en', 'es'].map(l => ({
      label: LANG_PICK.names[l], primary: l === lang(),
      action: () => {
        localStorage.setItem('sf_lang', l);
        localStorage.setItem('sf_lang_chosen', '1');
        if (typeof setLang === 'function') setLang(l);
        applyTexts();
        done();
      }
    })));
  }
  function startIntro(replay) {
    introRunning = true;
    if (current !== 'hall' && replay) { go('hall', null, { silent: true }); setTimeout(() => startIntro(false), 1000); return; }
    const t = T();
    const finish = () => {
      introRunning = false;
      ['sf_demo_shown', 'sf_tuto_shown', 'sf_maison_intro'].forEach(k => localStorage.setItem(k, '1'));
    };
    root.querySelectorAll('.m-door').forEach(d => d.classList.add('pulse'));
    say(t.intro, [
      { label: fill(t.introStart, { story: starterTitle() }), primary: true, action: () => { finish(); goPage(starterUrl()); } },
      { label: t.introVisit, action: () => {
        finish(); hideNarrator();
        setTimeout(() => root.querySelectorAll('.m-door').forEach(d => d.classList.remove('pulse')), 6000);
        afterIntro();
      } }
    ]);
  }
  // Code parental (formulaire, reste un écran à part) via l'onboarding existant
  function afterIntro() {
    if (window.SFOnboarding) SFOnboarding.start({ onLangChange: l => { if (typeof setLang === 'function') setLang(l); applyTexts(); }, onComplete: () => {} });
  }

  // ── Démarrage ──────────────────────────────────────────────
  function start() {
    build();
    let back = null;
    try { back = sessionStorage.getItem('sf_maison_room'); } catch (e) {}
    const firstTime = !localStorage.getItem('sf_maison_intro') && !localStorage.getItem('sf_tuto_shown');
    const needLang = !localStorage.getItem('sf_lang_chosen');
    if (back && back !== 'hall' && !firstTime && !needLang) {
      // Retour d'une page : on revient dans la pièce quittée
      const v = root.querySelector(`.m-view[data-room="${back}"]`);
      if (v) {
        root.querySelector('.m-view.active').classList.remove('active');
        renderItems(back); v.classList.add('active', 'arriving'); current = back; updateNav();
        try { history.pushState({ maison: back }, ''); } catch (e) {}
        setTimeout(() => v.classList.remove('arriving'), 900);
      }
      afterIntro();
      return;
    }
    setTimeout(() => {
      if (needLang) pickLanguage(() => firstTime ? startIntro() : (introRunning = false, greet('hall'), afterIntro()));
      else if (firstTime) startIntro();
      else { greet('hall'); afterIntro(); }
    }, 650);
  }

  return { start, go, say, applyTexts, startIntro, get current() { return current; } };
})();
