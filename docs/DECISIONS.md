# Decisions Log

Record every deviation or non-obvious choice here (date · decision · reason · alternatives).

| Date | Decision | Reason |
|---|---|---|
| 2026-11-07 | Django + HTMX server-rendered stack, Django Admin (unfold) as dashboard | Best SEO + smoothness + lowest complexity; admin control for free |
| 2026-11-07 | Playfair Display (headings) + Manrope (body) | Serif echoes the logo wordmark; Manrope is clean/legible for prices & specs |
| 2026-11-07 | Dark + red palette | Logo is white/red on transparent → needs dark surfaces |
| 2026-11-07 | Admin at `/manage/` | Avoid default `/admin/` scanners |
| 2026-11-07 | begautos.com used only as loose reference for dealer-site content types | Instructed: be different, don't copy. (Reference site was not reviewed or reproduced when writing these docs.) |
| 2026-11-07 | Address, email, domain, opening hours left as placeholders | Not provided by owner |
| 2026-11-07 | Standalone Tailwind CLI v4 binary in bin/ for no-Node CSS pipeline | Zero Node.js runtime overhead, fast 48ms builds, tokens defined via @theme & tailwind.config.js |
| 2026-11-07 | Self-hosted Latin woff2 variable fonts for Manrope & Playfair Display | Minimizes font bundle to ~63 KB total (target < 80 KB) and avoids external font CDN blocking |
| 2026-11-07 | SiteSettings registered with Unfold + SingletonModelAdmin | Unfold corporate dashboard styling combined with single-row singleton enforcement |
| 2026-11-07 | Image pipeline generating AVIF, WebP, and JPEG renditions | Ensures modern high-efficiency formats with progressive fallbacks for best mobile LCP |
| 2026-11-07 | Multi-file upload via custom MultipleFileField on CarAdmin | Enables showroom staff to drop 10+ car photos in one action rather than individual rows |
| 2026-11-07 | django-axes login throttling with 5 attempts & 1h lockout | Protects /manage/ admin against brute-force password discovery without third-party auth services |
| 2026-11-07 | Demo cars tagged with is_demo=True for clean purge_demo management | Keeps demo data strictly isolated from production inventory without risk of accidental record loss |
| 2026-11-07 | SEOMixin added to BodyType model | Ensures taxonomy pages have complete customizable SEO title/description/OG/canonical overrides in admin |
| 2026-11-07 | Custom sitemap XML view with Google Image namespace | Native support for `<image:image>` entries on car photos and brand logos to boost Google Image search discovery |
| 2026-11-07 | RedirectMiddleware with loop detection & query string preservation | Handles 301/302 redirects with query string forwarding while avoiding recursive loops on identical paths |
| 2026-11-07 | Event tracking dispatcher in analytics.js | Decouples DOM clicks (WhatsApp, call, leads, filters, gallery) from analytics providers (GA4, GTM, Meta Pixel) |
| 2026-11-07 | Native scrolling over Lenis smooth scroll | User feedback: Lenis inertial wheel hijacking felt unnatural and floaty. Restored 100% native browser scrolling and removed global scroll-smooth. |
