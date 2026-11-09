/* ══════════════════════════════════════════════════════════════
   Orientation de l'écran (app Android) — 2026-11-09
   Téléphones : toujours en portrait (verrouillé côté natif, MainActivity).
   Tablettes (plus petit côté ≥ 600 dp) : portrait partout, SAUF pendant la lecture
   (game.html) où l'on peut tourner l'écran → livre ouvert en double page (livre.css).
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';
  const cap = window.Capacitor;
  if (!cap || !cap.isNativePlatform || !cap.isNativePlatform()) return;
  const so = cap.Plugins && cap.Plugins.ScreenOrientation;
  if (!so) return;
  const tablet = Math.min(screen.width, screen.height) >= 600;
  if (!tablet) return;                       // le natif s'en charge déjà
  const reading = /\/game\.html$/.test(location.pathname);
  try {
    const p = reading ? so.unlock() : so.lock({ orientation: 'portrait' });
    if (p && p.catch) p.catch(() => {});
  } catch (e) { /* plugin absent : on garde le portrait */ }
})();
