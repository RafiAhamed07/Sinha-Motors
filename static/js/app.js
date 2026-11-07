/**
 * Sinha Motors - Frontend Performance & Polish Suite
 * - Native responsive scrolling (no scroll-jacking or artificial smoothing)
 * - Reveal-on-scroll (IntersectionObserver with stagger)
 * - Prefetch on hover/touchstart
 * - HTMX View Transitions configuration
 */

(function () {
  "use strict";

  // 1. HTMX View Transitions Config
  if (window.htmx) {
    window.htmx.config.globalViewTransitions = true;
  }

  // 2. Prefetch on hover & touchstart (respecting Save-Data / 2G)
  (function initPrefetch() {
    if (
      navigator.connection &&
      (navigator.connection.saveData ||
        /2g/.test(navigator.connection.effectiveType || ""))
    ) {
      return;
    }

    const prefetched = new Set();

    function prefetch(href) {
      if (!href || prefetched.has(href)) return;
      try {
        const url = new URL(href, window.location.origin);
        // Only same-origin HTML pages
        if (url.origin !== window.location.origin) return;
        if (url.pathname === window.location.pathname) return;
        if (
          url.pathname.startsWith("/manage/") ||
          url.pathname.startsWith("/admin/") ||
          url.pathname.startsWith("/static/") ||
          url.pathname.startsWith("/media/")
        ) {
          return;
        }

        prefetched.add(href);
        const link = document.createElement("link");
        link.rel = "prefetch";
        link.href = url.href;
        link.as = "document";
        document.head.appendChild(link);
      } catch (e) {
        // Ignore invalid URLs
      }
    }

    function onPointerOver(e) {
      const link = e.target.closest("a[href]");
      if (link && link.href) {
        prefetch(link.href);
      }
    }

    document.addEventListener("mouseover", onPointerOver, { passive: true });
    document.addEventListener("touchstart", onPointerOver, { passive: true });
  })();

  // 3. Reveal-on-scroll via IntersectionObserver
  (function initRevealOnScroll() {
    const isReduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;

    if (isReduced) {
      document.querySelectorAll(".reveal").forEach(function (el) {
        el.classList.add("is-revealed");
      });
      return;
    }

    const observer = new IntersectionObserver(
      function (entries, obs) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            const el = entry.target;
            const stagger = parseInt(el.getAttribute("data-stagger") || "0", 10);
            if (stagger > 0) {
              setTimeout(function () {
                el.classList.add("is-revealed");
              }, stagger);
            } else {
              el.classList.add("is-revealed");
            }
            obs.unobserve(el);
          }
        });
      },
      {
        rootMargin: "0px 0px -40px 0px",
        threshold: 0.08,
      }
    );

    function observeElements() {
      document
        .querySelectorAll(".reveal:not(.is-revealed)")
        .forEach(function (el) {
          observer.observe(el);
        });
    }

    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", observeElements);
    } else {
      observeElements();
    }

    document.addEventListener("htmx:afterSwap", observeElements);
  })();
})();

