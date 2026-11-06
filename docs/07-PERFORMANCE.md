# 07 — Performance & Smoothness

## 1. Budgets (mobile, Moto G Power-class, Slow 4G)
| Metric | Target |
|---|---|
| LCP | < 2.0 s (hero image) |
| CLS | < 0.05 |
| INP | < 150 ms |
| TTFB | < 300 ms (cached), < 600 ms uncached |
| Lighthouse | ≥ 95 all categories |
| JS total | ≤ 90 KB gzip (all pages) |
| CSS total | ≤ 35 KB gzip (purged Tailwind) |
| HTML (home) | ≤ 60 KB gzip |
| Fonts | ≤ 4 files, ≤ 80 KB total, preloaded |
| Home page weight | < 900 KB initial (excluding lazy images) |

## 2. Image Pipeline (the biggest lever)
- Upload originals (≤ 8 MB). On save generate: widths **480, 768, 1080, 1600, 2200** in **AVIF**, **WebP**, **JPEG** fallback; strip EXIF (privacy + size); keep aspect ratio; quality ≈ AVIF 55 / WebP 78 / JPEG 80.
- Template partial `components/responsive_image.html` outputs `<picture>` with `srcset` + correct `sizes`, `width`/`height`, `decoding="async"`.
- **Hero**: first slide `fetchpriority="high"`, `loading="eager"`, plus `<link rel="preload" as="image" imagesrcset=… imagesizes=…>` in `<head>`. Other slides lazy-load after first paint (`requestIdleCallback`). Separate mobile crop served via `<source media>`.
- **Car cards**: image #1 eager only for the first row; all other slides `loading="lazy"` and not requested until the card is within ~1 viewport or user interacts (`IntersectionObserver`). Reserve space with `aspect-ratio: 4/3` → zero CLS.
- Blur-up placeholder from dominant colour stored in DB (`placeholder` field) as `background-color`.
- Serve media through Cloudflare/R2 with `Cache-Control: public, max-age=31536000, immutable` (filenames include content hash).

## 3. Frontend Delivery
- **Critical CSS** inlined for above-the-fold (or small enough single CSS file preloaded); rest non-blocking.
- JS as ES modules with `defer`; Alpine + HTMX + Embla + Lenis self-hosted (pinned versions); load **Embla/Lenis only on pages that need them**; Lenis only on desktop.
- No third-party scripts on first paint. Analytics loaded after `load` / idle (and consent if enabled).
- Self-host fonts (`woff2`, subset Latin, `font-display: swap`, preload the 2 critical weights, `size-adjust` fallback metrics to prevent CLS).
- SVG sprite for icons; no icon fonts, no big libraries (no jQuery/Bootstrap/Font Awesome).
- Use `<link rel="preconnect">` only for the media CDN host (if distinct).
- YouTube embeds: **lite facade** (thumbnail + play button; load iframe on click).
- Google Map embed: lazy-load on scroll/click.
- `content-visibility: auto` for below-fold sections with `contain-intrinsic-size`.

## 4. Smooth Interactions
- Animate only `transform`/`opacity`; `will-change` sparingly.
- Use `hx-boost` + View Transitions for navigation that feels instant; HTMX partial responses for filters (return only the grid fragment). Prefetch car detail on card hover/touchstart (`<link rel=prefetch>` via tiny script, or `hx-trigger="mouseenter"` preload extension).
- Sliders: scroll-snap CSS baseline (works without JS), Embla for dots/autoplay; `touch-action: pan-y`; passive listeners.
- Debounce filter inputs (300 ms); show skeleton while loading.
- Respect `prefers-reduced-motion` and `Save-Data`.

## 5. Backend & Caching
- DB: indexes per `04-DATA-MODEL.md`; `select_related(brand, model, body_type)` + `prefetch_related(images)`; avoid N+1 (enforce with `django-debug-toolbar` in dev and a test using `assertNumQueries`).
- Cache: Redis; fragment-cache heavy blocks (featured, brand strip); full-page cache for anonymous users on Home/Inventory/Detail (30–300 s) with **invalidate-on-save** signals.
- `ConditionalGetMiddleware` + `ETag`/`Last-Modified` on detail pages.
- Gzip/Brotli at Caddy; HTTP/2/3; Cloudflare caches static + media; HTML edge-cache optional with short TTL.
- WhiteNoise: `CompressedManifestStaticFilesStorage`, immutable far-future cache for hashed assets.
- Gunicorn workers = `2×CPU+1` (gthread), `--max-requests` recycling.
- Database connection pooling (`CONN_MAX_AGE=60` or pgbouncer).

## 6. Measuring
- Lighthouse CI in GitHub Actions on Home, Inventory, Car Detail (fail build < 90).
- WebPageTest (Singapore/Mumbai nodes) before launch.
- Real-user monitoring: Cloudflare Web Analytics / `web-vitals` library → GA4 events.
- Weekly CrUX check in Search Console.

## 7. Anti-patterns (don't)
Autoplaying video hero, unoptimized PNG photos, layout-shifting banners, un-dimensioned images, render-blocking third-party scripts, giant JS bundles, scroll-hijacking on mobile, heavy parallax.
