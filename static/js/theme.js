(function () {
  "use strict";

  const STORAGE_KEY = "aslStudioTheme";
  const root = document.documentElement;

  function normalizeTheme(theme) {
    return theme === "light" ? "light" : "dark";
  }

  function getTheme() {
    return normalizeTheme(root.getAttribute("data-theme"));
  }

  function updateToggleButton() {
    const button = document.getElementById("globalThemeToggle");
    if (!button) return;

    const theme = getTheme();
    if (theme === "dark") {
      button.textContent = "☀ Light mode";
      button.setAttribute("aria-label", "Switch to light mode");
      button.title = "Switch to light mode";
    } else {
      button.textContent = "☾ Dark mode";
      button.setAttribute("aria-label", "Switch to dark mode");
      button.title = "Switch to dark mode";
    }
  }

  function setTheme(theme) {
    const selected = normalizeTheme(theme);
    root.setAttribute("data-theme", selected);

    try {
      localStorage.setItem(STORAGE_KEY, selected);
    } catch (error) {
      // Theme still changes for the current page if storage is unavailable.
    }

    updateToggleButton();
    document.dispatchEvent(new CustomEvent("asl-theme-changed", {
      detail: { theme: selected }
    }));
    return selected;
  }

  function toggleTheme() {
    return setTheme(getTheme() === "dark" ? "light" : "dark");
  }

  window.ASLTheme = {
    get: getTheme,
    set: setTheme,
    toggle: toggleTheme
  };

  document.addEventListener("DOMContentLoaded", function () {
    // Re-apply the stored selection in case the page was opened directly.
    let savedTheme = "dark";
    try {
      savedTheme = localStorage.getItem(STORAGE_KEY) || "dark";
    } catch (error) {
      // Keep the default theme if local storage is unavailable.
    }
    root.setAttribute("data-theme", normalizeTheme(savedTheme));
    updateToggleButton();

    const button = document.getElementById("globalThemeToggle");
    if (button) {
      button.addEventListener("click", toggleTheme);
    }

    const themeSelect = document.getElementById("themeModeSelect");
    if (themeSelect) {
      themeSelect.value = getTheme();
      themeSelect.addEventListener("change", function () {
        setTheme(themeSelect.value);
      });
    }
  });
})();
