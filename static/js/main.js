/* ==========================================================================
   Portfolio – JavaScript natif (aucune dépendance)
   ========================================================================== */
(function () {
  "use strict";

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- En-tête : ombre au défilement ---------- */
  const header = $(".site-header");
  const backToTop = $(".back-to-top");
  const onScroll = () => {
    const y = window.scrollY;
    header && header.classList.toggle("scrolled", y > 10);
    backToTop && backToTop.classList.toggle("show", y > 600);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
  backToTop && backToTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" }));

  /* ---------- Menu burger (mobile) ---------- */
  const navToggle = $(".nav-toggle");
  const nav = $("#main-nav");
  if (navToggle && nav) {
    const setOpen = (open) => {
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
      nav.classList.toggle("open", open);
      document.body.classList.toggle("nav-open", open);
    };
    navToggle.addEventListener("click", () => setOpen(navToggle.getAttribute("aria-expanded") !== "true"));
    $$("a", nav).forEach((a) => a.addEventListener("click", () => setOpen(false)));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(false); });
    window.addEventListener("resize", () => { if (window.innerWidth > 1100) setOpen(false); });
  }

  /* ---------- Thème clair / sombre ---------- */
  $$(".theme-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const root = document.documentElement;
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) { /* stockage indisponible */ }
      btn.setAttribute("aria-pressed", String(next === "dark"));
    });
  });

  /* ---------- Apparition au défilement + barres de compétences ---------- */
  const revealEls = $$(".reveal, [data-animate]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("is-visible"));
  }

  /* ---------- Compteurs animés (chiffres clés) ---------- */
  const counters = $$("[data-count]");
  const animateCount = (el) => {
    const target = parseFloat(el.dataset.count);
    if (reduceMotion || isNaN(target)) { el.textContent = el.dataset.count; return; }
    const duration = 1600;
    const start = performance.now();
    const step = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(target * eased).toLocaleString("fr-FR");
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  if (counters.length && "IntersectionObserver" in window) {
    const co = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { animateCount(e.target); co.unobserve(e.target); } });
    }, { threshold: 0.6 });
    counters.forEach((c) => co.observe(c));
  }

  /* ---------- Texte « machine à écrire » (accueil) ---------- */
  const typed = $("[data-typed]");
  if (typed && !reduceMotion) {
    const words = typed.dataset.typed.split("|").map((w) => w.trim()).filter(Boolean);
    let wi = 0, ci = words[0].length, deleting = true;
    const tick = () => {
      const word = words[wi];
      typed.textContent = word.slice(0, ci);
      let delay = deleting ? 45 : 85;
      if (!deleting && ci === word.length) { delay = 2200; deleting = true; }
      else if (deleting && ci === 0) { deleting = false; wi = (wi + 1) % words.length; delay = 350; }
      ci += deleting ? -1 : 1;
      setTimeout(tick, delay);
    };
    setTimeout(tick, 2500);
  }

  /* ---------- Lightbox des galeries ---------- */
  const lightbox = $("#lightbox");
  if (lightbox) {
    const img = $("img", lightbox);
    const caption = $("figcaption", lightbox);
    const count = $(".lb-count", lightbox);
    let items = [], index = 0, lastFocus = null;

    const show = (i) => {
      index = (i + items.length) % items.length;
      const it = items[index];
      img.src = it.dataset.full;
      img.alt = it.dataset.caption || "";
      caption.textContent = it.dataset.caption || "";
      count.textContent = `${index + 1} / ${items.length}`;
      const multi = items.length > 1;
      $(".lb-prev", lightbox).hidden = !multi;
      $(".lb-next", lightbox).hidden = !multi;
    };
    const open = (group, i) => {
      items = $$(`[data-lightbox="${group}"]`);
      lastFocus = document.activeElement;
      show(i);
      lightbox.classList.add("open");
      lightbox.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      $(".lb-close", lightbox).focus();
    };
    const close = () => {
      lightbox.classList.remove("open");
      lightbox.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      img.src = "";
      lastFocus && lastFocus.focus();
    };
    document.addEventListener("click", (e) => {
      const trigger = e.target.closest("[data-lightbox]");
      if (!trigger) return;
      e.preventDefault();
      const group = trigger.dataset.lightbox;
      open(group, $$(`[data-lightbox="${group}"]`).indexOf(trigger));
    });
    $(".lb-close", lightbox).addEventListener("click", close);
    $(".lb-prev", lightbox).addEventListener("click", () => show(index - 1));
    $(".lb-next", lightbox).addEventListener("click", () => show(index + 1));
    lightbox.addEventListener("click", (e) => { if (e.target === lightbox) close(); });
    document.addEventListener("keydown", (e) => {
      if (!lightbox.classList.contains("open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
    });
    // Balayage tactile
    let touchX = null;
    lightbox.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
    lightbox.addEventListener("touchend", (e) => {
      if (touchX === null) return;
      const dx = e.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
      touchX = null;
    });
  }

  /* ---------- Filtres projets : envoi automatique ---------- */
  const filterForm = $("#project-filters");
  if (filterForm) {
    $$("select", filterForm).forEach((s) => s.addEventListener("change", () => filterForm.requestSubmit()));
    const search = $("input[name=q]", filterForm);
    let timer;
    search && search.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => { if (search.value.length === 0 || search.value.length >= 3) filterForm.requestSubmit(); }, 600);
    });
    // Conserver le curseur dans la recherche après rechargement
    if (search && new URLSearchParams(location.search).has("q")) {
      search.focus();
      search.setSelectionRange(search.value.length, search.value.length);
    }
  }

  /* ---------- Frise chronologique : filtres ---------- */
  const tlButtons = $$("[data-tl-filter]");
  if (tlButtons.length) {
    tlButtons.forEach((btn) => btn.addEventListener("click", () => {
      const f = btn.dataset.tlFilter;
      tlButtons.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      $$(".tl-item").forEach((item) => {
        item.classList.toggle("hidden", f !== "all" && item.dataset.kind !== f);
      });
    }));
  }

  /* ---------- Formulaire de contact ---------- */
  const form = $("#contact-form");
  if (form) {
    const MAX_SIZE = 5 * 1024 * 1024;
    const ALLOWED = ["pdf", "jpg", "jpeg", "png", "docx"];

    // Compteur de caractères
    const textarea = $("textarea", form);
    const counter = $(".char-count", form);
    if (textarea && counter) {
      const max = textarea.getAttribute("maxlength") || 5000;
      const upd = () => { counter.textContent = `${textarea.value.length} / ${max}`; };
      textarea.addEventListener("input", upd); upd();
    }

    // Zone de dépôt de fichier
    const drop = $(".file-drop", form);
    const fileInput = drop && $("input[type=file]", drop);
    const fileName = drop && $(".file-name", drop);
    const showFile = () => {
      const f = fileInput.files[0];
      drop.closest(".form-group").classList.remove("has-error");
      const err = $(".js-file-error", form); err && err.remove();
      if (!f) { fileName.textContent = fileName.dataset.default; return; }
      const ext = f.name.split(".").pop().toLowerCase();
      let msg = "";
      if (!ALLOWED.includes(ext)) msg = "Formats acceptés : PDF, JPG, PNG, DOCX.";
      else if (f.size > MAX_SIZE) msg = "La pièce jointe ne doit pas dépasser 5 Mo.";
      if (msg) {
        fileInput.value = "";
        fileName.textContent = fileName.dataset.default;
        drop.closest(".form-group").classList.add("has-error");
        drop.insertAdjacentHTML("afterend", `<p class="field-error js-file-error">${msg}</p>`);
      } else {
        fileName.textContent = `${f.name} (${(f.size / 1024 / 1024).toFixed(2)} Mo)`;
      }
    };
    if (drop && fileInput) {
      fileInput.addEventListener("change", showFile);
      ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("dragover"); }));
      ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("dragover"); }));
      drop.addEventListener("drop", (e) => {
        if (e.dataTransfer.files.length) { fileInput.files = e.dataTransfer.files; showFile(); }
      });
    }

    // Validation côté client (la validation serveur reste la référence)
    const validateField = (field) => {
      const group = field.closest(".form-group");
      if (!group) return true;
      const old = $(".js-error", group); old && old.remove();
      let msg = "";
      if (field.validity.valueMissing) msg = "Ce champ est obligatoire.";
      else if (field.validity.typeMismatch) msg = "Adresse e-mail invalide.";
      else if (field.validity.tooShort) msg = `${field.getAttribute("minlength")} caractères minimum.`;
      group.classList.toggle("has-error", !!msg);
      if (msg) group.insertAdjacentHTML("beforeend", `<p class="field-error js-error">${msg}</p>`);
      return !msg;
    };
    $$("input, textarea, select", form).forEach((f) => {
      if (f.type === "file" || f.closest(".hp-field")) return;
      f.addEventListener("blur", () => validateField(f));
    });
    form.addEventListener("submit", (e) => {
      const fields = $$("input[required], textarea[required], select[required]", form).filter((f) => !f.closest(".hp-field"));
      const ok = fields.map(validateField).every(Boolean);
      if (!ok) {
        e.preventDefault();
        const first = $(".has-error input, .has-error textarea, .has-error select", form);
        first && first.focus();
        return;
      }
      const btn = $("button[type=submit]", form);
      btn.classList.add("loading");
      btn.disabled = true;
    });
  }

  /* ---------- Messages flash : fermeture ---------- */
  $$(".message").forEach((m) => {
    const btn = $("button", m);
    btn && btn.addEventListener("click", () => m.remove());
    setTimeout(() => { m.style.transition = "opacity .4s"; m.style.opacity = "0"; setTimeout(() => m.remove(), 400); }, 7000);
  });

  /* ---------- Barre de progression de lecture (articles) ---------- */
  const progress = $(".reading-progress");
  const article = $("[data-article]");
  if (progress && article) {
    const upd = () => {
      const rect = article.getBoundingClientRect();
      const total = article.offsetHeight - window.innerHeight;
      const p = Math.min(Math.max(-rect.top / (total || 1), 0), 1);
      progress.style.width = `${p * 100}%`;
    };
    window.addEventListener("scroll", upd, { passive: true });
    upd();
  }

  /* ---------- Année courante ---------- */
  $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
