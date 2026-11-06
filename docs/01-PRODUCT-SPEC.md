# 01 — Product Spec

## 1. Audience
- Car buyers in Bangladesh (mostly mobile, WhatsApp-first communication).
- Sellers wanting to sell/trade-in a vehicle.
- Language: **English first**. Build templates i18n-ready (`{% trans %}`) so Bangla can be added later. Bangla is out of scope for v1.
- Currency: **BDT (৳)**, formatted `৳ 45,00,000` (South-Asian digit grouping) via a `bdt` template filter. Price can be "Call for price".

## 2. Sitemap (public)
| URL | Page |
|---|---|
| `/` | Home |
| `/cars/` | Inventory (filters, sort, pagination) |
| `/cars/<slug>/` | Car detail |
| `/brands/<slug>/` | Brand landing page (SEO) |
| `/cars/body/<slug>/` | Body-type landing page (SEO, e.g. SUV) |
| `/sell-your-car/` | Sell / trade-in lead form |
| `/services/` | Services (finance guidance, trade-in, inspection, documentation help…) — admin-managed |
| `/about/` | About Sinha Motors (admin-managed rich text + stats + team) |
| `/blog/` , `/blog/<slug>/` | Articles / news (SEO content, admin-managed) |
| `/contact/` | Contact + map + form |
| `/privacy/`, `/terms/` | Legal pages (admin-managed `Page` model) |
| `/sitemap.xml`, `/robots.txt` | SEO |
| 404 / 500 | Branded error pages |

No `/login`, `/signup`, `/cart`, `/account`.

## 3. Home Page (sections are admin-orderable & toggleable via `HomeSection`)
1. **Header** (sticky, transparent over hero → solid dark on scroll): logo, nav, "WhatsApp" button, phone.
2. **Hero slideshow**: full-viewport, multiple slides, cross-fade/Ken-Burns, per-slide headline / sub-text / CTA, progress dots, pause on hover, swipe. Autoplay 6s. First slide image is the LCP: preloaded.
3. **Quick Search bar** overlapping hero bottom: Brand · Body type · Price range · Condition → goes to `/cars/?…`.
4. **Featured Vehicles**: cards with image slideshow (see §5).
5. **Browse by Brand**: logo strip (admin-managed brands).
6. **Browse by Body Type**: icon tiles.
7. **Why Sinha Motors**: 3–4 value props (admin-editable icon/title/text).
8. **Stats counter**: e.g. cars delivered, happy customers (admin-editable numbers — no invented defaults; seed with `0`/hidden until set).
9. **Services** teaser.
10. **Latest Arrivals** (auto: newest published cars).
11. **Testimonials** carousel (admin-managed).
12. **Video / Social band**: YouTube featured video + Instagram/Facebook/TikTok links.
13. **CTA band**: "Talk to us on WhatsApp".
14. **Footer**: logo, quick links, contact, all 6 social links, opening hours, copyright (auto year).

## 4. Inventory Page `/cars/`
- Filters (HTMX, no full reload, URL stays shareable via `hx-push-url`): Brand, Model, Body type, Fuel, Transmission, Condition (New/Reconditioned/Used), Year range, Price range, Mileage, Color, Availability (Available/Reserved/Sold), keyword.
- Sort: Newest, Price ↑, Price ↓, Year, Mileage.
- Grid 1 col (mobile) / 2 (tablet) / 3 (desktop). Pagination (or "Load more" via HTMX) — 12 per page.
- Empty state with WhatsApp CTA: "Can't find it? Tell us what you want."
- Sold cars: show with "SOLD" ribbon only if admin keeps them published (good for social proof); otherwise hidden.

## 5. Car Card (listing & featured)
- **Image slideshow with ALL the car's images** (Embla carousel, lazy: only first image loads eagerly; others load when card is near viewport or on first interaction). Dots + arrows (desktop hover), swipe (touch). Counter badge "1/8".
- Badges: Condition, "Featured", "New Arrival", "Sold/Reserved".
- Title (Year Brand Model Trim), price, 4 key specs with icons (year, mileage, fuel, transmission).
- Buttons: **View details**, **WhatsApp** (prefilled).
- Entire card clickable to detail except slideshow controls.

## 6. Car Detail Page
- Gallery: large slider + thumbnails + fullscreen lightbox (keyboard + swipe).
- Title, price, status, "Ask on WhatsApp" (sticky bottom bar on mobile), "Call", "Book a test drive" (lead form → saved as Lead + WhatsApp redirect option).
- Spec table (admin-driven: key/value groups) + core fields (year, mileage, engine cc, fuel, transmission, drive, color, owners, registration, seats…).
- Rich-text description, features checklist (admin tags).
- Optional YouTube walk-around video.
- Share buttons (WhatsApp, Facebook, copy link).
- EMI estimator (client-side Alpine; rates editable in `SiteSettings`; disclaimer text).
- Similar cars (same brand/body/price band).
- Breadcrumbs + JSON-LD `Vehicle` + `Offer`.

## 7. Lead Capture (no accounts)
Forms: Contact, Test-drive/Inquiry (per car), Sell-your-car (with up to 5 photos).
- Save to `Lead` model; show in admin with status (New/Contacted/Closed) and notes.
- Spam protection: honeypot + time-trap + rate-limit (IP). No CAPTCHA unless spam appears (then Cloudflare Turnstile).
- Optional email notification to address set in `SiteSettings`.
- Success state offers "Continue on WhatsApp" prefilled with the submitted details.

## 8. Floating UI
- Persistent WhatsApp floating button (bottom-right), subtle pulse, hidden on pages where the sticky car bar shows.
- Back-to-top (appears after scroll).
- Cookie/consent banner only if analytics requires it (admin toggle).

## 9. Out of Scope (v1)
Online payment, user accounts, wishlists, car comparison tool, live chat widget, Bangla translation, native app.
(Architecture should not block adding them later.)
