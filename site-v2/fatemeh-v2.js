(() => {
  "use strict";
  const doc = document;
  const root = doc.documentElement;
  const themeButton = doc.querySelector("[data-theme-toggle]");
  let theme = "light";
  try {
    const saved = localStorage.getItem("fatemeh-theme");
    if (saved === "dark" || saved === "light") theme = saved;
  } catch (_) {}
  root.dataset.theme = theme;
  if (themeButton) {
    themeButton.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    themeButton.addEventListener("click", () => {
      theme = theme === "dark" ? "light" : "dark";
      root.dataset.theme = theme;
      themeButton.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      try { localStorage.setItem("fatemeh-theme", theme); } catch (_) {}
    });
  }
  doc.querySelectorAll(".mobile-nav a").forEach((link) => {
    link.addEventListener("click", () => {
      const menu = link.closest("details");
      if (menu) menu.open = false;
    });
  });
  doc.querySelectorAll(".language-menu .language-list a").forEach((link) => link.setAttribute("tabindex", "0"));

  const progress = doc.querySelector(".reading-progress > span");
  let progressFrame = 0;
  const updateProgress = () => {
    if (!progress || progressFrame) return;
    progressFrame = requestAnimationFrame(() => {
      progressFrame = 0;
      const scrollable = Math.max(1, doc.documentElement.scrollHeight - window.innerHeight);
      const ratio = Math.min(1, Math.max(0, window.scrollY / scrollable));
      progress.style.transform = "scaleX(" + ratio + ")";
    });
  };
  window.addEventListener("scroll", updateProgress, { passive: true });
  window.addEventListener("resize", updateProgress, { passive: true });
  updateProgress();

  const graphic = doc.querySelector("[data-gas-graphic]");
  if (!graphic) return;
  const svg = graphic.querySelector("svg");
  const motionButton = graphic.querySelector("[data-motion-toggle]");
  const motionLabel = graphic.querySelector("[data-motion-label]");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const dots = Array.from(graphic.querySelectorAll("[data-flow-dot]")).map((dot) => {
    const pathId = dot.dataset.flowPath;
    const path = Array.from(graphic.querySelectorAll(".flow-tracks path")).find((item) => item.id === pathId);
    if (!path || typeof path.getTotalLength !== "function") return null;
    let length = 0;
    try { length = path.getTotalLength(); } catch (_) { return null; }
    if (!length) return null;
    const item = { dot, path, length, offset: Number(dot.dataset.offset || 0), speed: Number(dot.dataset.speed || 0.1) };
    const point = path.getPointAtLength(item.offset * item.length);
    if (!dot.querySelector("animateMotion")) {
      dot.setAttribute("cx", point.x.toFixed(2));
      dot.setAttribute("cy", point.y.toFixed(2));
    }
    return item;
  }).filter(Boolean);

  const smilAnimations = svg ? Array.from(svg.querySelectorAll("animateMotion[data-flow-motion]")) : [];
  const supportsSmil = !!(svg && smilAnimations.length >= 5 &&
    typeof svg.pauseAnimations === "function" &&
    typeof svg.unpauseAnimations === "function");
  let smilStarted = false;
  let playing = !reduced.matches;
  let explicitlyStarted = false;
  let onScreen = true;
  let frame = 0;
  let disposed = false;
  graphic.classList.add("motion-ready");

  const setButton = () => {
    graphic.dataset.motionState = playing ? "playing" : "paused";
    graphic.dataset.motionOptIn = explicitlyStarted && playing ? "true" : "false";
    if (motionButton) {
      motionButton.setAttribute("aria-pressed", playing ? "true" : "false");
      if (motionLabel) motionLabel.textContent = playing ? graphic.dataset.pauseLabel : graphic.dataset.playLabel;
    }
  };
  const stopFrame = () => {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
  };
  const draw = (now) => {
    frame = 0;
    if (disposed || !playing || !onScreen || doc.hidden || (reduced.matches && !explicitlyStarted)) return;
    const seconds = now / 1000;
    for (const item of dots) {
      if (item.dot.querySelector("animateMotion")) continue;
      const distance = (((seconds * item.speed) + item.offset) % 1) * item.length;
      const point = item.path.getPointAtLength(distance);
      item.dot.setAttribute("cx", point.x.toFixed(2));
      item.dot.setAttribute("cy", point.y.toFixed(2));
    }
    frame = requestAnimationFrame(draw);
  };
  const startFrame = () => {
    if (disposed || !playing || !onScreen || doc.hidden || frame || (reduced.matches && !explicitlyStarted)) return;
    if (supportsSmil) {
      if (!smilStarted) {
        smilAnimations.forEach((animation) => {
          try { animation.beginElement(); } catch (_) {}
        });
        smilStarted = true;
      }
      svg.unpauseAnimations();
      return;
    }
    frame = requestAnimationFrame(draw);
  };
  const syncPlayback = () => {
    const shouldPlay = playing && onScreen && !doc.hidden && (!reduced.matches || explicitlyStarted);
    if (!shouldPlay) {
      stopFrame();
      if (supportsSmil && smilStarted) svg.pauseAnimations();
      return;
    }
    startFrame();
  };
  const setPlaying = (next, userInitiated = false) => {
    playing = next;
    if (userInitiated && next) explicitlyStarted = true;
    if (!next) explicitlyStarted = false;
    setButton();
    syncPlayback();
  };
  if (motionButton) motionButton.addEventListener("click", () => setPlaying(!playing, !playing));
  const onVisibility = () => syncPlayback();
  doc.addEventListener("visibilitychange", onVisibility);
  let observer = null;
  if ("IntersectionObserver" in window) {
    observer = new IntersectionObserver((entries) => {
      onScreen = entries.some((entry) => entry.isIntersecting);
      syncPlayback();
    }, { threshold: 0.08 });
    observer.observe(graphic);
  }
  const onMotionPreference = (event) => {
    if (event.matches && !explicitlyStarted) setPlaying(false);
    else if (!event.matches && !explicitlyStarted) setPlaying(true);
  };
  if (reduced.addEventListener) reduced.addEventListener("change", onMotionPreference);
  else if (reduced.addListener) reduced.addListener(onMotionPreference);
  window.addEventListener("pagehide", () => {
    disposed = true;
    stopFrame();
    if (supportsSmil && smilStarted) svg.pauseAnimations();
    doc.removeEventListener("visibilitychange", onVisibility);
    if (observer) observer.disconnect();
  }, { once: true });
  setButton();
  syncPlayback();
})();