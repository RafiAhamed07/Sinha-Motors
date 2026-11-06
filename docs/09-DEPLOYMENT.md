# 09 — Deployment & Operations

## 1. Topology
```
Cloudflare (DNS, CDN, WAF, SSL)  →  VPS (Singapore) running Docker Compose:
   caddy  → web (gunicorn/django) → postgres
                                   → redis
   media → Cloudflare R2 (S3 API) via django-storages   (or local volume in v1)
```
Why Singapore: lowest latency to Bangladesh among mainstream VPS regions. Cloudflare's edge (incl. nearby PoPs) serves cached static/media.
Minimum VPS: 2 vCPU / 2–4 GB RAM / 40 GB SSD.

## 2. Environment Variables (`.env.example`)
```
DJANGO_SETTINGS_MODULE=config.settings.prod
SECRET_KEY=change-me
DEBUG=False
ALLOWED_HOSTS=sinhamotors.example,www.sinhamotors.example
CSRF_TRUSTED_ORIGINS=https://sinhamotors.example
DATABASE_URL=postgres://user:pass@db:5432/sinha
REDIS_URL=redis://redis:6379/1
ADMIN_URL=manage/
SENTRY_DSN=
# Media (optional R2/S3)
USE_S3=False
AWS_ACCESS_KEY_ID=  AWS_SECRET_ACCESS_KEY=  AWS_STORAGE_BUCKET_NAME=  AWS_S3_ENDPOINT_URL=  MEDIA_CDN_DOMAIN=
# Email (lead notifications)
EMAIL_URL=smtp://user:pass@smtp.example:587
DEFAULT_FROM_EMAIL=no-reply@sinhamotors.example
```
Domain placeholder `sinhamotors.example` — **replace with the real domain** (not provided).

## 3. Steps
1. Provision VPS, install Docker, point DNS to Cloudflare (proxied), SSL "Full (strict)".
2. `git clone` → `.env` → `docker compose up -d --build`.
3. `docker compose exec web python manage.py migrate && collectstatic --noinput`
4. `createsuperuser`; `seed_site`; `seed_hero` (needs `assets/` in the image or mounted); add real cars; `purge_demo`.
5. Cloudflare: cache rules for `/static/*` and `/media/*` (1 year, immutable), Brotli on, HTTP/3 on, Always-HTTPS, bot fight mode; page rule: bypass cache for `/manage/*`.
6. Verify headers: HSTS, CSP, X-Content-Type-Options, Referrer-Policy.

## 4. CI/CD (GitHub Actions)
- On PR: ruff, black --check, djlint, pytest, `makemigrations --check`, Lighthouse CI.
- On `main`: build image → push → SSH deploy (`docker compose pull && up -d`, run `migrate`, `collectstatic`) → healthcheck `/healthz` → rollback on failure.

## 5. Backups & Recovery
- Postgres: nightly `pg_dump` → encrypted → off-site (R2/B2), keep 14 daily + 8 weekly. **Test a restore monthly.**
- Media: R2 versioning (or nightly rsync).
- Document RPO ≤ 24 h, RTO ≤ 2 h in the README.

## 6. Monitoring
Sentry (errors), UptimeRobot on `/healthz` + home, Cloudflare analytics, disk/RAM alerts, SSL expiry alert, weekly Search Console review.

## 7. Cheaper/Simpler Alternative (acceptable for v1)
Single VPS with Caddy + Gunicorn + Postgres, local media volume, Cloudflare in front. Move media to R2 when storage or traffic grows. Keep code storage-agnostic via `django-storages`.

## 8. Launch Checklist
- [ ] Real domain, HTTPS, www/non-www redirect
- [ ] Real address/email/hours/map in Site Settings
- [ ] Demo data purged; ≥ 12 real cars with ≥ 6 photos each
- [ ] Hero slides uploaded & ordered
- [ ] All 6 social links + WhatsApp verified clickable
- [ ] Sitemap submitted (Google + Bing); GBP linked
- [ ] Backups + restore tested; Sentry live; uptime monitor live
- [ ] Lighthouse ≥ 95 on production URL
