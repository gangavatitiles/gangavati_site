/* The site has one dark theme. This runs before CSS to mark that scripts are on. */
(function () {
  document.documentElement.classList.add("js");
  /* Top loading bar until the page has finished; never leave it up for good. */
  var root = document.documentElement;
  function done() { root.classList.remove("is-page-loading"); }
  root.classList.add("is-page-loading");
  window.addEventListener("load", done);
  window.setTimeout(done, 10000);
  try {
    localStorage.removeItem("gt-theme");
  } catch (error) {
    /* Storage can be blocked; nothing else depends on it. */
  }
})();
