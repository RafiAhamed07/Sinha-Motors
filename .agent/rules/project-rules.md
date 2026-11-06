# Always-On Rules — Sinha Motors

1. Read `AGENTS.md` and the relevant `docs/*.md` before writing code.
2. Public site: **no auth, no cart, no signup**. Only `/admin/` is protected.
3. **Never hard-code** content, phone numbers, social links, prices, or image paths in templates. Pull from `SiteSettings` / models via context processor.
4. Server-render everything (Django templates). Use **HTMX** for partial updates (inventory filtering, pagination) and **Alpine.js** only for tiny UI state. No SPA framework. No jQuery.
5. Images: always render through the `responsive_image` template tag/partial (AVIF/WebP `srcset`, explicit `width`/`height`, `loading="lazy"` except the LCP image, which gets `fetchpriority="high"`).
6. Every public page needs: unique `<title>`, meta description, canonical, Open Graph, Twitter card, JSON-LD, one `<h1>`, breadcrumb where relevant.
7. Accessibility: semantic HTML, visible focus ring, alt text from admin field, color contrast ≥ 4.5:1, `prefers-reduced-motion` respected (disable Lenis + autoplay).
8. Styling: Tailwind with design tokens from `docs/03-DESIGN-SYSTEM.md`. No inline styles. No new colors outside the palette.
9. Python: Python 3.12, Django 5.x, type hints on services, `ruff` + `black`. Business logic in `services.py`, not views.
10. Tests: pytest + pytest-django. Every model has a factory; every public view has a smoke test (200, one `<h1>`, canonical present).
11. Security: CSRF on, `SECURE_*` settings on in prod, validate uploads (type, size ≤ 8 MB), rate-limit lead forms, honeypot field for spam.
12. Do not copy text, layout, images or code from begautos.com or any other site.
13. Do not invent business facts (address, email, awards, years in business, stock). Use admin-editable placeholders.
14. Commit style: Conventional Commits (`feat:`, `fix:`, `chore:`…), one slice per commit.
15. When finishing a task, tick it in `docs/08-TASKS.md`.
