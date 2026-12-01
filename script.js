(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  var header = document.querySelector(".site-header");
  var year = document.getElementById("year");

  if (year) {
    year.textContent = String(new Date().getFullYear());
  }

  function setMenu(open) {
    if (!toggle || !nav) return;
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) setMenu(false);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key !== "Escape" || !nav.classList.contains("is-open")) return;
      setMenu(false);
      toggle.focus();
    });

    document.addEventListener("click", function (event) {
      if (!header || header.contains(event.target)) return;
      setMenu(false);
    });
  }

  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 4);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  var filters = document.querySelectorAll(".filters [data-filter]");
  var groups = document.querySelectorAll(".position-group");
  var status = document.getElementById("squad-status");

  filters.forEach(function (button) {
    button.addEventListener("click", function () {
      var value = button.getAttribute("data-filter");
      filters.forEach(function (other) {
        other.setAttribute("aria-pressed", other === button ? "true" : "false");
      });
      groups.forEach(function (group) {
        var show = value === "all" || group.getAttribute("data-position") === value;
        group.hidden = !show;
      });
      if (status) {
        status.textContent = value === "all"
          ? "Showing the full squad."
          : "Showing " + button.textContent.trim().toLowerCase() + ".";
      }
    });
  });

  var links = Array.prototype.slice.call(document.querySelectorAll('#site-nav a[href^="#"]'));
  var sections = links.map(function (link) {
    return document.querySelector(link.getAttribute("href"));
  }).filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (link) {
          link.removeAttribute("aria-current");
        });
        var current = document.querySelector('#site-nav a[href="#' + entry.target.id + '"]');
        if (current) current.setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-40% 0px -50% 0px", threshold: 0.01 });

    sections.forEach(function (section) {
      observer.observe(section);
    });
  }
})();
