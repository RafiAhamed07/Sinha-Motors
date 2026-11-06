# 05 — Admin Dashboard Spec

Built on **Django Admin + django-unfold**, mounted at `/manage/` (not `/admin/`). Branded: dark sidebar, red accent, Sinha Motors logo, custom login page. Staff-only. Goal: a non-technical showroom manager can run the whole site from a phone or laptop.

## 1. Dashboard Home (custom index)
- KPI cards: Published cars, Available, Sold this month, New leads (unhandled), Leads this week.
- "Latest leads" table with one-click WhatsApp/call buttons.
- Quick actions: **Add car**, **Add hero slide**, **Edit site settings**, **View website**.
- Checklist widget: cars missing images/price/description (data-quality nudges).

## 2. Sidebar Navigation (grouped)
1. **Inventory**: Cars · Brands · Models · Body Types · Features
2. **Homepage**: Hero Slides · Home Sections · Why-Us Points · Stats · Testimonials
3. **Content**: Services · Blog Posts · Pages (Privacy/Terms) · About/Team · FAQs
4. **Leads**: Inquiries (all) · Sell-car requests
5. **Settings**: Site Settings (contact, social, WhatsApp, EMI, analytics) · SEO Redirects
6. **Users**: Staff accounts & roles

## 3. Screen Requirements
### Cars
- **List**: thumbnail, title, price, status, published toggle, featured toggle, year, mileage, updated. Search (title, stock no.), filters (brand, status, condition, published, featured), bulk actions (publish/unpublish, mark sold, feature, duplicate), CSV import/export.
- **Edit form** (tabs): *Basics* · *Pricing & Status* · *Specifications* · *Description & Features* · *Images* · *Extra Specs* · *SEO*.
  - **Images tab**: multi-file drag-and-drop uploader (select 10+ at once), inline thumbnails, **drag to reorder**, mark cover, per-image alt/caption, delete. First image = card cover.
  - Live "Preview on site" link; auto-SEO preview snippet (Google-style).
  - Validation hints: ≥ 4 images recommended, price present, description ≥ 100 chars.
- Duplicate-car action (copy fields, not images) for fast entry.

### Hero Slides
- List with large thumbnail, drag-sort, active toggle.
- **Bulk upload**: drop many images → creates slides in order; then edit headline/CTA individually.
- Fields as in `04-DATA-MODEL.md`; separate mobile crop optional; live preview of text over image with overlay slider.
- Scheduling (start/end) for campaigns.

### Home Sections
- Reorder and toggle every homepage block; edit eyebrow/title/subtitle; set counts (e.g., featured = 6).

### Site Settings (single form, grouped fieldsets)
Brand & logos · Contact · WhatsApp templates · Social links (all six prefilled) · Opening hours · EMI · SEO defaults · Analytics IDs · Footer text · Maintenance mode.

### Leads
- Status workflow (New → Contacted → Won/Lost), notes, assign to staff, filter by type/date/car, export CSV.
- Row actions: "Reply on WhatsApp" (prefilled), "Call".
- Email badge count in sidebar for **New** leads.

### Everything else
Standard CRUD with sensible list columns, search, ordering, and inline previews. Rich-text editor with image upload (sanitized).

## 4. UX Rules
- Every public image field shows a size/ratio hint and recommended dimensions.
- Help text on every field in plain English (no jargon).
- Auto-save drafts not required; but warn on unsaved changes.
- Confirmation for destructive actions; soft-delete not required (use unpublish).
- Mobile-friendly: admin must be usable on a phone for quick price/status changes.
- Changes appear on the public site immediately (cache invalidation on save).

## 5. Roles & Security
- **Superuser** (owner/dev): everything.
- **Manager** group: inventory, homepage, content, leads, settings (no user management).
- **Sales** group: view/edit cars' status & price, view/handle leads only.
- Admin URL `/manage/`, login rate-limit (`django-axes`), optional TOTP 2FA (`django-otp`), strong password validators, session timeout 8 h.
- Audit trail: Django `LogEntry` visible; optional `django-simple-history` on Car.

## 6. Acceptance Test (manual, must pass)
1. Add a car with 8 images, reorder, set cover → appears on `/cars/` with working slideshow of all 8.
2. Change its price → card + detail + JSON-LD update.
3. Upload 3 new hero images → appear in hero slider, in the chosen order.
4. Edit WhatsApp number in settings → all WhatsApp buttons update.
5. Toggle a home section off → disappears from home.
6. Mark car Sold → badge shows / hides per setting.
7. Submit a lead from the site → appears in Leads within seconds.
