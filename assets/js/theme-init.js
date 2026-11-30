/* The site has one dark theme. This runs before CSS to mark that scripts are on. */
(function () {
  document.documentElement.classList.add("js");
  try {
    localStorage.removeItem("gt-theme");
  } catch (error) {
    /* Storage can be blocked; nothing else depends on it. */
  }
})();
