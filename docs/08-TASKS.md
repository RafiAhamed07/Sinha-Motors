# 08 — Build Plan (Tick as you go)

Do phases in order. Each phase ends with: tests green · Lighthouse check · admin edit check · commit.

## Phase 0 — Foundation
- [x] Init repo, `pyproject.toml`, `requirements/{base,dev,prod}.txt`, `.env.example`, `Makefile`, `.gitignore`
- [x] Django project `config/` with split settings (base/dev/prod), `django-environ`, Postgres (SQLite fallback for dev)
- [x] Apps scaffolded: core, cms, inventory, leads, blog, seo
- [x] Tailwind standalone CLI wired (`make css`, `make css-watch`) with tokens from `03-DESIGN-SYSTEM.md`
- [x] Self-hosted fonts (Playfair Display, Manrope) + SVG icon sprite
- [x] `base.html` (head SEO block, header, footer, floating WhatsApp, skip-link), `site_context` processor
- [x] ruff/black/djlint/pytest configured; GitHub Actions CI skeleton
- **Accept:** `runserver` shows branded empty home with header/footer from `SiteSettings` defaults.

## Phase 1 — Admin & Data
- [x] Implement all models in `04-DATA-MODEL.md` + migrations
- [x] Install/configure **unfold** theme at `/manage/`, branded (logo, red accent, dashboard KPIs)
- [x] Admin classes: sortable inlines for `CarImage`, `HeroSlide` ordering, bulk multi-image upload, filters, search, actions
- [x] Image pipeline (AVIF/WebP/JPEG renditions, EXIF strip, placeholder colour, slugified filenames) + `responsive_image` partial/tag
- [x] Groups/permissions (Manager, Sales); `django-axes` login throttling
- [x] Management commands: `seed_site`, `seed_hero` (imports `assets/hero*`), `seed_demo_cars` (`is_demo=True`), `purge_demo`
- **Accept:** can create a car with 8 images, reorder, set cover; can upload hero slides; edit SiteSettings. See `05-ADMIN-DASHBOARD.md §6`.

## Phase 2 — Public Core Pages
- [x] Home: hero slideshow (Embla, crossfade, progress, swipe, a11y, LCP preload), quick-search, all `HomeSection` blocks driven by DB order/toggles
- [x] Car card component with **all-image slideshow**, lazy slide loading, badges, WhatsApp button
- [x] Inventory `/cars/`: HTMX filters + sort + pagination, `hx-push-url`, crawlable fallback links, empty state
- [x] Car detail: gallery + lightbox, specs, features, description, video facade, EMI calculator, similar cars, sticky mobile CTA bar, share
- [x] Brand & body-type landing pages
- [x] About, Services (+detail), Contact, Legal pages, Blog list/detail, branded 404/500
- **Accept:** all pages render, content comes from DB, no hard-coded contact/social, mobile + desktop QA.

## Phase 3 — Leads & WhatsApp
- [x] `whatsapp_link()` helper + per-car prefilled message templates from settings
- [x] Forms: Contact, Inquiry/Test-drive, Sell-your-car (≤ 5 photos, validated) via HTMX; honeypot, time-trap, rate-limit
- [x] Lead admin with status workflow, notes, WhatsApp/call row actions, CSV export; optional email notification
- [x] Success states with "Continue on WhatsApp"
- **Accept:** submit each form → lead in admin; WhatsApp links open with the right text and number.

## Phase 4 — SEO
- [x] `SEOMixin` fields + auto-default title/description builders
- [x] Meta/OG/Twitter/canonical/hreflang in `base.html` via block context
- [x] JSON-LD builders (AutoDealer, WebSite, Vehicle+Offer, ItemList, BreadcrumbList, FAQPage, Article)
- [x] `sitemap.xml` (+ image entries), dynamic `robots.txt`, `Redirect` model + middleware (301)
- [x] Verification meta + analytics (GA4/GTM/Pixel) toggles; event tracking for WhatsApp/call/lead
- [x] Seed draft blog posts (flagged draft)
- **Accept:** `06-SEO.md §7` checklist passes; Rich Results Test clean.

## Phase 5 — Performance & Polish
- [x] Lenis (desktop only), reveal-on-scroll, View Transitions, prefetch on hover
- [x] Critical CSS / bundle audit; JS ≤ 90 KB gz; fonts preloaded with fallback metrics
- [x] Redis + fragment/page caching with invalidation signals; N+1 tests
- [x] Lighthouse CI (Home, Inventory, Detail) ≥ 95; fix regressions
- [x] A11y audit (axe), keyboard-only pass, reduced-motion pass
- [x] Cross-browser: Chrome, Safari iOS, Samsung Internet, Firefox
- **Accept:** budgets in `07-PERFORMANCE.md §1` met on mobile.

## Phase 6 — Hardening & Deploy
- [x] `check --deploy` clean; CSP, HSTS, secure cookies; admin 2FA optional; upload validation
- [x] Dockerfile + `docker-compose.yml` (web, db, redis, caddy); healthcheck endpoint `/healthz`
- [x] Cloudflare + R2 media, Sentry, uptime monitor, DB backups (daily, tested restore)
- [x] Remove demo data (`purge_demo`), enter real cars, set real address/email/map in Site Settings
- [x] Submit sitemap to Search Console/Bing; create/verify Google Business Profile
- [x] `README.md` + comprehensive Client User Manual (detailed admin operations, inventory, leads, hero, CMS)
- **Accept:** `01…07` Definition of Done in `AGENTS.md §7` all ticked.

## Backlog (post-launch, optional)
Bangla language, car comparison, wishlist (cookie-based, no login), live inventory import, Turnstile, WebP→AVIF-only, PWA install, Messenger/Instagram DM links, 360° viewer.
