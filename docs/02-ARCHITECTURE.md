# 02 — Architecture & Stack

## 1. Decision: Server-rendered Django + HTMX (not a JS SPA)
**Why:** the brief demands (a) Python backend, (b) best-in-class SEO, (c) smoothest feel, (d) full admin control.
- Server-rendered HTML = instant first paint and perfectly crawlable → best SEO and LCP.
- **Django Admin** (themed) gives a battle-tested, secure dashboard with image uploads, inline galleries, drag-ordering and permissions with almost no custom code — everything "controllable from backend".
- **HTMX** gives SPA-like smoothness (filter/paginate without reload, boosted navigation) with ~14 KB of JS.
- A Next.js/React front end + Python API would add complexity, JS weight and SEO risk for no benefit here.

## 2. Stack
| Layer | Choice | Notes |
|---|---|---|
| Language | Python 3.12 | |
| Framework | **Django 5.x** | |
| DB | **PostgreSQL 16** | SQLite allowed for local dev only |
| Admin UI | **django-unfold** | Modern, corporate-looking admin; customize with brand colors |
| Admin extras | `django-adminsortable2` (drag-order images/slides), `django-solo` (singleton settings), `django-import-export` (bulk car CSV) | |
| Rich text | `django-ckeditor-5` (or Unfold WYSIWYG) | Sanitize output with `nh3` |
| Images | `Pillow` + `pillow-avif-plugin`; generate **AVIF + WebP + JPEG** at 480/768/1080/1600/2200 px on upload | See `07-PERFORMANCE.md` |
| Static | **WhiteNoise** (compressed + hashed manifest) behind CDN | |
| Media storage | Local volume in v1; S3-compatible (**Cloudflare R2**) via `django-storages` in prod | |
| Cache | Django cache → **Redis** (or local-mem in dev). Per-view + template-fragment caching, invalidated on admin save | |
| Frontend CSS | **Tailwind CSS** via the *standalone CLI* (no Node toolchain required) | tokens in `tailwind.config.js` |
| JS | **HTMX**, **Alpine.js**, **Embla Carousel** (sliders), **Lenis** (smooth scroll), **GLightbox** or custom lightbox; ES modules, no bundler needed (or esbuild if wanted) | Total JS budget ≤ 90 KB gz |
| Page transitions | CSS **View Transitions API** (progressive enhancement) + `hx-boost` | |
| Server | **Gunicorn** (gthread) behind **Caddy** (or Nginx), HTTP/2/3, Brotli | |
| CDN/DNS/WAF | **Cloudflare** (free tier OK) — caches static + media, image polish, DDoS | |
| Hosting | VPS in Singapore (closest to BD), e.g. DigitalOcean/Hetzner/Vultr; Docker Compose | See `09-DEPLOYMENT.md` |
| Monitoring | Sentry (errors), UptimeRobot, Cloudflare Web Analytics or GA4 (admin toggle) | |
| Tests | pytest, pytest-django, factory_boy, Playwright (smoke), Lighthouse CI | |
| Lint | ruff, black, djlint (templates) | |

## 3. Folder Structure
```
sinha-motors/
├─ AGENTS.md  README.md  .env.example  docker-compose.yml  Dockerfile  Makefile
├─ manage.py  pyproject.toml  requirements/{base,dev,prod}.txt
├─ assets/                  # INPUT assets from the owner (logo.png, hero1..heroN) — see 10-ASSETS
├─ config/                  # settings/{base,dev,prod}.py, urls.py, wsgi.py
├─ apps/
│  ├─ core/                 # SiteSettings(solo), context processors, template tags, utils, SEO helpers, Page(legal), health
│  ├─ cms/                  # HeroSlide, HomeSection, ValueProp, Stat, Service, Testimonial, TeamMember, FAQ, SocialLink
│  ├─ inventory/            # Brand, CarModel, BodyType, Car, CarImage, CarSpec, Feature; filters; views
│  ├─ leads/                # Lead, forms, rate-limit, notifications
│  ├─ blog/                 # Post, Category
│  └─ seo/                  # sitemaps, robots, structured-data builders, redirects (301 manager)
├─ templates/               # base.html, partials/, pages/, components/
├─ static/                  # src css/js, vendor (pinned, self-hosted), fonts (self-hosted woff2), icons (SVG sprite)
├─ media/                   # uploads (gitignored)
├─ tests/
└─ docs/
```

## 4. Request Flow
```
Browser → Cloudflare CDN → Caddy → Gunicorn/Django
          (static+media cached at edge)   ├─ cached full-page / fragment (Redis)
                                          └─ DB (Postgres) on miss
Admin save → signal → invalidate related cache keys → CDN purge (optional API)
```

## 5. Key Technical Decisions
1. **Context processor** `site_context` injects `SiteSettings`, nav, social links, WhatsApp URL into every template. One cached query.
2. **Image pipeline**: on `CarImage`/`HeroSlide` save → background-safe synchronous generation (small volume) with `django-imagekit`-style specs, or a `post_save` task using `django-q2`/`huey` if uploads get slow. Store `width`, `height`, `blurhash`/dominant color for placeholders. Admin uploads originals (≤ 8 MB); site never serves originals.
3. **Hero images**: initial `assets/hero*` files are imported by `python manage.py seed_hero` (globs `hero*.{jpg,jpeg,png,webp,avif}`, natural-sorted by number). Afterwards admin manages them.
4. **Slugs**: auto from `year-brand-model-trim`, unique, editable, preserved on edit; old slugs 301 via `seo.Redirect`.
5. **Status/publishing**: `is_published`, `published_at`; scheduled publishing supported.
6. **WhatsApp helper**: `core.utils.whatsapp_link(text)` → `https://wa.me/<number>?text=<urlencoded>`; number comes from `SiteSettings` (digits only, country code).
7. **No client-side routing**; progressive enhancement everywhere (site is usable with JS off except sliders which degrade to the first image / scroll-snap).
8. **Settings split** + `django-environ`. `DEBUG=False` default.
9. **Security**: `django-csp`, HSTS, secure cookies, `X-Frame-Options`, admin at a non-default path (`/manage/`) + optional IP allowlist/2FA (`django-otp`) for staff.
10. **Timezone** `Asia/Dhaka`, `LANGUAGE_CODE='en'`.
