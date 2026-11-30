/* ══════════════════════════════════════════════════════════════
   La Maison des Histoires — accueil immersif (index.html)
   - Une seule fresque peinte (Galerie · Bibliothèque · Hall · Bureau · Salon) :
     chaque onglet du bas = une zone de l'image ; on glisse le doigt ou on touche
     un onglet, et le décor défile jusqu'à la pièce voulue. Portrait uniquement.
   - L'Archiviste remplace les popups d'accueil (langue, démo, astuces) :
     il parle dans une boîte de dialogue, on touche pour continuer.
   - Les pièces réutilisent les fonctions existantes de l'accueil
     (openOptions, SFCommunity.open, openSubmitPopup…) et les autres pages.
   ══════════════════════════════════════════════════════════════ */
// SFHaptics (vibrations) : défini dans sf-shared.js

window.SFMaison = (function () {
  'use strict';

  // ── Décor : fresque encre et lavis (maison_3d.py → FRESQUE_STYLE=encre gen_huile.py, 2026-11-08 ; huile du 06/11 dans fableris-art/maison3d/bandes_huile) ──
  // 5 zones de même largeur, dans l'ordre de ROOM_ORDER.
  const ART = {
    portrait: 'assets/maison/archiviste.webp',
    kidsPortrait: 'assets/kids/aikito.webp',      // Fableris Kids : Aikito remplace l'Archiviste
    // Fresque coupée en bandes verticales (fresque_0..7.webp) : d'un seul tenant
    // (6856x2400 ≈ 66 Mo décodée) le WebView Android la décodait à mi-résolution
    // → floue. Chaque bande (~8 Mo) est affichée à pleine résolution.
    fresque: { w: 6856, h: 2400, parts: 8, src: i => `assets/maison/fresque_${i}.webp`, winter: i => `assets/maison/fresque_hiver_${i}.webp` },
    // Fableris Kids : la Cabane aux Histoires (aquarelle + LoRA StoryBook Redmond, gen_fresque.py FRESQUE_THEME=kids, 2026-11-09)
    kidsFresque: { w: 6856, h: 2400, parts: 8, src: i => `assets/kids/fresque_${i}.webp`, winter: i => `assets/kids/fresque_hiver_${i}.webp` }
  };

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
      lookHint: '← Glisse pour changer de pièce →',
      archivist: "L'Archiviste",
      rooms: { hall: 'Hall', bibliotheque: 'Bibliothèque', galerie: 'Galerie des Mondes', bureau: 'Bureau', salon: 'Salon des Voyageurs' },
      navShort: { hall: 'Hall', bibliotheque: 'Biblio', galerie: 'Galerie', bureau: 'Bureau', salon: 'Salon' },
      subs: {
        hall: 'Où allons-nous aujourd\'hui ?',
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
        'Glisse le doigt sur le côté, ou touche les onglets en bas, pour passer d\'une pièce à l\'autre : la Galerie des Mondes, la Bibliothèque, le Bureau et le Salon.',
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
        packKids: ['Fableris Kids', 'De grandes aventures pour les petits'],
        packLames: ['Les Cinq Lames', 'Fantasy · alliances et trahisons'],
        packCosmos: ['Cosmos', 'Science-fiction · au-delà des étoiles'],
        packAbysses: ['Les Profondeurs', 'Mystère · sous la surface'],
        more: ['Tout voir', '+{n} autres'],
        options: ['Paramètres', 'Langue, vitesse du texte, Fableris Kids'],
        code: ['Code créateur', 'Débloquer un contenu'],
        ai: ['Créer avec l\'IA', 'Imagine ta propre histoire'],
        submit: ['Écrire une histoire', 'Proposer ton récit à la maison'],
        replay: ['Revoir la visite', 'L\'Archiviste te refait le tour'],
        news: ['Actualités', 'Les nouvelles du studio'],
        community: ['Communauté', 'Les créations des autres voyageurs'],
        multiplayer: ['Multijoueur', 'Une histoire à plusieurs, en wifi local'],
        contact: ['Nous écrire', 'Une idée, un souci ? Écris-nous']
      },
      tagBeta: 'BÊTA', tagNew: 'OFFERT', tagNewPack: 'NOUVEAU'
    },
    en: {
      tagline: 'The House of Stories',
      lookHint: '← Swipe to change room →',
      archivist: 'The Archivist',
      rooms: { hall: 'Hall', bibliotheque: 'Library', galerie: 'Gallery of Worlds', bureau: 'Study', salon: 'Travellers\' Lounge' },
      navShort: { hall: 'Hall', bibliotheque: 'Library', galerie: 'Gallery', bureau: 'Study', salon: 'Lounge' },
      subs: {
        hall: 'Where shall we go today?',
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
        'Swipe sideways, or tap the tabs at the bottom, to move from room to room: the Gallery of Worlds, the Library, the Study and the Lounge.',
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
        more: ['See all', '+{n} more'],
        options: ['Settings', 'Language, text speed, Fableris Kids'],
        code: ['Creator code', 'Unlock content'],
        ai: ['Create with AI', 'Imagine your own story'],
        submit: ['Write a story', 'Offer your tale to the house'],
        replay: ['Replay the tour', 'The Archivist shows you around again'],
        news: ['News', 'Word from the studio'],
        community: ['Community', 'Creations by fellow travellers'],
        multiplayer: ['Multiplayer', 'One story, several players, local wifi'],
        contact: ['Write to us', 'An idea, a problem? Tell us']
      },
      tagBeta: 'BETA', tagNew: 'FREE', tagNewPack: 'NEW'
    },
    es: {
      tagline: 'La Casa de las Historias',
      lookHint: '← Desliza para cambiar de sala →',
      archivist: 'El Archivero',
      rooms: { hall: 'Vestíbulo', bibliotheque: 'Biblioteca', galerie: 'Galería de los Mundos', bureau: 'Despacho', salon: 'Salón de los Viajeros' },
      navShort: { hall: 'Vestíbulo', bibliotheque: 'Biblioteca', galerie: 'Galería', bureau: 'Despacho', salon: 'Salón' },
      subs: {
        hall: '¿Adónde vamos hoy?',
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
        'Desliza el dedo hacia un lado, o toca las pestañas de abajo, para pasar de una sala a otra: la Galería de los Mundos, la Biblioteca, el Despacho y el Salón.',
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
        packKids: ['Fableris Kids', 'Grandes aventuras para los pequeños'],
        packLames: ['Las Cinco Espadas', 'Fantasía · alianzas y traiciones'],
        packCosmos: ['Cosmos', 'Ciencia ficción · más allá de las estrellas'],
        packAbysses: ['Las Profundidades', 'Misterio · bajo la superficie'],
        more: ['Ver todo', '+{n} más'],
        options: ['Ajustes', 'Idioma, velocidad del texto, Fableris Kids'],
        code: ['Código de creador', 'Desbloquear contenido'],
        ai: ['Crear con IA', 'Imagina tu propia historia'],
        submit: ['Escribir una historia', 'Ofrece tu relato a la casa'],
        replay: ['Repetir la visita', 'El Archivero te enseña la casa otra vez'],
        news: ['Noticias', 'Novedades del estudio'],
        community: ['Comunidad', 'Creaciones de otros viajeros'],
        multiplayer: ['Multijugador', 'Una historia entre varios, wifi local'],
        contact: ['Escríbenos', '¿Una idea, un problema? Cuéntanos']
      },
      tagBeta: 'BETA', tagNew: 'GRATIS', tagNewPack: 'NUEVO'
    }
  };
  const LANG_PICK = {
    line: 'Bienvenue, voyageur · Welcome, traveller · Bienvenido, viajero',
    sub: 'En quelle langue veux-tu lire ? · Which language? · ¿En qué idioma?',
    names: { fr: 'Français', en: 'English', es: 'Español' }
  };

  // ── État ───────────────────────────────────────────────────
  let root, current = 'hall', busy = false, lineQueue = [], typing = null, onLinesDone = null;
  // Noël : version enneigée de la fresque (mêmes dimensions, même composition → zones et tuiles inchangées)
  const fresqueArt = () => {
    const a = kids() ? ART.kidsFresque : ART.fresque;
    return season() === 'christmas' && a.winter ? Object.assign({}, a, { src: a.winter }) : a;
  };
  const ROOM_ORDER = ['galerie', 'bibliotheque', 'hall', 'bureau', 'salon'];   // de gauche à droite dans la fresque

  function lang() {
    const l = (typeof currentLang === 'string' && currentLang) || localStorage.getItem('sf_lang') || 'fr';
    return TXT[l] ? l : 'fr';
  }
  // ── Fableris Kids (2026-11-09) : la Cabane aux Histoires, Aikito guide à la place de l'Archiviste ──
  const KIDS_TXT = {
    fr: {
      tagline: 'La Cabane aux Histoires',
      lookHint: '← Glisse pour explorer la cabane →',
      archivist: 'Aikito',
      rooms: { hall: 'La Cabane', bibliotheque: 'Mes livres', galerie: 'Les Portes Magiques', bureau: 'Mon coin', salon: 'Les nouvelles' },
      navShort: { hall: 'Cabane', bibliotheque: 'Livres', galerie: 'Portes', bureau: 'Mon coin', salon: 'Nouvelles' },
      subs: {
        hall: 'On lit quoi aujourd\'hui ?',
        bibliotheque: 'Toutes tes aventures sont rangées ici.',
        galerie: 'Derrière chaque porte, un monde à explorer !',
        bureau: 'Tes trouvailles, et les réglages des grands.',
        salon: 'Les nouvelles de la cabane.'
      },
      say: {
        hallBack: ['Wouf ! Te revoilà ! Je t\'attendais !', 'Ouaf ! On part à l\'aventure ?', 'Tu m\'as manqué ! On lit une histoire ?'],
        hallResume: 'Wouf ! « {story} » t\'attend. On continue ?',
        bibliotheque: 'Ici, je range tous tes livres : ceux que tu lis, et ceux que tu as finis !',
        galerie: 'Chaque porte cache une histoire. Laquelle on ouvre ?',
        bureau: 'Ici, tu retrouves tout ce que tu as découvert. Et les grands peuvent régler l\'appli.',
        salon: 'Ici, il y a les nouvelles de la cabane !'
      },
      intro: [
        'Wouf ! Bonjour ! Moi, c\'est Aikito. Bienvenue dans ma cabane aux histoires !',
        'Ici, c\'est TOI le héros. Tu choisis ce qui se passe… et l\'histoire change !',
        'Glisse ton doigt sur le côté, ou touche les boutons en bas, pour visiter la cabane.',
        'Pendant une histoire, touche l\'étoile en haut de l\'écran pour ouvrir le menu.',
        'On commence par mon histoire à moi ? Elle est toute courte !'
      ],
      introStart: 'Lire « {story} »',
      introVisit: 'Visiter la cabane',
      resume: 'Continuer',
      items: {
        resume: ['Continuer mon histoire', '{story}'],
        library: ['Toutes les histoires', 'Choisis ta prochaine aventure'],
        starter: ['Ma première histoire', '{story} · toute courte'],
        progress: ['Mes trouvailles', 'Les fins que tu as découvertes'],
        packKids: ['Fableris Kids', 'Les histoires de la cabane'],
        options: ['Réglages des grands', 'Pour papa, maman ou la maîtresse'],
        replay: ['Revoir la visite', 'Aikito te refait le tour']
      }
    },
    en: {
      tagline: 'The Story Treehouse',
      lookHint: '← Swipe to explore the treehouse →',
      archivist: 'Aikito',
      rooms: { hall: 'The Treehouse', bibliotheque: 'My books', galerie: 'The Magic Doors', bureau: 'My corner', salon: 'News' },
      navShort: { hall: 'Treehouse', bibliotheque: 'Books', galerie: 'Doors', bureau: 'My corner', salon: 'News' },
      subs: {
        hall: 'What shall we read today?',
        bibliotheque: 'All your adventures are kept here.',
        galerie: 'Behind every door, a world to explore!',
        bureau: 'Your discoveries, and the grown-ups\' settings.',
        salon: 'News from the treehouse.'
      },
      say: {
        hallBack: ['Woof! You\'re back! I was waiting for you!', 'Arf! Shall we go on an adventure?', 'I missed you! Shall we read a story?'],
        hallResume: 'Woof! "{story}" is waiting for you. Shall we keep going?',
        bibliotheque: 'This is where I keep all your books: the ones you\'re reading, and the ones you\'ve finished!',
        galerie: 'Every door hides a story. Which one shall we open?',
        bureau: 'Here you\'ll find everything you\'ve discovered. And grown-ups can change the settings.',
        salon: 'Here\'s the news from the treehouse!'
      },
      intro: [
        'Woof! Hello! I\'m Aikito. Welcome to my story treehouse!',
        'Here, YOU are the hero. You choose what happens… and the story changes!',
        'Swipe sideways, or tap the buttons at the bottom, to visit the treehouse.',
        'During a story, tap the star at the top of the screen to open the menu.',
        'Shall we start with my very own story? It\'s a short one!'
      ],
      introStart: 'Read "{story}"',
      introVisit: 'Visit the treehouse',
      resume: 'Continue',
      items: {
        resume: ['Continue my story', '{story}'],
        library: ['All stories', 'Pick your next adventure'],
        starter: ['My first story', '{story} · a short one'],
        progress: ['My discoveries', 'The endings you\'ve found'],
        packKids: ['Fableris Kids', 'Stories from the treehouse'],
        options: ['Grown-ups\' settings', 'For parents and teachers'],
        replay: ['Replay the tour', 'Aikito shows you around again']
      }
    },
    es: {
      tagline: 'La Casita de los Cuentos',
      lookHint: '← Desliza para explorar la casita →',
      archivist: 'Aikito',
      rooms: { hall: 'La Casita', bibliotheque: 'Mis libros', galerie: 'Las Puertas Mágicas', bureau: 'Mi rincón', salon: 'Noticias' },
      navShort: { hall: 'Casita', bibliotheque: 'Libros', galerie: 'Puertas', bureau: 'Mi rincón', salon: 'Noticias' },
      subs: {
        hall: '¿Qué leemos hoy?',
        bibliotheque: 'Aquí se guardan todas tus aventuras.',
        galerie: '¡Detrás de cada puerta, un mundo por explorar!',
        bureau: 'Tus descubrimientos y los ajustes de los mayores.',
        salon: 'Las noticias de la casita.'
      },
      say: {
        hallBack: ['¡Guau! ¡Ya volviste! ¡Te estaba esperando!', '¡Guau! ¿Nos vamos de aventura?', '¡Te eché de menos! ¿Leemos un cuento?'],
        hallResume: '¡Guau! «{story}» te espera. ¿Seguimos?',
        bibliotheque: 'Aquí guardo todos tus libros: los que estás leyendo y los que ya terminaste.',
        galerie: 'Cada puerta esconde un cuento. ¿Cuál abrimos?',
        bureau: 'Aquí encuentras todo lo que has descubierto. Y los mayores pueden cambiar los ajustes.',
        salon: '¡Aquí están las noticias de la casita!'
      },
      intro: [
        '¡Guau! ¡Hola! Soy Aikito. ¡Bienvenido a mi casita de los cuentos!',
        'Aquí, el héroe eres TÚ. Tú eliges lo que pasa… ¡y el cuento cambia!',
        'Desliza el dedo hacia un lado, o toca los botones de abajo, para visitar la casita.',
        'Durante un cuento, toca la estrella de arriba para abrir el menú.',
        '¿Empezamos con mi propio cuento? ¡Es cortito!'
      ],
      introStart: 'Leer «{story}»',
      introVisit: 'Visitar la casita',
      resume: 'Continuar',
      items: {
        resume: ['Continuar mi cuento', '{story}'],
        library: ['Todos los cuentos', 'Elige tu próxima aventura'],
        starter: ['Mi primer cuento', '{story} · cortito'],
        progress: ['Mis descubrimientos', 'Los finales que encontraste'],
        packKids: ['Fableris Kids', 'Los cuentos de la casita'],
        options: ['Ajustes de los mayores', 'Para padres y maestros'],
        replay: ['Repetir la visita', 'Aikito te enseña la casita otra vez']
      }
    }
  };
  // ── Saison (sf-theme.js → SF_THEME) : Noël ──────────────────
  // Répliques de l'Archiviste / d'Aikito, annonce du concours (une fois par concours)
  // et de la nouvelle histoire Kids (une fois).
  const SEASON_TXT = {
    christmas: {
      fr: {
        hallBack: [
          'La neige est tombée sur la maison. Les histoires ont allumé leurs bougies.',
          'Il fait doux près de la cheminée, ce soir. Une histoire, pour patienter jusqu\'à Noël ?',
          'Les guirlandes s\'allument quand un voyageur revient. Bon retour.'
        ],
        contest: [
          'Noël approche, et la maison a besoin de toi.',
          'Un concours est ouvert : écris une histoire sur la « Magie de Noël ». Conte de fêtes, miracle discret ou aventure dans la neige…',
          'La plus belle sera publiée ici même, avec ton nom sur la couverture. Tu as jusqu\'au {deadline}.'
        ],
        contestGo: 'Voir le concours',
        later: 'Plus tard',
        kids: {
          hallBack: ['Wouf ! Il neige sur la cabane ! ❄️', 'Ouaf ! Tu sens ? Ça sent les biscuits de Noël !', 'Wouf wouf ! Noël arrive bientôt ! On lit une histoire ?'],
          story: ['Wouf ! J\'ai une nouvelle histoire de Noël pour toi !', 'Une lettre au Père Noël s\'est envolée dans la neige… On la retrouve ensemble ?'],
          storyGo: 'Lire l\'histoire',
        }
      },
      en: {
        hallBack: [
          'Snow has fallen on the house. The stories have lit their candles.',
          'It is warm by the fire tonight. A story, to wait for Christmas?',
          'The garlands light up when a traveller returns. Welcome back.'
        ],
        contest: [
          'Christmas is coming, and the house needs you.',
          'A contest is open: write a story on the theme “Christmas Magic”. A holiday tale, a quiet miracle or an adventure in the snow…',
          'The finest one will be published right here, with your name on the cover. You have until {deadline}.'
        ],
        contestGo: 'See the contest',
        later: 'Later',
        kids: {
          hallBack: ['Woof! It\'s snowing on the treehouse! ❄️', 'Arf! Can you smell it? Christmas cookies!', 'Woof woof! Christmas is coming soon! Shall we read a story?'],
          story: ['Woof! I have a new Christmas story for you!', 'A letter to Santa flew away in the snow… Shall we find it together?'],
          storyGo: 'Read the story',
        }
      },
      es: {
        hallBack: [
          'Ha nevado sobre la casa. Las historias han encendido sus velas.',
          'Se está bien junto a la chimenea esta noche. ¿Una historia para esperar la Navidad?',
          'Las guirnaldas se encienden cuando vuelve un viajero. Bienvenido de nuevo.'
        ],
        contest: [
          'Se acerca la Navidad, y la casa te necesita.',
          'Hay un concurso abierto: escribe una historia sobre la «Magia de Navidad». Un cuento festivo, un milagro discreto o una aventura en la nieve…',
          'La más bonita se publicará aquí mismo, con tu nombre en la portada. Tienes hasta el {deadline}.'
        ],
        contestGo: 'Ver el concurso',
        later: 'Más tarde',
        kids: {
          hallBack: ['¡Guau! ¡Nieva sobre la cabaña! ❄️', '¡Guau! ¿Lo hueles? ¡Galletas de Navidad!', '¡Guau guau! ¡Ya casi es Navidad! ¿Leemos una historia?'],
          story: ['¡Guau! ¡Tengo una nueva historia de Navidad para ti!', 'Una carta a Papá Noel se ha volado en la nieve… ¿La buscamos juntos?'],
          storyGo: 'Leer la historia',
        }
      }
    }
  };
  const SEASON_STORY = { christmas: { files: { fr: 'stories/fr/lettre_envolee.json', en: 'stories/en/lettre_envolee_en.json', es: 'stories/es/lettre_envolee_es.json' } } };
  function season() { return window.SFTheme ? SFTheme.get() : 'default'; }
  function seasonTxt() { return SEASON_TXT[season()]?.[lang()] || null; }
  function seasonDate(d) {
    try {
      const l = lang();
      return new Date(d + 'T12:00:00').toLocaleDateString(l === 'en' ? 'en-GB' : l === 'es' ? 'es-ES' : 'fr-FR', { day: 'numeric', month: 'long' });
    } catch (e) { return d; }
  }
  // Annonce de saison au hall (une seule fois) : true si l'Archiviste/Aikito a parlé
  async function seasonAnnounce() {
    const st = seasonTxt();
    if (!st) return false;
    if (kids()) {
      const story = SEASON_STORY[season()];
      const key = 'sf_maison_season_story_' + season();
      if (!story || localStorage.getItem(key)) return false;
      localStorage.setItem(key, '1');
      say(st.kids.story, [
        { label: st.kids.storyGo, primary: true, action: () => goPage('game.html?story=' + encodeURIComponent(story.files[lang()] || story.files.fr)) },
        { label: st.later, action: () => hideNarrator() }
      ]);
      return true;
    }
    let d = null;
    try { d = window.SFCommunity ? await SFCommunity.loadData() : null; } catch (e) {}
    const c = d?.contest;
    if (!c?.active || !d.popup_id) return false;
    const key = 'sf_maison_contest_' + d.popup_id;
    if (localStorage.getItem(key)) return false;
    localStorage.setItem(key, '1');
    say(st.contest.map(l => fill(l, { deadline: seasonDate(c.deadline) })), [
      { label: st.contestGo, primary: true, action: () => { hideNarrator(); call(() => SFCommunity.open()); } },
      { label: st.later, action: () => hideNarrator() }
    ]);
    return true;
  }
  // Décor de saison posé sur la fresque : neige + guirlande lumineuse en haut
  function seasonDecor() {
    if (season() !== 'christmas') return;
    root.classList.add('m-xmas');
    if (window.SFTheme) SFTheme.snow(root.querySelector('.m-snow-host'), { density: 1.25, big: true, outline: kids() });
    drawGarland();
    window.addEventListener('resize', drawGarland);
  }
  // Guirlande de sapin dessinée en pixels réels (pas d'étirement) : festons d'aiguilles, nœuds rouges aux attaches,
  // ampoules qui scintillent. Aiguilles = petits traits pseudo-aléatoires (graine fixe → même dessin à chaque affichage).
  function drawGarland() {
    const g = root && root.querySelector('.m-garland');
    if (!g || season() !== 'christmas') return;
    const W = root.clientWidth || innerWidth, H = 64, sag = 20, top = 10;
    const n = Math.max(3, Math.round(W / 105)), w = W / n;
    const colors = ['#ff4b4b', '#ffd34d', '#4fd07a', '#5fb8ff', '#ff8ad8'];
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const yAt = (x0, t) => top + 2 * sag * t * (1 - t);
    let needles = { d: '', m: '', l: '' }, path = `M0 ${top} `, bulbs = '', bows = '', k = 0;
    for (let i = 0; i < n; i++) {
      const x0 = i * w;
      path += `Q${(x0 + w / 2).toFixed(1)} ${top + 2 * sag} ${(x0 + w).toFixed(1)} ${top} `;
      for (let s = 0; s <= 1; s += 0.018) {
        const x = x0 + w * s, y = yAt(x0, s);
        for (const tone of ['d', 'm', 'l']) {
          const ang = rnd() * 6.2832, len = (tone === 'd' ? 7 : tone === 'm' ? 6 : 4) + rnd() * 3;
          needles[tone] += `M${x.toFixed(1)} ${y.toFixed(1)}l${(Math.cos(ang) * len).toFixed(1)} ${(Math.sin(ang) * len * 0.8).toFixed(1)}`;
        }
      }
      for (const t of [0.25, 0.5, 0.75]) {
        const x = x0 + w * t, y = yAt(x0, t) + 4;
        const c = colors[k % colors.length];
        bulbs += `<g class="m-bulb b${k % 3}" style="color:${c}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><rect x="-2.5" y="-1" width="5" height="5" rx="1" fill="#c9a24a"/><ellipse cy="10" rx="5" ry="7" fill="currentColor"/><ellipse cx="-1.6" cy="7.5" rx="1.4" ry="2.4" fill="#fff" opacity=".6"/></g>`;
        k++;
      }
    }
    // Nœuds rouges à chaque attache (y compris les bords)
    for (let i = 0; i <= n; i++) {
      const x = i * w;
      bows += `<g transform="translate(${x.toFixed(1)} ${top})"><path d="M0 0C-9 -9 -15 -2 -12 4C-9 9 -3 4 0 0Z M0 0C9 -9 15 -2 12 4C9 9 3 4 0 0Z" fill="#c4202e" stroke="#7d1018" stroke-width="1"/><path d="M-1 1L-6 16L-2 14L0 17Z M1 1L6 16L2 14L0 17Z" fill="#a8121f"/><circle r="3.2" fill="#e0303e" stroke="#7d1018" stroke-width="1"/></g>`;
    }
    g.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
      <path d="${path}" fill="none" stroke="#173a22" stroke-width="9" stroke-linecap="round"/>
      <path d="${needles.d}" stroke="#1d4a2b" stroke-width="2.2" stroke-linecap="round"/>
      <path d="${needles.m}" stroke="#2f6b3d" stroke-width="1.8" stroke-linecap="round"/>
      <path d="${needles.l}" stroke="#5e9a5c" stroke-width="1.3" stroke-linecap="round"/>
      ${bulbs}${bows}</svg>`;
  }

  function merge(a, b) {
    const o = Array.isArray(a) ? a.slice() : Object.assign({}, a);
    for (const k in b) o[k] = (b[k] && typeof b[k] === 'object' && !Array.isArray(b[k]) && a && a[k]) ? merge(a[k], b[k]) : b[k];
    return o;
  }
  const kidsCache = {};
  function T() {
    const l = lang();
    if (!kids()) return TXT[l];
    return kidsCache[l] || (kidsCache[l] = merge(TXT[l], KIDS_TXT[l] || {}));
  }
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

  // ── Actions des pièces ─────────────────────────────────────
  function goPage(url) {
    try { sessionStorage.setItem('sf_maison_room', current); } catch (e) {}
    SFHaptics.tap();
    root.classList.add('leaving-page');
    setTimeout(() => { window.location.href = url; }, 180);
  }
  function call(fn) { SFHaptics.tap(); try { fn(); } catch (e) { console.error(e); } }

  // ── Galerie : packs ─────────────────────────────────────────
  // Liste tirée de SFBilling.PLAY_PRODUCT_PACKS (packs réellement en vente) :
  // un nouveau DLC apparaît tout seul. Convention : le DERNIER de cette liste
  // est la nouveauté (pastille « NOUVEAU » tant qu'il n'est pas acheté).
  // Pour un nouveau pack, ajouter son icône (et ses textes) dans PACK_META ;
  // sans entrée, il s'affiche quand même avec ✦ et son identifiant.
  const PACK_META = {
    cinq_lames: { key: 'packLames', ic: '⚔' },
    cosmos:     { key: 'packCosmos', ic: '🪐' },
    abysses:    { key: 'packAbysses', ic: '🌊' },
    free:       { key: 'packFree', ic: '✦' },
    kids:       { key: 'packKids', ic: '🧒' }
  };
  const GRID_MAX = 6;   // 2 rangées de 3 : au-delà, le décor serait caché
  function packEntry(id, opts = {}) {
    const m = PACK_META[id];
    if (m) return { id, key: m.key, ic: m.ic, opts };
    const name = id.replace(/_/g, ' ').replace(/^./, c => c.toUpperCase());
    return { id, key: 'pack_' + id, ic: '✦', opts: { ...opts, label: [name, ''] } };
  }
  function galleryPacks() {
    const free = [packEntry('free'), packEntry('kids')];
    if (kids()) return free.reverse();
    const B = window.SFBilling;
    const paid = (B?.PLAY_PRODUCT_PACKS || ['cinq_lames', 'cosmos', 'abysses']).slice();
    const owned = id => { try { return !!B?.isUnlocked(id); } catch (e) { return false; } };
    const newest = paid[paid.length - 1];
    const first = [], mine = [], others = [];
    paid.forEach(id => {
      if (id === newest && !owned(id)) first.push(packEntry(id, { featured: true, tag: T().tagNewPack }));
      else if (owned(id)) mine.push(packEntry(id));
      else others.push(packEntry(id));
    });
    let list = first.concat(mine, others);
    // Trop de packs : gratuits et enfants restent visibles, la dernière tuile = « Tout voir »
    const room = GRID_MAX - free.length;
    if (list.length > room) {
      const hidden = list.length - (room - 1);
      list = list.slice(0, room - 1).concat(free, [{ id: 'all', key: 'more', ic: '⋯', opts: { vars: { n: hidden }, more: true } }]);
      return list;
    }
    return list.concat(free);
  }
  // Pièces autres que la Galerie : au-delà de GRID_MAX tuiles, la dernière
  // devient « Tout voir » vers la page complète (si la pièce en a une).
  const ROOM_MORE = { bibliotheque: 'bibliotheque.html' };
  function capItems(room, out) {
    if (room === 'hall' || room === 'galerie') return out;
    const wide = out.filter(it => it.wide), grid = out.filter(it => !it.wide);
    if (grid.length <= GRID_MAX || !ROOM_MORE[room]) return out;
    const keep = grid.slice(0, GRID_MAX - 1), hidden = grid.length - keep.length;
    keep.push({ key: 'more', ic: '⋯', action: () => goPage(ROOM_MORE[room]), vars: { n: hidden }, more: true });
    return wide.concat(keep);
  }

  function roomItems(room) {
    const it = T().items, out = [];
    const add = (key, ic, action, opts = {}) => out.push({ key, ic, action, ...opts });
    if (room === 'hall') {
      const bm = lastBookmark();
      if (bm) add('resume', '▶', () => goPage('game.html?story=' + encodeURIComponent(bm.storyFile)), { vars: { story: bm.storyName || '…' }, featured: true, wide: true });
      if (!bm && window.SFShared?.shouldShowStarterHint?.()) add('starter', '✦', () => goPage(starterUrl()), { vars: { story: starterTitle() }, tag: T().tagNew, featured: true, wide: true });
      add('library', '📚', () => goPage('stories.html'), { featured: !bm && !window.SFShared?.shouldShowStarterHint?.() });
    } else if (room === 'bibliotheque') {
      const bm = lastBookmark();
      if (bm) add('resume', '▶', () => goPage('game.html?story=' + encodeURIComponent(bm.storyFile)), { vars: { story: bm.storyName || '…' }, featured: true, wide: true });
      const c = window.SFLibrary ? SFLibrary.counts() : { reading: 0, finished: 0, aside: 0, endings: 0 };
      add('reading', '📖', () => goPage('bibliotheque.html#reading'), { tag: c.reading ? String(c.reading) : '' });
      add('finished', '✓', () => goPage('bibliotheque.html#finished'), { tag: c.finished ? String(c.finished) : '' });
      add('aside', '🔖', () => goPage('bibliotheque.html#aside'), { tag: c.aside ? String(c.aside) : '' });
      add('endings', '✦', () => goPage('bibliotheque.html#endings'), { tag: c.endings ? String(c.endings) : '' });
      add('series', '❖', () => goPage('bibliotheque.html#series'));
      add('library', '📚', () => goPage('stories.html'));
    } else if (room === 'galerie') {
      galleryPacks().forEach(p => add(p.key, p.ic, () => goPage(p.id === 'all' ? 'stories.html' : 'stories.html#pack-' + p.id), p.opts));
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
    return capItems(room, out);
  }

  // ── Construction ───────────────────────────────────────────
  // Une couche fixe porte la fresque (déplacée en JS selon le défilement) ;
  // par-dessus, un conteneur qui défile horizontalement, une page par pièce
  // (scroll-snap natif : le doigt glisse, la page se cale).
  function build() {
    root = document.createElement('div');
    root.id = 'maison';
    root.innerHTML = `
      <div class="m-fresque"></div>
      <div class="m-shade"></div><div class="m-pass"></div><div class="m-dust"></div><div class="m-snow-host"></div><div class="m-garland" aria-hidden="true"></div>
      <div class="m-track">
        ${ROOM_ORDER.map(r => `
        <section class="m-view${r === 'hall' ? ' is-hall' : ''}" data-room="${r}">
          <div class="m-room-ui">
            ${r === 'hall' ? '<div class="m-brand"><h1>FABLERIS</h1><p class="m-tagline"></p></div>' : `<div class="m-plaque"><i>${ICONS[r]}</i><span class="m-room-title"></span></div>`}
            <p class="m-room-sub"></p>
            <div class="m-items"></div>
          </div>
        </section>`).join('')}
      </div>
      <div class="m-look-hint"></div>
      <header class="m-top">
        <button class="m-icon-btn m-settings" type="button" aria-label="Options">⚙</button>
      </header>
      <div class="m-narrator hidden" role="status" aria-live="polite">
        <div class="m-portrait"></div>
        <b class="m-name"></b><p class="m-line"></p>
        <div class="m-choices"></div><span class="m-next">▼</span>
      </div>
      <nav class="m-nav"><span class="m-nav-ind"></span>${ROOM_ORDER.map(r => `<button type="button" data-room="${r}"><i>${ICONS[r]}</i><span></span></button>`).join('')}</nav>`;
    document.body.appendChild(root);
    document.body.classList.add('maison-on');

    fresqueEl = document.createElement('div');
    fresqueEl.className = 'm-fresque-band';
    for (let i = 0; i < fresqueArt().parts; i++) {
      const im = new Image();
      im.alt = ''; im.decoding = 'async'; im.draggable = false;
      im.src = fresqueArt().src(i);
      fresqueEl.appendChild(im);
    }
    root.querySelector('.m-fresque').appendChild(fresqueEl);

    const portrait = root.querySelector('.m-portrait');
    const p = new Image();
    const portraitSrc = kids() ? ART.kidsPortrait : ART.portrait;
    p.onload = () => portrait.style.setProperty('--m-portrait', `url("${portraitSrc}")`);
    p.onerror = () => { portrait.classList.add('fallback'); portrait.textContent = kids() ? '🐶' : '✦'; };
    p.src = portraitSrc;

    // Événements
    track = root.querySelector('.m-track');
    track.addEventListener('scroll', onScroll, { passive: true });
    track.addEventListener('scrollend', onSettle);
    window.addEventListener('resize', () => { layout(); snapTo(current, false); });
    if (window.ResizeObserver) new ResizeObserver(() => { layout(); if (!userScrolled) snapTo(current, false); }).observe(root);
    initMouseDrag();
    root.querySelectorAll('.m-nav button').forEach(b => b.addEventListener('click', () => go(b.dataset.room)));
    root.querySelector('.m-settings').addEventListener('click', () => call(() => openOptions()));
    root.querySelector('.m-narrator').addEventListener('click', e => { if (!e.target.closest('.m-choice')) advance(); });
    document.addEventListener('keydown', e => {
      if (document.querySelector('#options-panel.open, #submit-overlay.open')) return;
      const i = ROOM_ORDER.indexOf(current);
      if (e.key === 'ArrowLeft' && i > 0) go(ROOM_ORDER[i - 1]);
      else if (e.key === 'ArrowRight' && i < ROOM_ORDER.length - 1) go(ROOM_ORDER[i + 1]);
      else if (e.key === 'Escape' && current !== 'hall') go('hall');
    });
    // Bouton retour Android : fermer un panneau ouvert, sinon revenir au hall
    window.SFBackHandler = () => {
      const open = document.querySelector('#options-panel.open, #submit-overlay.open, #mp-beta-overlay.open');
      if (open) { open.classList.remove('open'); return true; }
      for (const id of ['code-overlay', 'pin-overlay']) {
        const el = document.getElementById(id);
        if (el && el.style.display && el.style.display !== 'none') { el.style.display = 'none'; return true; }
      }
      if (current !== 'hall') { go('hall'); return true; }
      return false;
    };
    applyTexts();
    layout();
    seasonDecor();
  }

  // ── Fresque : quelle partie de l'image montrer ─────────────
  // Hauteur de l'image = hauteur de l'écran ; une zone fait donc zw = largeur/5.
  // Pour la position de défilement s (en pages), on centre le point (s + ½)·zw
  // de la fresque au milieu de l'écran → chaque page montre le centre de sa zone,
  // et entre deux pages le décor glisse d'une zone à l'autre.
  // Fluidité : si le WebView sait animer selon le défilement (CSS animation-timeline,
  // Chrome/WebView ≥ 115), la fresque et les transitions sont calculées par le
  // compositeur, au même rythme que le doigt. Sinon (ou écran plus large qu'une
  // zone, où il faut borner), repli en JS synchronisé sur requestAnimationFrame.
  const SCROLL_TL = !!(window.CSS && CSS.supports && CSS.supports('animation-timeline: --a') && CSS.supports('timeline-scope: --a'));
  let fresqueEl, track, zw = 0, fw = 0, userScrolled = false, jsFresque = !SCROLL_TL, rafPending = false;
  function layout() {
    if (!fresqueEl) return;
    const h = root.clientHeight, vw = track.clientWidth || root.clientWidth;
    fw = h * fresqueArt().w / fresqueArt().h;
    zw = fw / ROOM_ORDER.length;
    fresqueEl.style.width = fw + 'px';
    fresqueEl.style.height = h + 'px';
    // Bandes posées bout à bout, 1 px de recouvrement pour ne jamais voir de joint
    const bw = fw / fresqueArt().parts;
    [...fresqueEl.children].forEach((im, i) => { im.style.left = (i * bw) + 'px'; im.style.width = (bw + 1) + 'px'; });
    // Début et fin du trajet : centre de la 1re zone → centre de la dernière
    const n = ROOM_ORDER.length;
    root.style.setProperty('--m-f0', (-(0.5 * zw - vw / 2)) + 'px');
    root.style.setProperty('--m-f1', (-((n - 0.5) * zw - vw / 2)) + 'px');
    jsFresque = !SCROLL_TL || zw < vw || animOff();    // animations coupées : la fresque doit quand même suivre
    root.classList.toggle('m-tl', !jsFresque);
    if (jsFresque) paintFresque(); else fresqueEl.style.transform = '';
  }
  function paintFresque() {
    rafPending = false;
    if (!zw) return;
    const vw = track.clientWidth || 1, sp = track.scrollLeft / vw;
    const off = Math.max(0, Math.min(fw - vw, (sp + 0.5) * zw - vw / 2));
    fresqueEl.style.transform = `translate3d(${-off}px,0,0)`;
  }
  // Pendant le glissement : seulement l'onglet allumé (léger). Le reste
  // (liste rafraîchie, Archiviste, vibration) attend que la page soit posée.
  let settleTimer = null, lastScrollAt = 0;
  function onScroll() {
    if (jsFresque && !rafPending) { rafPending = true; requestAnimationFrame(paintFresque); }
    const vw = track.clientWidth || 1;
    const room = ROOM_ORDER[Math.max(0, Math.min(ROOM_ORDER.length - 1, Math.round(track.scrollLeft / vw)))];
    if (!busy) {
      if (room !== shownRoom) { shownRoom = room; updateNav(room); }
      if (!scrolling) { scrolling = true; root.classList.add('m-scrolling'); if (!introRunning) hideNarrator(); }
      clearTimeout(settleTimer);
      if (!('onscrollend' in window)) settleTimer = setTimeout(onSettle, 140);
    }
    if (userScrolled && !hintGone) { hintGone = true; root.querySelector('.m-look-hint').classList.add('gone'); localStorage.setItem('sf_maison_looked', '1'); }
  }
  let scrolling = false, shownRoom = 'hall', hintGone = false;
  function onSettle() {
    if (busy) return;
    const vw = track.clientWidth || 1, sp = track.scrollLeft / vw;
    if (Math.abs(sp - Math.round(sp)) > 0.02) return;      // pas encore calé
    scrolling = false; root.classList.remove('m-scrolling');
    const room = ROOM_ORDER[Math.round(sp)];
    if (room !== current) arrive(room);
  }
  function snapTo(room, smooth) {
    const i = ROOM_ORDER.indexOf(room);
    track.scrollTo({ left: i * track.clientWidth, behavior: smooth && !animOff() ? 'smooth' : 'auto' });
  }
  // Glisser à la souris (au doigt, c'est le défilement natif)
  function initMouseDrag() {
    let down = false, sx = 0, sl = 0;
    track.addEventListener('touchstart', () => { userScrolled = true; }, { passive: true });
    track.addEventListener('pointerdown', e => {
      if (e.pointerType !== 'mouse' || e.target.closest('button, a, .m-items')) return;
      down = true; sx = e.clientX; sl = track.scrollLeft; userScrolled = true;
      track.classList.add('dragging');
    });
    window.addEventListener('pointermove', e => { if (down) track.scrollLeft = sl - (e.clientX - sx); });
    window.addEventListener('pointerup', () => {
      if (!down) return;
      down = false; track.classList.remove('dragging');
      snapTo(ROOM_ORDER[Math.round(track.scrollLeft / track.clientWidth)], true);
    });
  }

  function applyTexts() {
    if (!root) return;
    const t = T();
    root.querySelector('.m-tagline').textContent = t.tagline;
    root.querySelector('.m-look-hint').textContent = t.lookHint;
    root.querySelector('.m-name').textContent = t.archivist;
    root.querySelectorAll('.m-nav button').forEach(b => { b.querySelector('span').textContent = t.navShort[b.dataset.room]; b.setAttribute('aria-label', t.rooms[b.dataset.room]); });
    ROOM_ORDER.forEach(r => {
      const v = root.querySelector(`.m-view[data-room="${r}"]`);
      const title = v.querySelector('.m-room-title');
      if (title) title.textContent = t.rooms[r];
      v.querySelector('.m-room-sub').textContent = t.subs[r];
      renderItems(r);
    });
    updateNav();
  }

  // Aura de chaque tuile : une pierre de couleur par destination (même clé → même couleur),
  // pour que les tuiles se détachent du décor sombre et se reconnaissent d'un coup d'œil.
  const AURAS = ['#5b8be0', '#4fb486', '#a273e0', '#d4584f', '#e0a840', '#3fb6b6', '#d0709f'];
  const AURA_FIXE = {
    // or : ce qui est offert / la reprise ; vert : les petits ; couleurs de leurs univers pour les packs
    starter: '#e0a840', resume: '#e0a840', packFree: '#e0a840', packKids: '#4fb486',
    packLames: '#d4584f', packCosmos: '#a273e0', packAbysses: '#5b8be0',
    library: '#c9925a', series: '#5b8be0', progress: '#e0a840', more: '#9a8a70',
    options: '#9a8a70', code: '#3fb6b6', ai: '#a273e0', submit: '#4fb486', replay: '#d0709f',
    news: '#5b8be0', community: '#d0709f', multiplayer: '#3fb6b6', contact: '#c9925a'
  };
  function aura(key) {
    key = String(key || '');
    if (AURA_FIXE[key]) return AURA_FIXE[key];
    let h = 0; for (const c of key) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    return AURAS[h % AURAS.length];
  }

  function renderItems(room, onlyIfChanged) {
    const box = root.querySelector(`.m-view[data-room="${room}"] .m-items`);
    const t = T();
    const items = roomItems(room);
    const sig = lang() + '|' + items.map(it => it.key + ':' + (it.tag || '') + ':' + JSON.stringify(it.vars || '')).join(',');
    if (onlyIfChanged && box.dataset.sig === sig) return;     // rien de neuf : on ne touche pas au DOM
    box.dataset.sig = sig;
    box.innerHTML = '';
    items.forEach((it, i) => {
      const [title, sub] = it.label || t.items[it.key] || [it.key, ''];
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'm-item' + (it.featured ? ' featured' : '') + (it.wide ? ' wide' : '') + (it.more ? ' more' : '');
      if (sub) b.title = fill(sub, it.vars);
      b.style.setProperty('--i', i);
      if (room === 'hall') b.style.setProperty('--aura', aura(it.key));   // couleurs : Hall seulement, ailleurs or uni
      b.innerHTML = `<span class="ic">${it.ic}</span><span><b>${esc(fill(title, it.vars))}</b><small>${esc(fill(sub, it.vars))}</small></span>${it.tag ? `<span class="tag">${esc(it.tag)}</span>` : ''}`;
      b.addEventListener('click', it.action);
      box.appendChild(b);
    });
  }

  function updateNav(room = current) {
    root.querySelectorAll('.m-nav button').forEach(b => b.classList.toggle('active', b.dataset.room === room));
    root.querySelectorAll('.m-view').forEach(v => v.classList.toggle('active', v.dataset.room === room));
    root.classList.toggle('in-hall', room === 'hall');
  }

  // ── Déplacements ───────────────────────────────────────────
  // go() : onglet touché → le décor défile jusqu'à la pièce.
  // arrive() : appelé quand la page la plus proche change (doigt ou go()).
  let arriveTimer = null, navTarget = null, silentNav = false;
  function go(room, opts = {}) {
    if (!ROOM_ORDER.includes(room)) return;
    navTarget = room; silentNav = !!opts.silent;
    if (room === current) navTarget = null;
    snapTo(room, true);
  }
  function arrive(room) {
    current = room; shownRoom = room;
    if (!introRunning) stopTalking();
    renderItems(room, true);
    updateNav();
    // Une vibration à l'arrivée, pas pour les pièces traversées en chemin
    if (!navTarget || navTarget === room) { if (!silentNav) SFHaptics.tap(); navTarget = null; silentNav = false; }
    try { room === 'hall' ? sessionStorage.removeItem('sf_maison_room') : sessionStorage.setItem('sf_maison_room', room); } catch (e) {}
    // L'Archiviste ne parle qu'une fois le défilement posé sur la pièce
    clearTimeout(arriveTimer);
    arriveTimer = setTimeout(() => { if (current === room && !navTarget && !scrolling) greet(room); }, 220);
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
        const st = seasonTxt();
        const pool = st ? (kids() ? st.kids.hallBack : st.hallBack) : t.say.hallBack;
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
    if (current !== 'hall' && replay) { go('hall', { silent: true }); setTimeout(() => startIntro(false), 900); return; }
    const t = T();
    const finish = () => {
      introRunning = false;
      ['sf_demo_shown', 'sf_tuto_shown', 'sf_maison_intro'].forEach(k => localStorage.setItem(k, '1'));
    };
    root.querySelector('.m-nav').classList.add('pulse');
    say(t.intro, [
      { label: fill(t.introStart, { story: starterTitle() }), primary: true, action: () => { finish(); goPage(starterUrl()); } },
      { label: t.introVisit, action: () => {
        finish(); hideNarrator();
        setTimeout(() => root.querySelector('.m-nav').classList.remove('pulse'), 6000);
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
    const startRoom = back && ROOM_ORDER.includes(back) && !firstTime && !needLang ? back : 'hall';
    // Position de départ sans animation (le WebView calcule la largeur tard : on réessaie)
    busy = true; current = startRoom; shownRoom = startRoom; updateNav();
    const place = (n = 0) => {
      if (!track.clientWidth && n < 30) { requestAnimationFrame(() => place(n + 1)); return; }
      snapTo(startRoom, false); layout();
      requestAnimationFrame(() => { busy = false; });
    };
    place();
    hintGone = !!localStorage.getItem('sf_maison_looked');
    root.querySelector('.m-look-hint').classList.toggle('gone', hintGone);
    if (startRoom !== 'hall') { afterIntro(); return; }   // retour d'une page : pas de discours
    setTimeout(() => {
      if (needLang) pickLanguage(() => firstTime ? startIntro() : (introRunning = false, greet('hall'), afterIntro()));
      else if (firstTime) startIntro();
      else { seasonAnnounce().then(spoke => { if (!spoke) greet('hall'); afterIntro(); }); }
    }, 650);
  }

  return { start, go, say, applyTexts, startIntro, get current() { return current; } };
})();
