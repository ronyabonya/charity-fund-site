// KF-024: visit counter without cookies (GoatCounter). Off while CODE is empty.
// To switch on: the fund creates a free account at goatcounter.com (e.g. code "karpinskyy"),
// writes it below and adds https://CODE.goatcounter.com to img-src in the CSP of every page.
(() => {
  const CODE = '';
  if (!CODE || location.hostname !== 'ronyabonya.github.io' || navigator.doNotTrack === '1') return;
  const img = new Image();
  img.src = `https://${CODE}.goatcounter.com/count?p=${encodeURIComponent(location.pathname)}&r=${encodeURIComponent(document.referrer)}&rnd=${Math.random().toString(36).slice(2)}`;
})();
