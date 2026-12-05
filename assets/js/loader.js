/* Loading indicators: a skeleton for every picture that is still downloading, and the
   gold bar at the top while the next page is on its way. The first page load of the
   bar is started in theme-init.js. */
(function () {
  var root = document.documentElement;

  function settle(img) {
    if (!img.classList.contains("is-img-loading")) return;
    img.classList.remove("is-img-loading");
    /* The hero and the floating tiles run their own animations; leave those alone. */
    if (!img.closest(".hero__slide, .page-hero__art")) img.classList.add("is-img-in");
  }

  function watch(img) {
    if (img.complete) {
      img.classList.remove("is-img-loading");
      return;
    }
    img.classList.remove("is-img-in");
    img.classList.add("is-img-loading");
  }

  /* load and error do not bubble, so listen during capture. */
  document.addEventListener("load", function (event) {
    if (event.target.tagName === "IMG") settle(event.target);
  }, true);
  document.addEventListener("error", function (event) {
    if (event.target.tagName === "IMG") event.target.classList.remove("is-img-loading");
  }, true);
  document.addEventListener("animationend", function (event) {
    if (event.animationName === "img-in") event.target.classList.remove("is-img-in");
  });

  Array.prototype.forEach.call(document.images, function (img) {
    if (!img.closest(".site-header, footer")) watch(img);
  });

  /* The lightbox reuses one <img>, so show the skeleton each time its picture changes. */
  var viewer = document.querySelector("[data-lightbox-image]");
  if (viewer && "MutationObserver" in window) {
    new MutationObserver(function () { watch(viewer); })
      .observe(viewer, { attributes: true, attributeFilter: ["src"] });
  }

  document.addEventListener("click", function (event) {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    var link = event.target.closest("a[href]");
    if (!link || link.target === "_blank" || link.hasAttribute("download")) return;
    if (link.origin !== window.location.origin || /\.pdf$/i.test(link.pathname)) return;
    if (link.pathname === window.location.pathname && link.search === window.location.search) return;
    root.classList.add("is-page-loading");
  });

  /* Coming back with the browser's Back button restores the page as it was left. */
  window.addEventListener("pageshow", function (event) {
    if (event.persisted) root.classList.remove("is-page-loading");
  });
})();
