/* Appliqué avant l'affichage pour éviter le flash de thème. Mode clair par défaut (§9). */
(function () {
  try {
    var t = localStorage.getItem("theme");
    if (t === "dark" || t === "light") document.documentElement.setAttribute("data-theme", t);
  } catch (e) {}
  document.documentElement.classList.remove("no-js");
})();
