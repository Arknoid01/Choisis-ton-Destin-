/* ══════════════════════════════════════════════════════════════
   SFShared — utilitaires partagés Fableris
   Starter stories, compteur de fins, esc, SHA-256, packs bibliothèque
   ══════════════════════════════════════════════════════════════ */

window.SFShared = (function () {
  const LANGS = ['fr', 'en', 'es'];
  const STATS_KEY = 'sf_player_stats';
  const LEGACY_FINISH_KEY = 'sf_stories_finished';
  const PACK_EXPANDED_KEY = 'sf_pack_expanded';

  const STARTER_STORIES = {
    default: {
      fr: 'stories/fr/lumiere_peur_du_noir.json',
      en: 'stories/en/lumiere_peur_du_noir_en.json',
      es: 'stories/es/lumiere_peur_du_noir_es.json'
    },
    kids: {
      fr: 'stories/fr/aikito_v2.json',
      en: 'stories/en/aikito_v2_en.json',
      es: 'stories/es/aikito_v2_es.json'
    }
  };

  const STARTER_TITLES = {
    default: {
      fr: 'La Lumière qui a Peur du Noir',
      en: 'The Light Afraid of the Dark',
      es: 'La Luz que Teme a la Oscuridad'
    },
    kids: {
      fr: 'Le Temps Perdu avec Aikito',
      en: 'Lost Time with Aikito',
      es: 'El Tiempo Perdido con Aikito'
    }
  };

  function lsGet(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  function lsSet(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }

  function readStats() {
    try {
      const s = JSON.parse(lsGet(STATS_KEY) || '{}');
      return s && typeof s === 'object' ? s : {};
    } catch (e) {
      return {};
    }
  }

  function writeStats(stats) {
    lsSet(STATS_KEY, JSON.stringify(stats));
  }

  /** Migre l'ancien compteur sf_stories_finished vers sf_player_stats.storiesFinished */
  function migrateStoriesFinishedCount() {
    const stats = readStats();
    const legacy = parseInt(lsGet(LEGACY_FINISH_KEY) || '0', 10) || 0;
    const current = parseInt(stats.storiesFinished || '0', 10) || 0;
    const merged = Math.max(current, legacy);
    if (merged !== current) {
      stats.storiesFinished = merged;
      writeStats(stats);
    }
    if (merged !== legacy) {
      lsSet(LEGACY_FINISH_KEY, String(merged));
    }
  }

  function getStoriesFinishedCount() {
    migrateStoriesFinishedCount();
    const stats = readStats();
    return parseInt(stats.storiesFinished || '0', 10) || 0;
  }

  function getEndingsFoundCount() {
    migrateStoriesFinishedCount();
    const stats = readStats();
    return parseInt(stats.endingsFound || '0', 10) || 0;
  }

  /** Sauvegardes locales indiquant qu'une fin a été atteinte (secours si stats absentes) */
  function hasEndingReachedInSaves() {
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (!key || !key.startsWith('sf_save_')) continue;
        const raw = localStorage.getItem(key);
        if (!raw) continue;
        const data = JSON.parse(raw);
        if (data && (data.reachedEnd === true || data.atEnd === true)) return true;
      }
    } catch (e) {}
    return false;
  }

  function hasCompletedStoryOrEnding() {
    if (getStoriesFinishedCount() > 0) return true;
    if (getEndingsFoundCount() > 0) return true;
    const legacy = parseInt(lsGet(LEGACY_FINISH_KEY) || '0', 10) || 0;
    if (legacy > 0) return true;
    return hasEndingReachedInSaves();
  }

  /** À appeler après trackStats('story_finish') — retourne le total unifié */
  function syncStoriesFinishedCount() {
    migrateStoriesFinishedCount();
    return getStoriesFinishedCount();
  }

  function isKidsMode() {
    try {
      const opts = JSON.parse(lsGet('sf_options') || '{}') || {};
      return opts.kids === true || opts.kids === 'true';
    } catch (e) {
      return false;
    }
  }

  function currentLang() {
    const lang = lsGet('sf_lang');
    return LANGS.includes(lang) ? lang : 'fr';
  }

  const FREE_PACKS = ['free', 'kids'];

  function getUnlockedPacks() {
    try {
      const v = JSON.parse(lsGet('sf_unlocked_packs') || 'null');
      if (Array.isArray(v)) return v;
    } catch (e) {}
    return FREE_PACKS.slice();
  }

  /** Pack accessible (gratuit, acheté, code créateur ou accès all/creator). */
  function isPackUnlocked(packId) {
    if (!packId || FREE_PACKS.includes(packId)) return true;
    const unlocked = getUnlockedPacks();
    if (unlocked.includes(packId)) return true;
    if (unlocked.includes('creator') || unlocked.includes('all')) return true;
    if (window.SFBilling && typeof SFBilling.isUnlocked === 'function') {
      return SFBilling.isUnlocked(packId);
    }
    return false;
  }

  function getStarterFile(lang) {
    const code = LANGS.includes(lang) ? lang : currentLang();
    const bucket = isKidsMode() ? STARTER_STORIES.kids : STARTER_STORIES.default;
    return bucket[code] || bucket.fr;
  }

  function getStarterTitle(lang) {
    const code = LANGS.includes(lang) ? lang : currentLang();
    const bucket = isKidsMode() ? STARTER_TITLES.kids : STARTER_TITLES.default;
    return bucket[code] || bucket.fr;
  }

  function getStarterGameUrl(lang) {
    return 'game.html?story=' + encodeURIComponent(getStarterFile(lang));
  }

  function shouldShowStarterHint() {
    return !hasCompletedStoryOrEnding();
  }

  /** Packs ouverts par défaut au premier passage bibliothèque (DLC restent visibles repliés) */
  function getDefaultExpandedPackIds() {
    return isKidsMode() ? ['free', 'kids'] : ['free'];
  }

  function ensureDefaultExpandedPacks() {
    if (lsGet(PACK_EXPANDED_KEY) !== null) return;
    lsSet(PACK_EXPANDED_KEY, JSON.stringify(getDefaultExpandedPackIds()));
  }

  function esc(s) {
    return String(s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function sha256(ascii) {
    function rightRotate(value, amount) { return (value >>> amount) | (value << (32 - amount)); }
    const mathPow = Math.pow;
    const maxWord = mathPow(2, 32);
    let result = '';
    const words = [];
    const asciiBitLength = ascii.length * 8;
    let hash = [];
    const k = [];
    let primeCounter = 0;
    const isComposite = {};
    for (let candidate = 2; primeCounter < 64; candidate++) {
      if (!isComposite[candidate]) {
        for (let i = 0; i < 313; i += candidate) isComposite[i] = candidate;
        hash[primeCounter] = (mathPow(candidate, .5) * maxWord) | 0;
        k[primeCounter++] = (mathPow(candidate, 1 / 3) * maxWord) | 0;
      }
    }
    ascii += '\x80';
    while (ascii.length % 64 - 56) ascii += '\x00';
    for (let i = 0; i < ascii.length; i++) {
      const j = ascii.charCodeAt(i);
      if (j >> 8) return '';
      words[i >> 2] |= j << ((3 - i) % 4) * 8;
    }
    words[words.length] = ((asciiBitLength / maxWord) | 0);
    words[words.length] = (asciiBitLength | 0);
    for (let j = 0; j < words.length;) {
      const w = words.slice(j, j += 16);
      const oldHash = hash.slice(0);
      for (let i = 0; i < 64; i++) {
        const w15 = w[i - 15], w2 = w[i - 2];
        const a = hash[0], e = hash[4];
        const temp1 = hash[7] + (rightRotate(e, 6) ^ rightRotate(e, 11) ^ rightRotate(e, 25))
          + ((e & hash[5]) ^ (~e & hash[6])) + k[i]
          + (w[i] = (i < 16) ? w[i] : (w[i - 16] + (rightRotate(w15, 7) ^ rightRotate(w15, 18) ^ (w15 >>> 3))
            + w[i - 7] + (rightRotate(w2, 17) ^ rightRotate(w2, 19) ^ (w2 >>> 10))) | 0);
        const temp2 = (rightRotate(a, 2) ^ rightRotate(a, 13) ^ rightRotate(a, 22))
          + ((a & hash[1]) ^ (a & hash[2]) ^ (hash[1] & hash[2]));
        hash = [(temp1 + temp2) | 0].concat(hash);
        hash[4] = (hash[4] + temp1) | 0;
        hash.length = 8;
      }
      hash = hash.map((x, i) => (x + oldHash[i]) | 0);
    }
    hash.forEach(x => {
      for (let j = 3; j + 1; j--) {
        const hex = ((x >> (j * 8)) & 255).toString(16);
        result += (hex.length === 1 ? '0' : '') + hex;
      }
    });
    return result;
  }

  /** Histoires terminées : liste persistée dans les stats + sauvegardes ayant atteint une fin (anciennes versions) */
  function getFinishedStories() {
    const done = {};
    try {
      (readStats().finishedStories || []).forEach(f => { done[f] = true; });
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (!key || !key.startsWith('sf_save_')) continue;
        const data = JSON.parse(localStorage.getItem(key) || 'null');
        if (data && data.storyFile && (data.reachedEnd === true || data.atEnd === true)) done[data.storyFile] = true;
      }
    } catch (e) {}
    return done;
  }

  const DELETE_BM_CONFIRM = {
    fr: 'Supprimer ce marque-page ? Ta progression sur cette histoire sera effacée.',
    en: 'Delete this bookmark? Your progress on this story will be erased.',
    es: '¿Eliminar este marcador? Tu progreso en esta historia se borrará.'
  };

  /** Supprime un marque-page et la sauvegarde associée (la fin déjà atteinte reste comptée comme terminée) */
  function deleteBookmark(file) {
    if (!file) return false;
    if (!window.confirm(DELETE_BM_CONFIRM[currentLang()] || DELETE_BM_CONFIRM.fr)) return false;
    try {
      const key = 'sf_save_' + String(file).replace(/[^a-z0-9]/gi, '_');
      const stats = readStats();
      if (getFinishedStories()[file]) {
        stats.finishedStories = stats.finishedStories || [];
        if (!stats.finishedStories.includes(file)) stats.finishedStories.push(file);
        writeStats(stats);
      }
      localStorage.removeItem(key);
      const list = JSON.parse(localStorage.getItem('sf_bookmarks') || '[]')
        .filter(b => b.storyFile !== file);
      localStorage.setItem('sf_bookmarks', JSON.stringify(list));
      return true;
    } catch (e) { return false; }
  }

  function isStoryFinished(file) {
    return !!(file && getFinishedStories()[file]);
  }

  migrateStoriesFinishedCount();

  const BACKUP_VERSION = 1;
  const BACKUP_KEYS = [
    'sf_player_stats', 'sf_stories_finished', 'sf_bookmarks', 'sf_player_name',
    'sf_options', 'sf_lang', 'sf_unlocked_packs', 'sf_pack_expanded', 'sf_game_file',
    'sf_lang_chosen', 'sf_demo_shown', 'sf_tuto_shown', 'sf_pin_setup_done',
    'sf_parent_pin', 'sf_game_immersive_hint_shown', 'sf_game_fab_hint_shown',
    'sf_rating_done', 'sf_rating_later', 'sf_rating_asks', 'sf_library_tip_dismissed', 'sf_library_view',
    'sf_used_codes', 'sf_code_unlocks', 'sf_author_name', 'sf_author_email', 'sf_library'
  ];
  const ONBOARDING_HINT_KEYS = [
    'sf_lang_chosen', 'sf_demo_shown', 'sf_tuto_shown', 'sf_pin_setup_done',
    'sf_game_immersive_hint_shown', 'sf_game_fab_hint_shown'
  ];
  const PROGRESS_RESET_KEYS = [
    'sf_player_stats', 'sf_stories_finished', 'sf_bookmarks'
  ];

  function listSaveKeys() {
    const keys = [];
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key?.startsWith('sf_save_')) keys.push(key);
      }
    } catch (e) {}
    return keys;
  }

  function collectBackupKeys() {
    const keys = {};
    BACKUP_KEYS.forEach(k => {
      const v = lsGet(k);
      if (v !== null) keys[k] = v;
    });
    listSaveKeys().forEach(k => {
      const v = lsGet(k);
      if (v !== null) keys[k] = v;
    });
    return keys;
  }

  function exportPlayerBackup() {
    return {
      app: 'fableris',
      version: BACKUP_VERSION,
      exportedAt: new Date().toISOString(),
      keys: collectBackupKeys()
    };
  }

  function downloadPlayerBackup() {
    const payload = exportPlayerBackup();
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'fableris-sauvegarde-' + new Date().toISOString().slice(0, 10) + '.json';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function clearPlayerBackupKeys() {
    BACKUP_KEYS.forEach(k => { try { localStorage.removeItem(k); } catch (e) {} });
    listSaveKeys().forEach(k => { try { localStorage.removeItem(k); } catch (e) {} });
  }

  function importPlayerBackup(raw, opts) {
    opts = opts || {};
    let payload = raw;
    if (typeof raw === 'string') {
      try { payload = JSON.parse(raw); } catch (e) { return { ok: false, error: 'parse' }; }
    }
    if (!payload || payload.app !== 'fableris' || !payload.keys || typeof payload.keys !== 'object') {
      return { ok: false, error: 'invalid' };
    }
    if (!opts.merge) clearPlayerBackupKeys();
    let count = 0;
    Object.entries(payload.keys).forEach(([k, v]) => {
      if (!k.startsWith('sf_') || typeof v !== 'string') return;
      lsSet(k, v);
      count++;
    });
    migrateStoriesFinishedCount();
    return { ok: true, count };
  }

  function clearPlayerProgress() {
    PROGRESS_RESET_KEYS.forEach(k => { try { localStorage.removeItem(k); } catch (e) {} });
    ONBOARDING_HINT_KEYS.forEach(k => { try { localStorage.removeItem(k); } catch (e) {} });
    listSaveKeys().forEach(k => { try { localStorage.removeItem(k); } catch (e) {} });
  }

  function resetGameHints() {
    ['sf_game_immersive_hint_shown', 'sf_game_fab_hint_shown'].forEach(k => {
      try { localStorage.removeItem(k); } catch (e) {}
    });
  }

  return {
    LANGS,
    STARTER_STORIES,
    STARTER_TITLES,
    esc,
    escHtml: esc,
    sha256,
    getStoriesFinishedCount,
    getFinishedStories,
    isStoryFinished,
    deleteBookmark,
    getEndingsFoundCount,
    hasCompletedStoryOrEnding,
    hasEndingReachedInSaves,
    syncStoriesFinishedCount,
    migrateStoriesFinishedCount,
    getStarterFile,
    getStarterTitle,
    getStarterGameUrl,
    shouldShowStarterHint,
    isKidsMode,
    currentLang,
    getUnlockedPacks,
    isPackUnlocked,
    getDefaultExpandedPackIds,
    ensureDefaultExpandedPacks,
    exportPlayerBackup,
    downloadPlayerBackup,
    importPlayerBackup,
    clearPlayerProgress,
    resetGameHints
  };
})();

// ── Bouton retour Android (plugin @capacitor/app) ─────────────
// Une page peut définir window.SFBackHandler() → true si elle a géré le retour
// (ex. : la Maison ramène au hall). Sinon : page précédente, ou quitter l'app.
(function () {
  const App = window.Capacitor?.Plugins?.App;
  if (!App || !App.addListener) return;
  App.addListener('backButton', ({ canGoBack }) => {
    try { if (typeof window.SFBackHandler === 'function' && window.SFBackHandler()) return; } catch (e) { console.error(e); }
    const onHome = /(^|\/)(index\.html)?$/.test(location.pathname);
    if (!onHome && canGoBack) window.history.back(); // window. : game.html a sa propre variable « history »
    else if (!onHome) location.href = 'index.html';
    else App.exitApp();
  });
})();

// ── Vibrations (Capacitor Haptics si présent, sinon navigator.vibrate) ──
window.SFHaptics = window.SFHaptics || (function () {
  // Capacitor Haptics si le plugin est là, sinon l'API vibrate du WebView.
  function plugin() { return window.Capacitor?.Plugins?.Haptics || null; }
  function enabled() {
    try { return (JSON.parse(localStorage.getItem('sf_options') || '{}').haptics) !== false; }
    catch (e) { return true; }
  }
  function vib(pattern) { try { if (navigator.vibrate) navigator.vibrate(pattern); } catch (e) {} }
  return {
    tap() { if (!enabled()) return; const h = plugin(); h ? h.impact({ style: 'LIGHT' }).catch(() => vib(10)) : vib(10); },
    door() { if (!enabled()) return; const h = plugin(); h ? h.impact({ style: 'MEDIUM' }).catch(() => vib([18, 40, 28])) : vib([18, 40, 28]); },
    portal() { if (!enabled()) return; vib([20, 60, 30, 60, 60]); },
    urgent() { if (!enabled()) return; vib([40, 50, 40, 50, 90]); }
  };
})();

// ── Registre de lecture (bibliothèque personnelle) ─────────────
// sf_library = { [fichier]: { name, startedAt, lastAt, sceneId, sceneTitle,
//                scenes, finished, endIds[], aside } }
// Mis à jour par game.html ; complété à la lecture par l'historique ancien
// (marque-pages, sauvegardes, histoires terminées, fins découvertes).
window.SFLibrary = (function () {
  const KEY = 'sf_library';
  function read() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function write(lib) { try { localStorage.setItem(KEY, JSON.stringify(lib)); } catch (e) {} }

  /** Met à jour l'entrée d'une histoire (crée si besoin). */
  function touch(file, patch) {
    if (!file) return null;
    const lib = read();
    const now = Date.now();
    const e = lib[file] || { startedAt: now, scenes: 0, endIds: [], aside: false, finished: false };
    if (patch.sceneId && patch.sceneId !== e.sceneId) e.scenes = (e.scenes || 0) + 1;
    if (patch.endId) {
      e.endIds = e.endIds || [];
      if (!e.endIds.includes(patch.endId)) e.endIds.push(patch.endId);
      e.finished = true;
      e.replaying = false;
    } else if (patch.sceneId && e.finished) {
      e.replaying = true;                       // relecture d'une histoire déjà terminée
    }
    ['name', 'sceneId', 'sceneTitle'].forEach(k => { if (patch[k] !== undefined) e[k] = patch[k]; });
    if (patch.restart) { e.scenes = 0; }
    if (!patch.keepAside) e.aside = false;     // relire une histoire la remet « en cours »
    e.lastAt = now;
    lib[file] = e;
    write(lib);
    return e;
  }

  function setAside(file, aside) {
    const lib = read();
    if (!lib[file]) lib[file] = { startedAt: Date.now(), lastAt: Date.now(), scenes: 0, endIds: [], finished: false };
    lib[file].aside = !!aside;
    write(lib);
  }

  function forget(file) {
    const lib = read(); delete lib[file]; write(lib);
    try {
      localStorage.removeItem('sf_save_' + String(file).replace(/[^a-z0-9]/gi, '_'));
      const bms = JSON.parse(localStorage.getItem('sf_bookmarks') || '[]').filter(b => b.storyFile !== file);
      localStorage.setItem('sf_bookmarks', JSON.stringify(bms));
    } catch (e) {}
  }

  /** Vue complète : registre + historique des anciennes versions. */
  function all() {
    const lib = read();
    const ensure = (file, seed) => (lib[file] = lib[file] || Object.assign({ startedAt: 0, lastAt: 0, scenes: 0, endIds: [], aside: false, finished: false }, seed));
    try {
      // Sauvegardes (auto ou marque-page)
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (!k || !k.startsWith('sf_save_')) continue;
        const d = JSON.parse(localStorage.getItem(k) || 'null');
        if (!d || !d.storyFile) continue;
        const e = ensure(d.storyFile, {});
        if (!e.name && d.storyName) e.name = d.storyName;
        if (!e.sceneTitle && d.sceneTitle) e.sceneTitle = d.sceneTitle;
        if ((d.savedAt || 0) > (e.lastAt || 0)) e.lastAt = d.savedAt;
        if (!e.startedAt) e.startedAt = d.savedAt || 0;
        if (!e.scenes && Array.isArray(d.history)) e.scenes = d.history.length + 1;
        if (d.reachedEnd) e.finished = true;
        e.hasSave = !d.reachedEnd;
      }
      JSON.parse(localStorage.getItem('sf_bookmarks') || '[]').forEach(b => {
        if (!b || !b.storyFile) return;
        const e = ensure(b.storyFile, {});
        if (!e.name && b.storyName) e.name = b.storyName;
        if (!b.reachedEnd) e.hasSave = true;
      });
      const st = JSON.parse(localStorage.getItem('sf_player_stats') || '{}');
      (st.finishedStories || []).forEach(f => { ensure(f, {}).finished = true; });
      (st.endingIds || []).forEach(k => {
        const i = String(k).lastIndexOf('#');
        if (i < 1) return;
        const f = k.slice(0, i), id = k.slice(i + 1);
        const e = ensure(f, {});
        e.finished = true;
        if (id && !(e.endIds || []).includes(id)) (e.endIds = e.endIds || []).push(id);
      });
    } catch (e) {}
    return Object.entries(lib).map(([file, e]) => Object.assign({ file }, e));
  }

  function counts() {
    const list = all();
    return {
      reading: list.filter(e => (!e.finished || e.replaying) && !e.aside).length,
      finished: list.filter(e => e.finished).length,
      aside: list.filter(e => e.aside).length,
      endings: list.reduce((n, e) => n + (e.endIds || []).length, 0)
    };
  }

  return { touch, setAside, forget, all, counts, read };
})();
