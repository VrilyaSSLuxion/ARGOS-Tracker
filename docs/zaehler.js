// Eigener Besucherzähler: ohne Cookies, ohne fremden Anbieter, ohne Konto.
// Pro Browser und Tag wird ein Besuch gezählt (Abruf einer 1x1-Pixel-Datei im GitHub-Release „zaehler“).
// Einbinden: <script src="zaehler.js" data-seite="argos-info"></script>
(function () {
  var seite = document.currentScript.dataset.seite, key = "argos_besuch_" + seite;
  var heute = new Date().toISOString().slice(0, 10);
  if (!/\.github\.io$/.test(location.hostname)) return;          // Vorschau am PC nicht mitzählen
  if (navigator.webdriver) return;
  try { if (localStorage.getItem(key) === heute) return; } catch (e) {}
  fetch("https://github.com/VrilyaSSLuxion/ARGOS-Tracker/releases/download/zaehler/" + seite + ".gif?t=" + Date.now(),
    { mode: "no-cors", cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer" })
    .then(function () { try { localStorage.setItem(key, heute); } catch (e) {} })
    .catch(function () {});
})();
