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
- [ ] Home: hero slideshow (Embla, crossfade, progress, swipe, a11y, LCP preload), quick-search, all `HomeSection` blocks driven by DB order/toggles
- [ ] Car card component with **all-image slideshow**, lazy slide loading, badges, WhatsApp button
- [ ] Inventory `/cars/`: HTMX filters + sort + pagination, `hx-push-url`, crawlable fallback links, empty state
- [ ] Car detail: gallery + lightbox, specs, features, description, video facade, EMI calculator, similar cars, sticky mobile CTA bar, share
- [ ] Brand & body-type landing pages
- [ ] About, Services (+detail), Contact, Legal pages, Blog list/detail, branded 404/500
- **Accept:** all pages render, content comes from DB, no hard-coded contact/social, mobile + desktop QA.

## Phase 3 — Leads & WhatsApp
- [ ] `whatsapp_link()` helper + per-car prefilled message templates from settings
- [ ] Forms: Contact, Inquiry/Test-drive, Sell-your-car (≤ 5 photos, validated) via HTMX; honeypot, time-trap, rate-limit
- [ ] Lead admin with status workflow, notes, WhatsApp/call row actions, CSV export; optional email notification
- [ ] Success states with "Continue on WhatsApp"
- **Accept:** submit each form → lead in admin; WhatsApp links open with the right text and number.

## Phase 4 — SEO
- [ ] `SEOMixin` fields + auto-default title/description builders
- [ ] Meta/OG/Twitter/canonical/hreflang in `base.html` via block context
- [ ] JSON-LD builders (AutoDealer, WebSite, Vehicle+Offer, ItemList, BreadcrumbList, FAQPage, Article)
- [ ] `sitemap.xml` (+ image entries), dynamic `robots.txt`, `Redirect` model + middleware (301)
- [ ] Verification meta + analytics (GA4/GTM/Pixel) toggles; event tracking for WhatsApp/call/lead
- [ ] Seed draft blog posts (flagged draft)
- **Accept:** `06-SEO.md §7` checklist passes; Rich Results Test clean.

## Phase 5 — Performance & Polish
- [ ] Lenis (desktop only), reveal-on-scroll, View Transitions, prefetch on hover
- [ ] Critical CSS / bundle audit; JS ≤ 90 KB gz; fonts preloaded with fallback metrics
- [ ] Redis + fragment/page caching with invalidation signals; N+1 tests
- [ ] Lighthouse CI (Home, Inventory, Detail) ≥ 95; fix regressions
- [ ] A11y audit (axe), keyboard-only pass, reduced-motion pass
- [ ] Cross-browser: Chrome, Safari iOS, Samsung Internet, Firefox
- **Accept:** budgets in `07-PERFORMANCE.md §1` met on mobile.

## Phase 6 — Hardening & Deploy
- [ ] `check --deploy` clean; CSP, HSTS, secure cookies; admin 2FA optional; upload validation
- [ ] Dockerfile + `docker-compose.yml` (web, db, redis, caddy); healthcheck endpoint `/healthz`
- [ ] Cloudflare + R2 media, Sentry, uptime monitor, DB backups (daily, tested restore)
- [ ] Remove demo data (`purge_demo`), enter real cars, set real address/email/map in Site Settings
- [ ] Submit sitemap to Search Console/Bing; create/verify Google Business Profile
- [ ] `README.md` + short **Admin Guide** (how to add car, hero images, edit contact)
- **Accept:** `01…07` Definition of Done in `AGENTS.md §7` all ticked.

## Backlog (post-launch, optional)
Bangla language, car comparison, wishlist (cookie-based, no login), live inventory import, Turnstile, WebP→AVIF-only, PWA install, Messenger/Instagram DM links, 360° viewer.
