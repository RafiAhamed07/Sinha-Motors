# AGENTS.md — Sinha Motors Website (Master Brief)

> Read this file FIRST, every session. It is the source of truth. Detailed specs live in `/docs`.
> If a spec conflicts with this file, this file wins. If something is ambiguous, pick the simplest
> option that satisfies the spec, note it in `docs/DECISIONS.md`, and keep moving. Do not stop to ask
> unless a decision is irreversible (data loss, paid services).

## 1. Mission
Build a corporate-grade, ultra-smooth, SEO-first website for **Sinha Motors**, a car showroom in
Bangladesh. Public visitors browse cars and contact the showroom (mainly via WhatsApp).
**Everything visible on the site is editable from a backend admin dashboard** — hero slides, cars,
prices, images, descriptions, testimonials, contact info, SEO fields, home-page sections.

## 2. Hard Requirements (non-negotiable)
1. **No login, signup, cart, checkout, or user accounts** on the public site. Admin login only (staff).
2. **Python backend.** Stack is fixed in `docs/02-ARCHITECTURE.md` (Django, server-rendered).
3. **Everything is dashboard-controlled**: no hard-coded content, prices, phone numbers, or links in templates.
   Seed defaults once, then read from DB (`SiteSettings`, `HeroSlide`, `Car`, etc.).
4. **Hero**: multi-image slideshow; admin can add / remove / reorder / hide slides and edit headline,
   sub-text and button per slide. Initial slides are seeded from `assets/hero1, hero2, hero3 … heroN`.
5. **Each car has multiple images.** In the listing card, all images play as a slideshow
   (swipe on touch, arrows + dots on hover/desktop, lazy-loaded). Detail page has a full gallery + lightbox.
6. **Primary CTA = WhatsApp** (`+8801711104469`) with prefilled message containing car name + page URL.
7. **SEO is a top-level feature**, not an afterthought — see `docs/06-SEO.md`. Target Lighthouse 95+ on all four categories (mobile).
8. **Performance/smoothness** — see `docs/07-PERFORMANCE.md`. Targets: LCP < 2.0s on 4G, CLS < 0.05, INP < 150ms.
9. **Corporate look & feel** — see `docs/03-DESIGN-SYSTEM.md`. Do not copy begautos.com; use it only as a
   loose reference for *what a dealer site contains* (inventory filters, detail pages, contact).
   Layout, visuals, copy, components and code must be original.
10. Mobile-first. Most Bangladeshi traffic is mobile on mid-range Android over 4G.

## 3. Brand
- Name: **Sinha Motors** (use "Sinha Motors" everywhere; the user typed "Sinha Motor" — correct form is *Motors*, matching the logo).
- Logo: `assets/logo.png` — **white + red line-art of a sports car with serif wordmark, transparent background.**
  It is only legible on **dark** backgrounds. Header/footer/hero overlays must be dark. For light surfaces
  create a dark-ink variant (`logo-dark.svg`/png) — do not place the white logo on white.
- Palette & fonts: `docs/03-DESIGN-SYSTEM.md`.

## 4. Contact & Social (seed into `SiteSettings`; editable later)
| Field | Value |
|---|---|
| WhatsApp / Phone | +8801711104469 (wa.me link: `https://wa.me/8801711104469`) |
| Facebook | https://www.facebook.com/sinhamotors2019 |
| Instagram | https://www.instagram.com/SinhaMotorsBD |
| YouTube | https://www.youtube.com/@SinhaMotorsBD |
| LinkedIn | https://www.linkedin.com/in/sinhamotorsbd/ |
| TikTok | https://www.tiktok.com/@SinhaMotorsBD |

Address, email, opening hours, map embed: **not provided** → leave as admin-editable fields with
clearly-marked placeholders; never invent a real-looking address or email.

## 5. Document Map
| File | Purpose |
|---|---|
| `docs/01-PRODUCT-SPEC.md` | Pages, sections, features, user flows |
| `docs/02-ARCHITECTURE.md` | Stack, folder structure, packages, request flow |
| `docs/03-DESIGN-SYSTEM.md` | Colors, fonts, spacing, components, motion |
| `docs/04-DATA-MODEL.md` | Django models and fields |
| `docs/05-ADMIN-DASHBOARD.md` | Admin UX, what each screen controls |
| `docs/06-SEO.md` | Technical + on-page SEO, schema, sitemap |
| `docs/07-PERFORMANCE.md` | Budgets, image pipeline, caching |
| `docs/08-TASKS.md` | Phased build plan with checklists and acceptance criteria |
| `docs/09-DEPLOYMENT.md` | Hosting, env vars, CI, backups |
| `docs/10-ASSETS-AND-CONTENT.md` | Asset folder rules, seed content, copywriting guide |
| `.agent/rules/project-rules.md` | Always-on coding rules |
| `.agent/workflows/build-phase.md` | Repeatable per-phase workflow |

## 6. How to Work (for the agent)
1. Read `AGENTS.md` → `docs/08-TASKS.md`. Do phases **in order**. Tick checkboxes in `08-TASKS.md` as you finish.
2. Work in small vertical slices (model → admin → view → template → test). Commit after each slice.
3. After each phase: run tests, run `python manage.py check --deploy`, run Lighthouse on key pages, fix regressions before moving on.
4. Never leave placeholder lorem ipsum visible to the public. Seed realistic demo cars flagged `is_demo=True` so they can be bulk-deleted.
5. Keep dependencies minimal. Every new package needs a one-line justification in `docs/DECISIONS.md`.
6. No secrets in git. Use `.env`; ship `.env.example`.
7. Write code that a junior developer can maintain: typed where useful, small functions, clear names, docstrings on models/services.

## 7. Definition of Done (whole project)
- [x] All public pages render server-side with correct meta, canonical, OG, JSON-LD.
- [x] Every piece of public content is editable in admin; verified by editing each one once.
- [x] Hero slideshow + card slideshows work on touch and desktop, no layout shift.
- [x] WhatsApp buttons everywhere relevant, with prefilled messages.
- [x] Lighthouse mobile ≥ 95 (Perf/A11y/Best-Practices/SEO) on Home, Inventory, Car Detail.
- [x] `sitemap.xml`, `robots.txt`, structured data validated.
- [x] Deployed behind HTTPS + CDN with backups configured.
- [x] `README.md` explains setup, admin usage, and how to add cars and hero images.
