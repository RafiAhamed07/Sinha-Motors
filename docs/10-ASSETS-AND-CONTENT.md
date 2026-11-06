# 10 — Assets & Content Guide

## 1. Asset Folder (provided by owner)
```
assets/
├─ logo.png          # white + red line-art logo, transparent (provided)
├─ hero1.<ext>
├─ hero2.<ext>
├─ hero3.<ext>
└─ … heroN.<ext>     # any count; ext = jpg | jpeg | png | webp | avif
```
- `seed_hero` globs `assets/hero*`, **natural-sorts by trailing number** (hero2 before hero10), creates one `HeroSlide` per file, sets `sort_order`, auto `alt` = "Sinha Motors showroom – featured car {n}" (admin should refine).
- Idempotent: re-running skips images already imported (by content hash).
- Never serve `assets/` directly — it is *input only*. Imported images are copied to `media/` and processed.
- If fewer than 1 hero image is present, seed a dark gradient fallback slide (no stock photos, no copyrighted images).

## 2. Logo Handling
- `assets/logo.png` is **white on transparent** — invisible on light backgrounds. Use only on dark (`ink-950/900`).
- Generate: `logo.webp` (header, height 40–48 px @1x/2x), `favicon` set (32/180/512, square crop of the car mark on dark ink with rounded corners), OG fallback (1200×630, dark bg + centered logo).
- Create `logo-dark` (ink-coloured wordmark + red accents) for any light surface (e.g., print/PDF, light footers if used). If vectorising: trace to SVG for crisp scaling.

## 3. Seed Content (editable; non-factual placeholders only)
- **Brands** (common in BD market, logos uploaded later): Toyota, Honda, Nissan, Mitsubishi, Suzuki, Mazda, Subaru, Lexus, Mercedes-Benz, BMW, Audi, Hyundai, Kia, Land Rover.
- **Body types**: Sedan, SUV, Hatchback, Microbus/Noah-type, Pickup, Coupe, Wagon.
- **Features**: ABS, Airbags, Sunroof, Leather seats, Push start, Keyless entry, Reverse camera, Navigation, Cruise control, Alloy wheels, LED headlights, Climate control.
- **Value props** (generic, safe): *Verified Documents*, *Transparent Pricing*, *Inspected Vehicles*, *After-sales Support*.
- **Services** (titles only; owner edits copy): Buy a Car, Sell / Trade-in, Finance Guidance, Vehicle Inspection, Registration Support. **Do not claim specific partners, rates, or guarantees.**
- **Stats**: create rows with value 0 and `is_active=False` until the owner fills real numbers.
- **Testimonials**: none seeded (don't fabricate reviews). Section auto-hides when empty.
- **Demo cars**: ≥ 6 clearly fake entries with `is_demo=True` and a visible admin banner "DEMO DATA"; use generated gradient placeholders, not real photos of other dealers' cars.
- **Hero copy defaults**: Eyebrow "Sinha Motors", Headline "Drive Your Next Chapter", Sub "Hand-picked cars. Honest paperwork.", CTAs "Browse Cars" → `/cars/`, "WhatsApp Us" → wa.me link.

## 4. WhatsApp Message Templates
- General: `Hello Sinha Motors, I'd like to know more about your cars.`
- Car: `Hello Sinha Motors, I'm interested in the {year} {brand} {model} ({price}). {url}`
- Sell: `Hello Sinha Motors, I'd like to sell my {brand} {model} {year}.`
Always URL-encode; number from settings.

## 5. Photo Guidelines for the Showroom Team (put in README admin guide)
- Landscape, ≥ 1600 px wide, good light, clean background, no watermarks of other brands.
- Shot list per car (8–12): front 3/4, side, rear 3/4, front, rear, dashboard, front seats, rear seats, engine bay, wheels, boot, odometer.
- Cover image = best front 3/4 shot.
- Hero images: wide, empty space on left/center for text, ≥ 1920×1080.

## 6. Copy Rules
Plain English, short sentences, no superlatives that can't be proven, no fake urgency, no invented numbers. Prices always in ৳ with BDT formatting; state if negotiable.

## 7. Legal Pages
Provide generic Privacy & Terms **templates marked "Draft – review with a legal professional"**. Mention data collected via forms (name, phone, message), analytics, and WhatsApp redirection.
