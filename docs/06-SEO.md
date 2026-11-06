# 06 — SEO Spec (Top Priority)

Target market: Bangladesh (Dhaka-centric). Language `en` (hreflang `en-BD`). Primary intents: "buy [brand/model] in Bangladesh", "reconditioned cars Dhaka", "used car price in BD", "Sinha Motors".

## 1. Technical
- **Server-rendered HTML** for all content (no content behind JS).
- **Clean URLs**: `/cars/2019-toyota-allion-a15-premium/`, trailing slash consistent, lowercase, hyphen slugs. 301 for old slugs (`seo.Redirect`), 301 non-www ↔ www and http → https.
- **Canonical** on every page (filtered/sorted/paginated inventory URLs canonicalise to `/cars/` unless a curated landing page; `?page=2` self-canonical with `rel=prev/next` omitted — rely on proper links).
- **`robots.txt`** (dynamic): allow all, disallow `/manage/`, `/search`, parameter URLs; reference sitemap.
- **`sitemap.xml`** (index + sections): static pages, cars (with `<lastmod>` and `<image:image>` entries for each car image), brands, body types, services, blog. Sold cars: keep indexed for a configurable period then `noindex` or 301 to brand page.
- **Meta**: `<title>` ≤ 60 chars, description ≤ 160, auto-generated defaults from templates; admin overrides per object. Never duplicate titles.
- **Open Graph + Twitter cards** with car cover image (1200×630 rendition auto-generated).
- **hreflang** `en-BD` + `x-default`.
- **Mobile-first**, Core Web Vitals green (see `07-PERFORMANCE.md`) — a ranking factor.
- **HTTPS, HSTS**, no mixed content, no broken links (run link checker in CI).
- **Semantic HTML**: one `<h1>` per page, logical `h2/h3`, `<nav>`, `<main>`, `<article>`, `<figure>`; descriptive link text.
- **Images**: descriptive filenames (slugified on upload), `alt` required, width/height set, AVIF/WebP, lazy-load below the fold.
- **Internal linking**: breadcrumbs, similar cars, brand/body-type hubs linked from footer & home, related blog posts ↔ cars.
- **404 handling**: real 404 status; helpful page with search + popular cars. Soft-404s forbidden.
- **Pagination**: crawlable `<a href="?page=2">` links (not only HTMX).
- **Search Console / Bing**: verification meta fields in SiteSettings; submit sitemap at launch.

## 2. Structured Data (JSON-LD, generated server-side; validate with Rich Results Test)
- Site-wide: **`AutoDealer`** (LocalBusiness subtype) — name, logo, url, telephone, address (from settings), openingHours, geo, `sameAs` = all six social URLs, priceRange.
- **`WebSite`** with `SearchAction` pointing to `/cars/?q={search_term_string}`.
- Car detail: **`Vehicle`** (or `Car`) + **`Offer`** (price, `priceCurrency: BDT`, availability mapped from status: InStock / SoldOut / PreOrder, seller → AutoDealer, itemCondition), images array, mileageFromOdometer, fuelType, vehicleTransmission, vehicleModelDate, brand, model, bodyType, color, vehicleEngine.
- Inventory & brand pages: **`ItemList`** of cars.
- **`BreadcrumbList`** on all inner pages.
- **`FAQPage`** where FAQs exist (sell page, finance).
- Blog: **`Article`**. Testimonials: only mark up as `Review` if genuine (admin flag) — avoid review-spam violations.

## 3. On-Page Templates (auto-defaults; admin can override)
| Page | Title pattern | H1 |
|---|---|---|
| Home | `Sinha Motors | Premium Cars in Bangladesh` | Admin-controlled hero headline (keep one H1 — the active first slide's headline; other slides use `<p>`) |
| Inventory | `Cars for Sale in Bangladesh | Sinha Motors` | `Cars for Sale` |
| Brand | `{Brand} Cars for Sale in Bangladesh | Sinha Motors` | `{Brand} Cars` + 150–300 words intro (brand description) |
| Body type | `{Body} Cars for Sale in Dhaka | Sinha Motors` | `{Body} Cars` |
| Car | `{Year} {Brand} {Model} {Trim} for Sale – ৳{price} | Sinha Motors` | `{Year} {Brand} {Model} {Trim}` |
| Service | `{Service} in Dhaka | Sinha Motors` | service title |
| Blog | `{Post title} | Sinha Motors Blog` | post title |

Truncate smartly to avoid > 60 chars. Car descriptions: admin encouraged to write ≥ 150 unique words; show a content-quality meter in admin.

## 4. Content & Local SEO
- Blog starter topics (seed as drafts, admin edits): *How to buy a reconditioned car in Bangladesh*, *Understanding auction grades*, *Car registration & tax guide (BRTA)*, *Hybrid vs petrol: what suits Dhaka traffic*, *Pre-purchase inspection checklist*, *Car loan basics*. **Mark all as drafts — the owner must verify facts (tax/duty figures change).**
- Google Business Profile: set up/verify with same NAP (Name, Address, Phone) as site; link it in the footer/contact. Embed map.
- Consistent NAP across site, socials, GBP.
- Encourage Google reviews (link in admin settings).
- Social profiles linked via `sameAs` and footer.

## 5. Performance = SEO
Follow `07-PERFORMANCE.md`. Lighthouse SEO must be 100 and Performance ≥ 95 on mobile for Home, Inventory, Car Detail before launch.

## 6. Analytics & Monitoring
- GA4 / GTM / Meta Pixel IDs from admin (load async, after consent when enabled). Track events: `whatsapp_click` (with car), `call_click`, `lead_submit`, `filter_use`, `gallery_open`.
- Search Console weekly check of Coverage, CWV, Rich results.

## 7. SEO Acceptance Checklist
- [ ] Every page has unique title/description/canonical/OG
- [ ] Exactly one `<h1>` per page
- [ ] `sitemap.xml` valid, images included, submitted
- [ ] `robots.txt` correct
- [ ] JSON-LD passes Rich Results Test (AutoDealer, Vehicle/Offer, Breadcrumb)
- [ ] No orphan pages; all cars reachable in ≤ 3 clicks
- [ ] 301s for changed slugs, no redirect chains
- [ ] All images have alt, dimensions, modern formats
- [ ] Lighthouse SEO = 100, CWV green
