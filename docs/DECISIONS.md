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
