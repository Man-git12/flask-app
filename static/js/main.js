(function () {
  var bar = document.querySelector(".scroll-progress i");
  var chips = document.querySelectorAll(".float-chip");

  function onScroll() {
    var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    var p = window.scrollY / max;
    if (bar) bar.style.width = p * 100 + "%";
    chips.forEach(function (el, i) {
      var dir = i % 2 === 0 ? 1 : -1;
      el.style.transform =
        "translateY(" + Math.sin(p * 12 + i) * 18 + "px) translateX(" + p * dir * 80 + "px) rotate(" + p * dir * 40 + "deg)";
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  if (!CSS.supports("animation-timeline", "view()")) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.style.opacity = "1";
            e.target.style.transform = "none";
          }
        });
      },
      { threshold: 0.12 }
    );
    document.querySelectorAll(".reveal").forEach(function (el) {
      io.observe(el);
    });
  }

  document.querySelectorAll("[data-count]").forEach(function (el) {
    var target = parseInt(el.getAttribute("data-count"), 10);
    var start = target > 100 ? target - 30 : 0;
    var current = start;
    var step = Math.max(1, Math.round((target - start) / 40));
    var timer = setInterval(function () {
      current += step;
      if (current >= target) {
        current = target;
        clearInterval(timer);
      }
      el.textContent = String(current);
    }, 40);
  });

  var toggle = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      nav.classList.toggle("open");
    });
    nav.querySelectorAll(".links a").forEach(function (a) {
      a.addEventListener("click", function () {
        nav.classList.remove("open");
      });
    });
  }

  var lb = document.getElementById("lightbox");
  if (lb) {
    var img = lb.querySelector("img");
    var title = lb.querySelector("h3");
    var desc = lb.querySelector("p");
    document.querySelectorAll(".g-card").forEach(function (card) {
      card.addEventListener("click", function () {
        img.src = card.getAttribute("data-full");
        img.alt = card.getAttribute("data-title") || "";
        title.textContent = card.getAttribute("data-title") || "";
        desc.textContent = card.getAttribute("data-desc") || "";
        lb.hidden = false;
      });
    });
    lb.querySelector(".lb-close").addEventListener("click", function () {
      lb.hidden = true;
      img.src = "";
    });
    lb.addEventListener("click", function (e) {
      if (e.target === lb) {
        lb.hidden = true;
        img.src = "";
      }
    });
  }

  var form = document.getElementById("enquiry-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var status = form.querySelector(".form-status");
      var data = {};
      new FormData(form).forEach(function (v, k) {
        data[k] = v;
      });
      status.textContent = "Sending…";
      fetch("/api/enquiry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      })
        .then(function (r) {
          return r.json().then(function (j) {
            return { ok: r.ok, j: j };
          });
        })
        .then(function (res) {
          status.textContent = res.j.message || res.j.error || "Done.";
          if (res.ok) form.reset();
        })
        .catch(function () {
          status.textContent = "Could not send. Please call 98489 06224.";
        });
    });
  }
})();
