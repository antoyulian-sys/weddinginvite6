/* =========================================================
   Undangan Pernikahan – interactions & motion
   ========================================================= */
(() => {
  "use strict";

  /* ---------- CONFIG (ubah sesuai kebutuhan) ---------- */
  const CONFIG = {
    couple: "Dimas & Anindya",
    eventDate: "2027-05-08T08:00:00+07:00", // countdown target
    calendar: {
      title: "The Wedding of Dimas & Anindya",
      start: "20270508T010000Z",
      end: "20270508T070000Z",
      location: "Masjid Agung Al-Azhar, Jakarta",
      details: "Akad Nikah 08:00 WIB & Resepsi 11:00 WIB",
    },
    youtubeId: "", // isi ID video YouTube untuk galeri, mis. "dQw4w9WgXcQ"
  };

  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const body = document.body;

  const readStorage = (key, fallback) => {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  };
  const writeStorage = (key, value) => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* storage unavailable (strict file://, private mode, sandbox) */
    }
  };

  /* ---------- guest name from ?to= ---------- */
  const params = new URLSearchParams(location.search);
  const to = params.get("to") || params.get("kepada");
  if (to) $("#guestName").textContent = to.replace(/\+/g, " ");

  /* ---------- initial invisible state (exact Viding #167 app.js) ---------- */
  $$("[data-anim]").forEach((el) => {
    if (el.dataset.anim !== "zoom-out-image" && !el.classList.contains("cover-cta")) {
      el.classList.add("animation-invisible");
    }
  });

  function activateAnim(el) {
    if (el.dataset.loadAnimation) return;
    if (el.dataset.animDuration) el.style.animationDuration = el.dataset.animDuration;
    const apply = () => {
      el.classList.add("has-animate");
      el.classList.remove("animation-invisible");
      el.dataset.loadAnimation = "true";
    };
    const delay = Number(el.dataset.animDelay || 0);
    if (delay > 0) {
      setTimeout(apply, delay);
    } else {
      apply();
    }
  }

  /* ---------- cover load animations (runAnimationOrnamentCover) ---------- */
  let coverAnimStarted = false;
  function runAnimationOrnamentCover() {
    if (coverAnimStarted) return;
    coverAnimStarted = true;
    $$("#cover [data-anim]").forEach((el) => activateAnim(el));
  }
  if (document.readyState !== "loading") {
    requestAnimationFrame(runAnimationOrnamentCover);
  } else {
    document.addEventListener("DOMContentLoaded", () => {
      requestAnimationFrame(runAnimationOrnamentCover);
    }, { once: true });
  }
  setTimeout(runAnimationOrnamentCover, 300);

  /* ---------- music ---------- */
  const audio = $("#bgm");
  const musicBtn = $("#musicBtn");
  let musicOk = Boolean(audio);
  if (audio) {
    audio.addEventListener("error", () => {
      musicOk = false;
      if (musicBtn) musicBtn.classList.add("paused");
    });
  }
  const playMusic = () => {
    if (!musicOk || !audio) return;
    try {
      const p = audio.play();
      if (p && typeof p.then === "function") {
        p.then(() => { if (musicBtn) musicBtn.classList.remove("paused"); })
          .catch(() => { if (musicBtn) musicBtn.classList.add("paused"); });
      }
    } catch {
      if (musicBtn) musicBtn.classList.add("paused");
    }
  };
  if (musicBtn) {
    musicBtn.addEventListener("click", () => {
      if (!musicOk || !audio) return toast("Tambahkan file musik di assets/music/music.mp3");
      if (audio.paused) playMusic();
      else { audio.pause(); musicBtn.classList.add("paused"); }
    });
  }
  document.addEventListener("visibilitychange", () => {
    if (!audio) return;
    if (document.hidden && !audio.paused) { audio.pause(); audio.dataset.resume = "1"; }
    else if (!document.hidden && audio.dataset.resume) { delete audio.dataset.resume; playMusic(); }
  });

  /* ---------- open invitation (exact 1200ms cover slide-up) ---------- */
  const cover = $("#cover");
  let openedOnce = false;
  const openInvitation = () => {
    if (openedOnce || !cover) return;
    openedOnce = true;
    body.classList.remove("locked");
    body.classList.add("opened");
    window.scrollTo(0, 0);
    cover.classList.add("cover-opened");
    setTimeout(() => { cover.classList.add("gone"); }, 1200);
    try { if (audio) { audio.preload = "auto"; playMusic(); } } catch {}
    try { runAnimationOrnament(); } catch {}
    try { runAnimationLoop(); } catch {}
    setTimeout(() => { try { go(idx); } catch {} }, 60);
  };
  const btnOpen = $("#btnOpen");
  if (btnOpen) btnOpen.addEventListener("click", openInvitation);
  if (location.hash === "#open") setTimeout(openInvitation, 100);

  /* ---------- scroll-triggered ornament animations (exact Viding #167) ---------- */
  function runAnimationOrnament() {
    const items = $$("main [data-anim], .side-panel [data-anim]");
    if (typeof IntersectionObserver === "undefined") {
      items.forEach((el) => activateAnim(el));
      $$(".sec").forEach((s) => s.classList.add("is-visible"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => entries.forEach((entry) => {
        const da = entry.target;
        if (!entry.isIntersecting) {
          if (da.classList.contains("animate-loop") && da.dataset.loadAnimation) {
            da.classList.add("animate-paused");
          }
          return;
        }
        if (da.dataset.loadAnimation) {
          if (da.classList.contains("animate-loop")) {
            da.classList.remove("animate-paused");
          } else {
            io.unobserve(da);
          }
          return;
        }
        if (da.dataset.anim === "zoom-out-image") return;
        activateAnim(da);
        if (!da.classList.contains("animate-loop")) {
          io.unobserve(da);
        }
      }),
      { threshold: 0, rootMargin: "0px" }
    );
    items.forEach((el) => {
      if (el.dataset.anim === "zoom-out-image") {
        // Ensure initial scale3d(1.25) paints before transitioning 5000ms to scale3d(1)
        requestAnimationFrame(() => requestAnimationFrame(() => {
          el.classList.add("has-animate");
          el.dataset.loadAnimation = "true";
        }));
      } else {
        io.observe(el);
      }
    });

    // pause/resume butterfly animations by section visibility
    const secIO = new IntersectionObserver(
      (entries) => entries.forEach((e) => e.target.classList.toggle("is-visible", e.isIntersecting)),
      { threshold: 0 }
    );
    $$(".sec").forEach((s) => secIO.observe(s));
  }

  /* ---------- looping keyframe widgets (ribbon-venue map pin) ---------- */
  function runAnimationLoop() {
    if (typeof IntersectionObserver === "undefined") {
      $$("[data-animationloop]").forEach((al) => al.classList.add("animation-loop"));
      return;
    }
    const loopIO = new IntersectionObserver(
      (entries) => entries.forEach((e) => e.target.classList.toggle("animation-loop", e.isIntersecting)),
      { threshold: 0, rootMargin: "0px 0px -10% 0px" }
    );
    $$("[data-animationloop]").forEach((al) => loopIO.observe(al));
  }

  /* ---------- progress bar (GPU scaleX) ---------- */
  const bar = $("#progress");
  const onScroll = () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    const ratio = h > 0 ? Math.min(1, Math.max(0, scrollY / h)) : 0;
    bar.style.transform = `scaleX(${ratio})`;
  };
  addEventListener("scroll", onScroll, { passive: true });

  /* ---------- countdown ---------- */
  const target = new Date(CONFIG.eventDate).getTime();
  const pad = (n) => String(n).padStart(2, "0");
  const tick = () => {
    let d = Math.max(0, target - Date.now());
    const days = Math.floor(d / 864e5); d -= days * 864e5;
    const hrs = Math.floor(d / 36e5); d -= hrs * 36e5;
    const mins = Math.floor(d / 6e4); d -= mins * 6e4;
    const secs = Math.floor(d / 1e3);
    $("#cdD").textContent = pad(days);
    $("#cdH").textContent = pad(hrs);
    $("#cdM").textContent = pad(mins);
    $("#cdS").textContent = pad(secs);
  };
  tick(); setInterval(tick, 1000);

  /* ---------- save the date ---------- */
  const c = CONFIG.calendar;
  $("#btnSave").href =
    "https://calendar.google.com/calendar/render?action=TEMPLATE" +
    "&text=" + encodeURIComponent(c.title) +
    "&dates=" + c.start + "/" + c.end +
    "&details=" + encodeURIComponent(c.details) +
    "&location=" + encodeURIComponent(c.location);

  /* ---------- gallery carousel (center mode) ---------- */
  const carousel = $("#carousel");
  const track = $("#carTrack");
  const slides = $$(".car-slide", track);
  const dotsWrap = $("#carDots");
  let idx = 0, autoTimer;
  slides.forEach((_, i) => {
    const b = document.createElement("button");
    b.setAttribute("aria-label", "Slide " + (i + 1));
    b.addEventListener("click", () => go(i));
    dotsWrap.appendChild(b);
  });
  const dots = $$("button", dotsWrap);
  function go(i) {
    idx = (i + slides.length) % slides.length;
    const s = slides[idx];
    const offset = s.offsetLeft - (carousel.clientWidth - s.offsetWidth) / 2;
    track.style.transform = `translateX(${-offset}px)`;
    slides.forEach((el, k) => el.classList.toggle("active", k === idx));
    dots.forEach((el, k) => el.classList.toggle("active", k === idx));
    restartAuto();
  }
  function restartAuto() { clearInterval(autoTimer); autoTimer = setInterval(() => go(idx + 1), 4500); }
  $("#carPrev").addEventListener("click", () => go(idx - 1));
  $("#carNext").addEventListener("click", () => go(idx + 1));
  addEventListener("resize", () => go(idx));
  // swipe
  let sx = null, moved = false;
  carousel.addEventListener("pointerdown", (e) => { sx = e.clientX; moved = false; });
  carousel.addEventListener("pointermove", (e) => { if (sx !== null && Math.abs(e.clientX - sx) > 8) moved = true; });
  carousel.addEventListener("pointerup", (e) => {
    if (sx === null) return;
    const dx = e.clientX - sx; sx = null;
    if (Math.abs(dx) > 40) go(idx + (dx < 0 ? 1 : -1));
  });
  // lightbox
  const lb = $("#lightbox");
  slides.forEach((s, i) => s.addEventListener("click", () => {
    if (moved) return;
    if (i !== idx) return go(i);
    $("img", lb).src = $("img", s).src; lb.classList.add("show");
  }));
  lb.addEventListener("click", (e) => { if (e.target !== $("img", lb)) lb.classList.remove("show"); });
  requestAnimationFrame(() => go(0));
  window.addEventListener("load", () => go(idx));

  /* ---------- video ---------- */
  const vbox = $("#videoBox");
  $(".play", vbox).addEventListener("click", () => {
    const id = vbox.dataset.youtube || CONFIG.youtubeId;
    if (!id) return toast("Video belum diatur (isi youtubeId di js/main.js)");
    vbox.insertAdjacentHTML("beforeend",
      `<iframe src="https://www.youtube.com/embed/${id}?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>`);
    if (!audio.paused) { audio.pause(); musicBtn.classList.add("paused"); }
  });

  /* ---------- RSVP ---------- */
  $("#rsvpForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    const list = readStorage("rsvp", []);
    list.push({ ...data, at: Date.now() });
    writeStorage("rsvp", list);
    e.target.reset();
    toast(`Terima kasih ${data.name}, konfirmasi Anda telah terkirim 💌`);
  });

  /* ---------- wishes ---------- */
  const wishList = $("#wishList");
  const msg = $("#wishMsg");
  msg.addEventListener("input", () => ($("#wishCount").textContent = 300 - msg.value.length));
  const seed = [{ name: "Keluarga Besar", msg: "Selamat menempuh hidup baru! Semoga menjadi keluarga yang sakinah, mawaddah, warahmah 🤍", at: Date.now() - 864e5 * 2 }];
  const loadWishes = () => readStorage("wishes", null) || seed;
  const esc = (s) => s.replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  const ago = (t) => {
    const s = Math.floor((Date.now() - t) / 1000);
    if (s < 60) return "baru saja";
    if (s < 3600) return Math.floor(s / 60) + " menit lalu";
    if (s < 86400) return Math.floor(s / 3600) + " jam lalu";
    return Math.floor(s / 86400) + " hari lalu";
  };
  function renderWishes() {
    wishList.innerHTML = loadWishes().slice().reverse().map((w, i) => `
      <div class="wish animation-invisible" data-anim="zoom-in-up" data-anim-delay="${i * 80}">
        <div class="av">${esc(w.name.trim()[0] || "?").toUpperCase()}</div>
        <div><b>${esc(w.name)}</b><p>${esc(w.msg)}</p><small>${ago(w.at)}</small></div>
      </div>`).join("");
    requestAnimationFrame(() => $$(".wish", wishList).forEach((el) => activateAnim(el)));
  }
  renderWishes();
  $("#wishForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const f = new FormData(e.target);
    const list = loadWishes();
    list.push({ name: f.get("name"), msg: f.get("msg"), at: Date.now() });
    writeStorage("wishes", list);
    e.target.reset(); $("#wishCount").textContent = 300;
    renderWishes(); wishList.scrollTop = 0;
    toast("Ucapan Anda telah terkirim 🤍");
  });

  /* ---------- gift tabs / copy ---------- */
  $$(".tab").forEach((t) => t.addEventListener("click", () => {
    $$(".tab").forEach((x) => x.classList.toggle("active", x === t));
    $$(".tab-pane").forEach((p) => p.classList.toggle("active", p.id === "pane-" + t.dataset.tab));
  }));
  $("#btnGift").addEventListener("click", () => {
    const open = $("#banks").classList.toggle("show");
    if (open) $$("#banks .bank[data-anim]").forEach((el) => activateAnim(el));
  });
  $$(".copy").forEach((b) => b.addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); toast("Berhasil disalin"); }
    catch { toast(b.dataset.copy); }
  }));

  /* ---------- toast ---------- */
  let toastT;
  function toast(text) {
    const t = $("#toast");
    t.textContent = text; t.classList.add("show");
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), 2800);
  }
})();
