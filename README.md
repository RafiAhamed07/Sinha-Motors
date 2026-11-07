# Sinha Motors — Official Website & Operations Platform

> **Premium Automotive Showroom Web Platform for Sinha Motors (Dhaka, Bangladesh)**  
> Engineered for corporate elegance, lightning-fast mobile performance, WhatsApp lead conversions, and 100% dashboard-driven content control.

---

## Table of Contents
1. [Platform Overview & Highlights](#platform-overview--highlights)
2. [Technology Stack](#technology-stack)
3. [Developer Quickstart & Local Setup](#developer-quickstart--local-setup)
4. [Production Deployment with Docker & Caddy](#production-deployment-with-docker--caddy)
5. [Client Operations & Handover Manual (Official Showroom Guide)](#client-operations--handover-manual)
   - [1. Accessing Your Admin Portal](#1-accessing-your-admin-portal)
   - [2. Updating Showroom Information & Contact Details](#2-updating-showroom-information--contact-details)
   - [3. Managing Your Car Inventory](#3-managing-your-car-inventory)
   - [4. Customizing the Homepage (Hero Slides & Sections)](#4-customizing-the-homepage-hero-slides--sections)
   - [5. Managing Customer Leads & Inquiries](#5-managing-customer-leads--inquiries)
   - [6. Managing Services, Reviews, Stats & FAQs](#6-managing-services-reviews-stats--faqs)
   - [7. Publishing Blog Posts & Car Guides](#7-publishing-blog-posts--car-guides)
   - [8. Analytics, Tracking & SEO Settings](#8-analytics-tracking--seo-settings)
   - [9. Image Photography & Upload Guidelines](#9-image-photography--upload-guidelines)
   - [10. Showroom Daily Operational Checklist](#10-showroom-daily-operational-checklist)
6. [Maintenance, Backups & Support](#maintenance-backups--support)

---

## Platform Overview & Highlights

- **Dynamic Admin Dashboard**: Every single text, photo, hero slide, car detail, price, telephone number, and section on the public site can be updated directly from the modern Django Unfold control panel without touching code.
- **WhatsApp-First Conversions**: One-click WhatsApp inquiry buttons on every car card, car detail page, header, and floating action button with prefilled car details (`https://wa.me/8801711104469`).
- **Interactive Multi-Image Car Slideshows**: Each vehicle card supports an interactive touch-swipe / hover slideshow so buyers can view exterior, interior, and dashboard angles right from the inventory catalog.
- **Smart Financial Calculator**: Built-in EMI financing calculator on every car detail page customized for Bangladeshi banking conventions.
- **Lead Generation Pipeline**: Structured forms for general inquiries, car test-drive requests, and "Sell Your Car" trade-in valuations with multi-photo uploads and CRM tracking.
- **Automated Next-Gen Image Pipeline**: Automatic resizing, EXIF stripping, and WebP / AVIF conversion for optimal bandwidth saving on mobile networks.
- **Enterprise Technical SEO**: Dynamic `sitemap.xml`, `robots.txt`, rich JSON-LD Schema markup (AutoDealer, Vehicle, FAQPage, BreadcrumbList), Open Graph social previews, and 301 redirection management.

---

## Technology Stack

| Layer | Technology | Details |
|---|---|---|
| **Backend** | Python 3.12, Django 5.1 | High-security, server-rendered MTV architecture |
| **Admin UI** | Django Unfold | Modern Tailwind-based administrative command center |
| **Database** | PostgreSQL 16 (SQLite in Dev) | Robust relational storage with full ACID compliance |
| **Cache & Tasks** | Redis 7 + Django Cache | Fragment caching, view caching, and instant cache invalidation |
| **Frontend Styling** | Tailwind CSS (Standalone CLI) | Bespoke design system with Playfair Display & Manrope fonts |
| **Interactivity** | HTMX 2.0 + Alpine.js 3.x | Zero-reload catalog filtering and micro-interactions |
| **Sliders & Motion** | Embla Carousel & Lenis | Smooth inertia scrolling and mobile touch slideshows |
| **Web Server / Proxy** | Caddy 2 / Nginx + Gunicorn | Automated Let's Encrypt SSL, HTTP/3, Brotli compression |

---

## Developer Quickstart & Local Setup

### 1. Prerequisites
- Python 3.12+
- Git

### 2. Setup Virtual Environment & Install Dependencies
```bash
# Clone the repository
git clone <repo-url> sinha-motors
cd sinha-motors

# Create and activate virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install requirements
pip install -r requirements/dev.txt
```

### 3. Environment Configuration
Copy the sample environment file:
```bash
cp .env.example .env
```
Ensure `.env` contains your database URL and settings (defaults to local SQLite for instant testing).

### 4. Database Setup & Initial Seeding
```bash
# Run database migrations
python manage.py migrate

# Seed baseline site settings, homepage sections, value propositions, and FAQs
python manage.py seed_site

# Seed initial hero slideshow from assets
python manage.py seed_hero

# Seed realistic demo cars (flagged with is_demo=True)
python manage.py seed_demo_cars --count 12

# Create your admin superuser account
python manage.py createsuperuser
```

### 5. Compile Styles & Run Development Server
```bash
# Run server
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` to browse the showroom or `http://127.0.0.1:8000/manage/` to access the admin portal.

### 6. Running Test Suite
```bash
pytest
```

---

## Production Deployment with Docker & Caddy

The project includes production-ready Docker containers for `web`, `db` (Postgres), `redis`, and `caddy`.

### Quick Production Launch
```bash
# 1. Populate production variables in .env
DJANGO_SETTINGS_MODULE=config.settings.prod
DEBUG=False
ALLOWED_HOSTS=sinhamotors.com,www.sinhamotors.com
POSTGRES_DB=sinha
POSTGRES_USER=sinha_user
POSTGRES_PASSWORD=your_super_strong_password
SITE_DOMAIN=sinhamotors.com
ACME_EMAIL=admin@sinhamotors.com

# 2. Build and launch services
docker compose up -d --build

# 3. Apply database migrations & static collection
docker compose exec web python manage.py migrate
docker compose exec web python manage.py collectstatic --noinput

# 4. Create your initial admin user
docker compose exec web python manage.py createsuperuser
```

---

# Client Operations & Handover Manual
### *Official Management Guide for Sinha Motors Showroom Staff*

Welcome to the **Sinha Motors Admin Portal**! This section explains how showroom owners and sales executives can manage daily website operations, upload vehicles, update prices, change banners, and communicate with prospective car buyers.

---

### 1. Accessing Your Admin Portal

1. Open your web browser (Chrome, Edge, or Safari) on desktop, laptop, or smartphone.
2. Navigate to your administrative URL:
   ```
   https://sinhamotors.com/manage/
   ```
   *(For local testing: `http://127.0.0.1:8000/manage/`)*
3. Enter your **Username** and **Password** provided during handover.
4. Click **Log In**. You will land on the **Dashboard Command Center**, displaying live metrics on cars, leads, and customer inquiries.

> [!TIP]
> **Safety Tip**: Never share your admin password. If a staff member leaves the showroom, you can deactivate their login immediately from **Authentication and Authorization > Users**.

---

### 2. Updating Showroom Information & Contact Details

Whenever your showroom changes phone numbers, showroom addresses, office hours, or social media links, update them in one single place:

1. In the left navigation menu, click **Core** > **Site Settings**.
2. Click on the **Sinha Motors** settings entry.
3. Review and edit the fields:
   - **Showroom Name & Tagline**: e.g. "Sinha Motors — Premier Reconditioned & Luxury Automobiles".
   - **Phone / WhatsApp Number**: Entered in international format (e.g. `+8801711104469`).
   - **Showroom Address**: The exact physical location of your showroom floor (e.g., *Plot 12, Road 198, Gulshan-2, Dhaka*).
   - **Opening Hours**: e.g., *Saturday – Thursday: 10:00 AM – 8:30 PM (Friday Closed)*.
   - **Email Address**: Your official customer support address (e.g. `info@sinhamotors.com`).
   - **Google Maps Embed Link**: Paste the embed iframe link or URL from Google Maps so visitors can navigate directly to your showroom.
   - **Social Media Links**: URLs for Facebook, Instagram, YouTube, LinkedIn, and TikTok.
   - **WhatsApp Message Template**: Customize the message automatically typed when a customer clicks WhatsApp (e.g. *"Hello Sinha Motors, I am interested in [car_title]. Is it available for inspection?"*).
4. Scroll to the bottom and click **Save**. All pages on the website immediately reflect your changes!

---

### 3. Managing Your Car Inventory

#### A. Adding a New Vehicle to the Website
1. In the left sidebar, click **Inventory** > **Cars** > **Add Car (+)**.
2. Fill in the vehicle details:
   - **Title**: e.g., *Toyota Land Cruiser Prado TX-L 2021*.
   - **Brand & Model**: Select or create the Brand (Toyota, Mercedes-Benz, BMW, Nissan, etc.).
   - **Year & Registration Year**: Manufacturing year and Bangladesh registration year (if pre-owned).
   - **Condition**: Choose from **Reconditioned**, **Brand New**, or **Pre-Owned**.
   - **Body Type**: SUV, Sedan, Crossover, Hatchback, MPV, Hybrid, etc.
   - **Mileage**: Enter kilometers driven (e.g., `24,500`).
   - **Engine Displacement (cc)**: e.g. `2700 cc` or `1998 cc`.
   - **Fuel Type**: Octane, Petrol, Hybrid, Plug-in Hybrid, Diesel, or Electric.
   - **Transmission**: Automatic, CVT, DCT, or Manual.
   - **Color**: Exterior color and interior upholstery color.
   - **Chassis / Stock Code**: Internal reference number for your staff (optional, kept private).
3. **Pricing Section**:
   - **Price (BDT)**: Total showroom asking price in Bangladeshi Taka (e.g. `12,500,000`).
   - **Call for Price**: Check this box if you wish to hide the exact numerical price and display a "Call for Price" badge instead.
   - **Price Negotiable**: Toggle if the price is negotiable during showroom visits.
4. **Visibility & Badges**:
   - **Status**: Set to **Available**, **Under Booking**, or **Sold**.
   - **Featured**: Check this box to display this car prominently on the homepage **Featured Collection**.
   - **Published**: Uncheck if you want to draft the car privately before making it live.

#### B. Uploading Car Photos (Slideshow Gallery)
Buyers love seeing every detail! The site automatically creates an interactive slideshow for every car.
1. In the car editing page, scroll down to the **Car Images** section.
2. Click **Add another Car Image** or select multiple files.
3. Upload at least **6 to 12 clear photos**:
   - Front 3/4 angle (recommended as Cover Photo)
   - Rear 3/4 angle
   - Side profile
   - Front interior & dashboard
   - Steering wheel & odometer reading
   - Rear passenger seats & sunroof
   - Engine bay & alloy wheels
4. Mark one photo with **Is Cover** checked. This photo will be shown as the primary thumbnail.
5. You can drag and drop or enter sort order numbers (1, 2, 3...) to control the exact sequence visitors see.
6. Click **Save and continue editing** or **Save**.

> [!NOTE]
> **Automatic Optimization**: You do not need to resize or compress photos manually before uploading. The website automatically resizes images, strips smartphone location data for privacy, and generates high-efficiency WebP and AVIF formats for lightning-fast loading!

#### C. Marking a Car as Sold
When a customer purchases a vehicle:
1. Open the vehicle from **Inventory** > **Cars**.
2. Change the **Status** dropdown from *Available* to **Sold**.
3. Click **Save**.
4. The car will now display an elegant **"SOLD"** ribbon. It remains visible in your catalog so buyers know your showroom moves high-quality inventory, but purchase inquiries will reflect its sold status.

#### D. Removing Demo Vehicles
The system includes demo cars seeded during development. When you are ready to delete demo cars:
- Filter the cars list by checking `is_demo=Yes`, select all, choose "Delete selected cars" in the Action dropdown, and click **Go**.

---

### 4. Customizing the Homepage (Hero Slides & Sections)

#### A. Managing the Top Hero Banners (Slideshow)
The large banner at the very top of your homepage creates the first impression for visitors.
1. Click **CMS** > **Hero Slides**.
2. Click **Add Hero Slide (+)** or click an existing slide to modify it.
3. Fill in:
   - **Headline**: e.g. *Drive the Exceptional*.
   - **Subtitle**: e.g. *Discover Dhaka's premier selection of reconditioned luxury SUVs and Sedans.*
   - **Background Image**: High-resolution wide photograph of a premium vehicle (1920x1080px recommended).
   - **Button Text & Link**: e.g., *"Explore Inventory"* linking to `/cars/` or direct to a specific car.
   - **Sort Order**: Number specifying position (`1` is first slide, `2` is second, etc.).
   - **Is Active**: Check to keep the slide visible, or uncheck to hide seasonal banners without deleting them.
4. Click **Save**.

#### B. Reordering Homepage Sections
Want your "Featured Cars" to appear before or after "Why Choose Us"?
1. Click **CMS** > **Home Sections**.
2. Toggle active/inactive states or edit the numerical **Sort Order** of each block:
   - Hero Slideshow
   - Quick Search & Filter Bar
   - Featured Vehicles Collection
   - Popular Brands Grid
   - Body Types Selector
   - Why Choose Sinha Motors (Value Propositions)
   - Showroom Statistics Counter
   - Services Showcase
   - Customer Testimonials & Reviews
   - Video Showcase
   - Call to Action (Sell Your Car / Visit Showroom)

---

### 5. Managing Customer Leads & Inquiries

Whenever a visitor submits a contact form, requests a test drive, or asks to sell their car, a new record is created instantly in your dashboard.

1. In the sidebar, click **Leads** > **Leads**.
2. You will see a chronological table of all inquiries with badges showing status:
   - **New**: Recently arrived, needs attention.
   - **Contacted**: Sales staff has spoken with the client.
   - **In Negotiation**: Customer is discussing price, loan, or inspection.
   - **Won / Sold**: Customer purchased or completed transaction!
   - **Closed / Lost**: Customer decided not to proceed.

#### Quick Actions for Sales Executives:
- **WhatsApp Button**: Click the green WhatsApp icon next to any lead row to immediately open a prefilled chat with the customer on your phone or PC.
- **Call Button**: Click the phone button to dial their number directly.
- **Sell Your Car Submissions**: View car photos and trade-in specifications uploaded by visitors looking to sell or trade their vehicles.
- **Internal Staff Notes**: Open any lead and write internal progress notes (e.g., *"Customer visited showroom on Tuesday, offered 85 Lakhs, following up on Thursday"*).
- **Export to Excel / CSV**: Use the Action dropdown at the top of the table to export your leads list for showroom sales meetings.

---

### 6. Managing Services, Reviews, Stats & FAQs

Build trust with first-time car buyers by keeping your credibility elements up-to-date:

- **Customer Reviews (`CMS > Testimonials`)**: Add testimonials from clients who purchased cars from Sinha Motors. Include their name, vehicle purchased, star rating (5/5), and customer photograph.
- **Showroom Statistics (`CMS > Stats`)**: Update dynamic counters shown on the homepage, such as *Cars Delivered (500+)*, *Years of Excellence (10+)*, and *Customer Satisfaction (99%)*.
- **Services (`CMS > Services`)**: Explain what Sinha Motors offers (e.g. *Direct Japan Auction Import*, *BRTA Registration Service*, *Bank Financing Assistance*, *Pre-Delivery Inspection & Detailing*).
- **Frequently Asked Questions (`CMS > FAQs`)**: Address common client queries regarding auction grade sheets, hybrid battery warranty, delivery timeframes, and payment procedures.

---

### 7. Publishing Blog Posts & Car Guides

Publishing articles drives free organic traffic from Google to your showroom!

1. Click **Blog** > **Articles** > **Add Article (+)**.
2. Provide:
   - **Title**: e.g., *Top 5 Reconditioned Hybrid SUVs in Bangladesh for 2026*.
   - **Featured Image**: High-quality eye-catching car image.
   - **Category**: Buying Guide, Showroom News, Maintenance, or Car Review.
   - **Content**: Detailed text formatted with headings, bullet points, and tips.
   - **Meta Description**: Brief summary for Google search results.
   - **Status**: Set to **Published** when ready, or **Draft** while working on it.
3. Click **Save**. The article is instantly live at `https://sinhamotors.com/blog/`.

---

### 8. Analytics, Tracking & SEO Settings

Monitor how many people visit your website and find your showroom online:

1. Click **SEO** > **SEO Configurations**.
2. Easily connect your advertising and tracking tools:
   - **Google Analytics 4 Measurement ID**: Enter your `G-XXXXXXXXXX` tracking tag.
   - **Meta (Facebook) Pixel ID**: Enter your Pixel ID to track visitors for Facebook/Instagram ads.
   - **Google Search Console Verification Tag**: Paste your HTML meta tag code to verify domain ownership.
3. Dynamic **Sitemap** (`/sitemap.xml`) and **Robots.txt** (`/robots.txt`) are automatically updated every time you add or edit a car, ensuring Google indexes your latest stock without any manual submission needed.

---

### 9. Image Photography & Upload Guidelines

To make your showroom look like a million-dollar corporate dealership, follow these simple photography tips:

| Do's | Don'ts |
|---|---|
| Take photos horizontally (Landscape 16:9 or 4:3). | Don't take vertical portrait photos where the car gets cropped. |
| Park the car in a clean, well-lit showroom bay or outdoor open space. | Don't shoot in cluttered, dark, or dirty backgrounds. |
| Turn the front wheels slightly toward the camera for a sporty stance. | Don't use heavy social media filters or stickers. |
| Ensure windows and mirrors are wiped clean before shooting. | Don't take blurry photos or hold the camera while driving. |
| Capture dashboard lights with ignition ON so buyers see zero error codes. | Don't leave personal trash or paperwork visible inside the cabin. |

---

### 10. Showroom Daily Operational Checklist

For smooth daily showroom management:

- [ ] **Morning (10:00 AM)**: Log into `/manage/` and check **Leads** for overnight messages or "Sell Your Car" submissions. Follow up with customers via WhatsApp.
- [ ] **Mid-Day**: When new car stock arrives from Chittagong Port or auction import, photograph the vehicles and add them under **Inventory > Cars**.
- [ ] **Upon Sale**: Mark the sold vehicle as **Sold** in the dashboard.
- [ ] **Weekly**: Review customer reviews, add any new 5-star testimonials from happy buyers, and update homepage hero banners for ongoing promotional campaigns.

---

## Maintenance, Backups & Support

### Regular Database Backups
- In production, automated PostgreSQL backups run nightly.
- To take an immediate manual backup from the server terminal:
  ```bash
  docker compose exec db pg_dump -U sinha_user sinha > backup_$(date +%F).sql
  ```

### System Health Monitoring
- Automated health monitoring is available at:
  ```
  https://sinhamotors.com/healthz
  ```
  Returns `OK` (HTTP 200) when all application processes are healthy.

### Technical Support Contact
For custom technical adjustments, domain configuration, or server scaling, refer to the developer engineering specifications in `/docs`.

---
*Built with precision and care for **Sinha Motors** — The Benchmark of Automotive Luxury.*
