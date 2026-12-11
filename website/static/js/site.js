// Night/day button in the top bar (every page).
// Publications page: show/hide the Abstract and BibTeX panels, copy BibTeX.
(function () {
  "use strict";

  var root = document.documentElement;

  function isDark() {
    return root.getAttribute("data-theme") !== "light";
  }

  function syncThemeButtons() {
    var dark = isDark();
    var buttons = document.querySelectorAll("[data-theme-toggle]");
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute("aria-pressed", String(dark));
      buttons[i].title = dark ? "Switch to day mode" : "Switch to night mode";
    }
  }

  function setTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem("theme", theme); } catch (e) { /* private mode */ }
    syncThemeButtons();
  }

  syncThemeButtons();

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = document.execCommand("copy");
      document.body.removeChild(area);
      if (ok) { resolve(); } else { reject(); }
    });
  }

  document.addEventListener("click", function (event) {
    if (event.target.closest("[data-theme-toggle]")) {
      setTheme(isDark() ? "light" : "dark");
      return;
    }

    var toggle = event.target.closest("[data-toggle]");
    if (toggle) {
      var panel = document.getElementById(toggle.getAttribute("data-toggle"));
      if (panel) {
        panel.hidden = !panel.hidden;
        toggle.setAttribute("aria-expanded", String(!panel.hidden));
      }
      return;
    }

    var copy = event.target.closest("[data-copy]");
    if (copy) {
      var code = copy.parentElement.querySelector("code");
      if (!code) return;
      copyText(code.textContent).then(function () {
        copy.textContent = "Copied";
        setTimeout(function () { copy.textContent = "Copy"; }, 1500);
      });
    }
  });
})();
