# 04 — Data Model (Django)

All models: `created_at`, `updated_at`. Anything shown publicly has `is_active`/`is_published` + `sort_order` where order matters. Every image field has an `alt` companion. Use `ImageField` with validators (jpg/png/webp/avif, ≤ 8 MB, min width 800).

## core
**SiteSettings** (django-solo singleton)
- Brand: `site_name`, `tagline`, `logo` (light-on-dark), `logo_dark` (for light bg), `favicon`, `og_default_image`
- Contact: `whatsapp_number` (digits, `8801711104469`), `phone_display`, `email`, `address`, `google_map_embed_url`, `latitude`, `longitude`, `opening_hours` (JSON / structured rows)
- Social: `facebook_url`, `instagram_url`, `youtube_url`, `linkedin_url`, `tiktok_url` (+ optional extra links)
- WhatsApp: `whatsapp_default_message`, `whatsapp_car_message_template` (e.g. `Hi Sinha Motors, I'm interested in {car} ({url}).`)
- Commerce: `currency_symbol` (`৳`), `emi_default_rate`, `emi_max_years`, `emi_disclaimer`
- SEO defaults: `default_meta_title_suffix`, `default_meta_description`, `google_site_verification`, `bing_verification`
- Analytics: `ga4_id`, `gtm_id`, `meta_pixel_id`, `enable_analytics`
- Notifications: `lead_notification_email`
- Footer: `footer_about_text`, `copyright_text`
- Flags: `maintenance_mode`

**Page** (legal/static): `title`, `slug`, `body` (rich), SEO fields.

**SEOMixin** (abstract, reused): `meta_title` (≤ 60), `meta_description` (≤ 160), `og_image`, `canonical_override`, `noindex`.

## cms
- **HeroSlide**: `image` (desktop, 16:9, ≥ 1920 w), `image_mobile` (optional 4:5 / 9:16 crop), `alt`, `eyebrow`, `headline`, `subheadline`, `primary_cta_label`, `primary_cta_url`, `secondary_cta_label`, `secondary_cta_url`, `link_to_car` (FK Car, optional), `overlay_opacity` (0–80), `text_align` (left/center), `is_active`, `sort_order`, `start_at`/`end_at` (optional scheduling).
- **HomeSection**: `key` (hero, quick_search, featured, brands, body_types, why_us, stats, services, latest, testimonials, video, cta), `title`, `eyebrow`, `subtitle`, `is_active`, `sort_order`, `config` (JSON: counts, etc.).
- **ValueProp**: `icon` (choice from sprite), `title`, `text`, `sort_order`, `is_active`.
- **Stat**: `label`, `value` (int), `suffix` (`+`, `k`), `sort_order`, `is_active`.
- **Service**: `title`, `slug`, `icon`, `summary`, `body` (rich), `image`, SEO fields, `sort_order`, `is_active`.
- **Testimonial**: `name`, `role_or_location`, `quote`, `rating` (1–5), `photo`, `car_purchased` (text), `is_active`, `sort_order`.
- **TeamMember**: `name`, `role`, `photo`, `phone` (opt), `sort_order`.
- **FAQ**: `question`, `answer`, `scope` (global / sell / finance), `sort_order`.
- **ExtraSocialLink** (optional): `label`, `url`, `icon`.

## inventory
- **Brand**: `name`, `slug`, `logo`, `description` (rich, for brand landing SEO), SEO fields, `is_featured`, `sort_order`.
- **CarModel**: `brand` FK, `name`, `slug`. (unique together brand+name)
- **BodyType**: `name` (Sedan, SUV, Hatchback, Microbus, Pickup, Coupe…), `slug`, `icon`, `description`, `sort_order`.
- **Feature** (tag): `name`, `slug`, `group` (Safety, Comfort, Tech, Exterior…).
- **Car**
  - Identity: `title` (auto-built, overridable), `slug`, `brand` FK, `model` FK, `trim`, `year` (int), `body_type` FK
  - Commercial: `price_bdt` (Decimal, nullable → "Call for price"), `price_note` (e.g. "Negotiable", "+ registration"), `original_price_bdt` (for strike-through, optional), `condition` (New / Reconditioned / Used), `status` (Available / Reserved / Sold / Coming soon), `stock_number`
  - Specs: `mileage_km`, `fuel` (Petrol/Diesel/Hybrid/Octane/CNG/LPG/Electric), `transmission` (Auto/Manual/CVT/DCT), `engine_cc`, `power_hp`, `drive` (FWD/RWD/AWD/4WD), `color_exterior`, `color_interior`, `seats`, `doors`, `owners_count`, `registration_year`, `registration_city`, `chassis_last4` (optional, public-safe), `auction_grade` (optional, for reconditioned), `origin_country`
  - Content: `short_description` (≤ 200), `description` (rich), `features` M2M Feature, `youtube_url`
  - Flags: `is_published`, `published_at`, `is_featured`, `is_new_arrival`, `is_demo`, `view_count` (optional)
  - SEO: SEOMixin (auto-generated defaults if blank, e.g. "2019 Toyota Allion A15 for sale in Dhaka | Sinha Motors")
  - Indexes: (is_published, status, -published_at), brand, price, year.
- **CarImage**: `car` FK (related_name `images`), `image`, `alt`, `caption`, `is_cover`, `sort_order` (drag-sort), generated renditions (AVIF/WebP/JPEG at multiple widths), `width`, `height`, `placeholder` (dominant colour hex / blurhash).
- **CarSpec** (free-form extra specs): `car` FK, `group` (Engine, Dimensions, Safety…), `label`, `value`, `sort_order`.

## leads
- **Lead**: `type` (contact / inquiry / test_drive / sell_car / finance), `name`, `phone`, `email` (opt), `message`, `car` FK (opt), `preferred_date` (opt), `source_url`, `utm_*` fields, `ip_hash`, `status` (New / Contacted / Won / Lost), `notes` (staff), `assigned_to` (staff user, opt).
- **SellCarPhoto**: `lead` FK, `image`.
- Sell-car extra fields on Lead (nullable): `sell_brand`, `sell_model`, `sell_year`, `sell_mileage`, `sell_expected_price`.

## blog
- **Category**: `name`, `slug`.
- **Post**: `title`, `slug`, `excerpt`, `body` (rich), `cover_image`, `alt`, `category`, `author_name`, `published_at`, `is_published`, SEO fields, reading time (computed).

## seo
- **Redirect**: `old_path` (unique), `new_path`, `is_permanent` (301).

## Behaviour notes
- `Car.save()` auto-fills `title`, `slug`, `published_at`; ensures exactly one `is_cover` image (first by order if none).
- Deleting a car with leads: set `Lead.car` to NULL (don't cascade-delete leads).
- Signals: on save/delete of any public-content model → clear related cache keys.
- Management commands: `seed_site` (SiteSettings, brands, body types, sections, value props), `seed_hero` (from `assets/hero*`), `seed_demo_cars` (flagged `is_demo`), `purge_demo`.
