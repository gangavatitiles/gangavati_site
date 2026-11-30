(function () {
  var menuButton = document.querySelector("[data-menu-toggle]");
  var menu = document.querySelector("[data-mobile-menu]");
  var hero = document.querySelector("[data-hero]");

  function focusable(container) {
    return Array.prototype.slice.call(
      container.querySelectorAll('a[href], button:not([disabled]), input, select, textarea, [tabindex]:not([tabindex="-1"])')
    ).filter(function (el) {
      return !el.hasAttribute("disabled") && el.getAttribute("aria-hidden") !== "true";
    });
  }

  function initHeader() {
    /* Frost the glass header once the page has scrolled a little. */
    var header = document.querySelector(".site-header");
    if (!header) return;
    var ticking = false;
    function update() {
      header.classList.toggle("is-scrolled", window.scrollY > 24);
      ticking = false;
    }
    window.addEventListener("scroll", function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    }, { passive: true });
    update();
  }

  function initToTop() {
    /* Round back-to-top button: appears after scrolling down a screen. */
    var button = document.querySelector("[data-to-top]");
    if (!button) return;
    function update() {
      button.classList.toggle("is-visible", window.scrollY > 600);
    }
    window.addEventListener("scroll", update, { passive: true });
    button.addEventListener("click", function (event) {
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    update();
  }

  function initMenu() {
    if (!menuButton || !menu) return;
    var lastFocus = null;

    function closeMenu() {
      menu.classList.remove("is-open");
      menuButton.setAttribute("aria-expanded", "false");
      menuButton.setAttribute("aria-label", "Open menu");
      document.body.classList.remove("is-locked");
      if (lastFocus) lastFocus.focus();
    }

    function openMenu() {
      lastFocus = document.activeElement;
      menu.classList.add("is-open");
      menuButton.setAttribute("aria-expanded", "true");
      menuButton.setAttribute("aria-label", "Close menu");
      document.body.classList.add("is-locked");
      var items = focusable(menu);
      if (items[0]) items[0].focus();
    }

    menuButton.addEventListener("click", function () {
      if (menu.classList.contains("is-open")) closeMenu();
      else openMenu();
    });

    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu();
    });

    document.addEventListener("keydown", function (event) {
      if (!menu.classList.contains("is-open")) return;
      if (event.key === "Escape") {
        event.preventDefault();
        closeMenu();
        return;
      }
      if (event.key !== "Tab") return;
      var items = focusable(menu);
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });
  }

  function initHero() {
    if (!hero) return;
    var slides = Array.prototype.slice.call(hero.querySelectorAll(".hero__slide"));
    var dots = Array.prototype.slice.call(hero.querySelectorAll(".hero__dot"));
    var prev = hero.querySelector("[data-hero-prev]");
    var next = hero.querySelector("[data-hero-next]");
    var play = hero.querySelector("[data-hero-play]");
    /* The owner wants the slideshow to play for everyone, so it no longer waits on the
       device's reduced-motion setting. It still pauses while a control has keyboard focus. */
    var reduce = false;
    var index = Math.max(0, slides.findIndex(function (slide) { return slide.classList.contains("is-active"); }));
    var userPaused = reduce;
    var hoverPaused = false;
    var focusPaused = false;
    var hiddenPaused = false;
    var timer = null;

    function setPausedClass() {
      var paused = userPaused || reduce;
      hero.classList.toggle("is-paused", paused);
      if (play) {
        play.setAttribute("aria-label", paused ? "Play automatic slides" : "Pause automatic slides");
        play.setAttribute("aria-pressed", paused ? "true" : "false");
      }
    }

    function shouldRun() {
      return !userPaused && !hoverPaused && !focusPaused && !hiddenPaused && !reduce && !document.hidden;
    }

    function stop() {
      if (timer) window.clearInterval(timer);
      timer = null;
    }

    function start() {
      stop();
      if (!shouldRun()) return;
      timer = window.setInterval(function () { show(index + 1); }, 6000);
    }

    function show(nextIndex) {
      index = (nextIndex + slides.length) % slides.length;
      slides.forEach(function (slide, i) {
        var active = i === index;
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", active ? "false" : "true");
        try { slide.inert = !active; } catch (error) { /* inert is optional */ }
      });
      dots.forEach(function (dot, i) {
        dot.setAttribute("aria-selected", i === index ? "true" : "false");
      });
    }

    function userMove(delta) {
      /* Jump to a slide, then carry on playing from there. */
      show(index + delta);
      start();
    }

    if (prev) prev.addEventListener("click", function () { userMove(-1); });
    if (next) next.addEventListener("click", function () { userMove(1); });
    dots.forEach(function (dot, i) {
      dot.addEventListener("click", function () {
        show(i);
        start();
      });
    });
    if (play) {
      play.addEventListener("click", function () {
        if (reduce) return;
        userPaused = !userPaused;
        setPausedClass();
        start();
      });
    }

    hero.addEventListener("focusin", function () {
      focusPaused = true;
      stop();
    });
    hero.addEventListener("focusout", function (event) {
      if (!hero.contains(event.relatedTarget)) {
        focusPaused = false;
        start();
      }
    });
    hero.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        userMove(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        userMove(1);
      }
    });
    document.addEventListener("visibilitychange", function () {
      hiddenPaused = document.hidden;
      if (document.hidden) stop();
      else start();
    });

    show(index);
    setPausedClass();
    start();
  }

  function initForm() {
    var form = document.querySelector("[data-enquiry-form]");
    if (!form || !window.GT) return;
    var status = document.querySelector("[data-form-status]");
    var note = document.querySelector("[data-form-note]");
    var endpoint = (window.GT.formEndpoint || "").trim();
    var submit = form.querySelector("[type='submit']");


    function fieldError(input, message) {
      var slot = document.getElementById(input.getAttribute("aria-describedby"));
      input.setAttribute("aria-invalid", message ? "true" : "false");
      if (slot) slot.textContent = message || "";
    }

    function validate() {
      var valid = true;
      Array.prototype.forEach.call(form.elements, function (input) {
        if (!input.name || input.type === "submit") return;
        var message = "";
        var value = (input.value || "").trim();
        if (input.required && !value) message = "This field is required.";
        else if (input.type === "email" && value && !input.checkValidity()) message = "Enter a valid email address.";
        else if (input.name === "phone") {
          var digits = value.replace(/\D/g, "");
          if (digits.length < 8) message = "Enter a phone number we can call.";
        } else if (input.name === "message" && value.length < 10) message = "Please add a few more words.";
        else if (input.name === "name" && value && value.length < 2) message = "Please enter your name.";
        if (message) valid = false;
        fieldError(input, message);
      });
      return valid;
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      if (status) status.hidden = true;
      if (!validate()) {
        var first = form.querySelector("[aria-invalid='true']");
        if (first) first.focus();
        return;
      }

      var data = new FormData(form);
      var payload = {
        name: data.get("name"),
        phone: data.get("phone"),
        email: data.get("email") || "",
        interest: data.get("interest"),
        message: data.get("message")
      };

      if (!endpoint) {
        showOfflineResult(payload);
        return;
      }

      if (submit) {
        submit.setAttribute("aria-busy", "true");
        submit.disabled = true;
        submit.dataset.label = submit.textContent;
        submit.textContent = "Sending";
      }

      fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json" },
        body: JSON.stringify({
          _subject: "Website enquiry from " + payload.name,
          _template: "table",
          _captcha: "false",
          _honey: data.get("_honey") || "",
          Name: payload.name,
          Phone: payload.phone,
          Email: payload.email,
          Interest: payload.interest,
          Message: payload.message
        })
      }).then(function (response) {
        if (!response.ok) throw new Error("Request failed");
        return response.json().catch(function () { return {}; });
      }).then(function (result) {
        if (result && String(result.success) === "false") throw new Error("Request refused");
        if (status) {
          status.hidden = false;
          status.innerHTML = "<h2>Enquiry sent</h2><p>Thank you, " + escapeHtml(payload.name) +
            ". Your enquiry has been emailed to the showroom and we will call you back.</p>";
          status.scrollIntoView({ block: "center" });
        }
        form.reset();
      }).catch(function () {
        showOfflineResult(payload, true);
      }).finally(function () {
        if (submit) {
          submit.removeAttribute("aria-busy");
          submit.disabled = false;
          submit.textContent = submit.dataset.label || "Send enquiry";
        }
      });
    });

    function escapeHtml(text) {
      return String(text).replace(/[&<>"']/g, function (ch) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
      });
    }

    function showOfflineResult(payload, failed) {
      if (!status) return;
      var lines = [
        "Hello Gangavati Tiles, I would like to enquire.",
        "Name: " + payload.name,
        "Phone: " + payload.phone,
        payload.email ? "Email: " + payload.email : "",
        "Interest: " + payload.interest,
        "Message: " + payload.message
      ].filter(Boolean).join("\n");
      var whatsapp = (window.GT.whatsapp || "").replace(/\D/g, "");
      var email = (window.GT.email || "").trim();
      var buttons = "";
      if (email) {
        /* Opens the visitor's own email app with one recipient: the showroom address in config.js. */
        buttons += '<a class="btn btn--primary" href="mailto:' + email +
          "?subject=" + encodeURIComponent("Enquiry from " + payload.name) +
          "&body=" + encodeURIComponent(lines) + '">Send by email</a>';
      }
      if (whatsapp) {
        buttons += '<a class="btn ' + (email ? "btn--line" : "btn--primary") + '" href="https://wa.me/' + whatsapp +
          "?text=" + encodeURIComponent(lines) + '" target="_blank" rel="noopener">Send on WhatsApp</a>';
      }
      status.hidden = false;
      status.innerHTML =
        (failed ? "<h2>We could not send it automatically</h2>" : "<h2>Your enquiry is ready</h2>") +
        "<p>" + (failed ? "Please send it one of these ways instead." : "Choose how to send it. Nothing has been sent yet.") +
        (email ? " Email goes to " + email + "." : "") + "</p>" +
        '<div class="form-actions">' + buttons + "</div>" +
        '<p><a href="tel:' + window.GT.phoneTel + '">Or call ' + window.GT.phoneDisplay + "</a></p>";
      var action = status.querySelector("a");
      if (action) action.focus();
    }
  }

  function initSocial() {
    /* Footer icons point at the profile addresses in config.js (GT.social). */
    var links = document.querySelectorAll("[data-social]");
    var social = (window.GT && window.GT.social) || {};
    Array.prototype.forEach.call(links, function (link) {
      var url = social[link.getAttribute("data-social")];
      if (url) {
        link.href = url;
      } else {
        link.removeAttribute("target");
        link.addEventListener("click", function (event) { event.preventDefault(); });
      }
    });
  }

  initHeader();
  initToTop();
  initMenu();
  initHero();
  initForm();
  initSocial();
})();
