(function () {
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var small = window.matchMedia("(max-width: 800px)").matches;

  function initReveals() {
    if (reduce || !("IntersectionObserver" in window)) return;
    var groups = document.querySelectorAll(".reveal");
    if (!groups.length) return;
    var observer;
    try {
      observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-in");
          observer.unobserve(entry.target);
        });
      }, { threshold: 0.16, rootMargin: "0px 0px -8% 0px" });
    } catch (error) {
      return;
    }

    Array.prototype.forEach.call(groups, function (el, index) {
      var rect = el.getBoundingClientRect();
      var seen = rect.top < window.innerHeight * 0.92 && rect.bottom > 0;
      if (seen) {
        el.classList.add("is-in");
        return;
      }
      el.style.transitionDelay = (index % 4) * 70 + "ms";
      el.classList.add("will-reveal");
      observer.observe(el);
    });
  }

  function initCounters() {
    /* Rolling counter: every digit of a figure such as "2500+" is a reel of 0-9
       that spins to its number when the figure scrolls into view. */
    var items = document.querySelectorAll("[data-count]");
    if (!items.length) return;
    /* The roll is short, runs once and only when scrolled to, so it plays even when
       the device asks for reduced motion (looping animations elsewhere still stop). */
    if (!("IntersectionObserver" in window)) return;

    Array.prototype.forEach.call(items, function (el) {
      var text = el.textContent.trim();
      el.setAttribute("aria-label", text);
      el.textContent = "";
      el.classList.add("roll");
      var index = 0;
      text.split("").forEach(function (ch) {
        if (/\d/.test(ch)) {
          var win = document.createElement("span");
          win.className = "roll__window";
          win.setAttribute("aria-hidden", "true");
          var reel = document.createElement("span");
          reel.className = "roll__reel";
          reel.setAttribute("data-digit", ch);
          reel.style.transitionDelay = (index * 90) + "ms";
          for (var n = 0; n <= 9; n += 1) {
            var d = document.createElement("span");
            d.textContent = String(n);
            reel.appendChild(d);
          }
          win.appendChild(reel);
          el.appendChild(win);
          index += 1;
        } else {
          var s = document.createElement("span");
          s.className = "roll__static";
          s.setAttribute("aria-hidden", "true");
          s.textContent = ch;
          el.appendChild(s);
        }
      });
    });

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        observer.unobserve(entry.target);
        Array.prototype.forEach.call(entry.target.querySelectorAll(".roll__reel"), function (reel) {
          reel.style.transform = "translateY(-" + (parseInt(reel.getAttribute("data-digit"), 10) * 10) + "%)";
        });
      });
    }, { threshold: 0.5 });
    Array.prototype.forEach.call(items, function (el) { observer.observe(el); });
  }

  function initParallax() {
    if (reduce || small) return;
    var nodes = Array.prototype.slice.call(document.querySelectorAll("[data-parallax] img"));
    if (!nodes.length) return;
    var running = true;
    var frame = 0;

    function update() {
      frame = 0;
      if (!running) return;
      nodes.forEach(function (img) {
        var parent = img.parentElement;
        if (!parent) return;
        var rect = parent.getBoundingClientRect();
        var view = window.innerHeight || 1;
        if (rect.bottom < 0 || rect.top > view) return;
        var progress = (rect.top + rect.height / 2 - view / 2) / view;
        var shift = Math.max(-24, Math.min(24, progress * -28));
        img.style.transform = "translate3d(0, " + shift + "px, 0)";
      });
    }

    function request() {
      if (!running || frame) return;
      frame = window.requestAnimationFrame(update);
    }

    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    document.addEventListener("visibilitychange", function () {
      running = !document.hidden;
      if (running) request();
    });
    request();
  }

  initReveals();
  initParallax();
  initCounters();
})();
