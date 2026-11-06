from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.blog.models import Category, Post
from apps.cms.models import FAQ, HomeSection, Service, ValueProp
from apps.core.models import Page, SiteSettings
from apps.inventory.models import BodyType, Brand, Feature


class Command(BaseCommand):
    help = "Seed initial SiteSettings, Brands, Body Types, Features, and Homepage Sections."

    def handle(self, *args, **options):
        # 1. SiteSettings
        settings = SiteSettings.get_solo()
        settings.save()
        self.stdout.write(self.style.SUCCESS("✓ SiteSettings initialized."))

        # 2. Brands
        brands_data = [
            ("Toyota", True),
            ("Honda", True),
            ("Nissan", True),
            ("Mitsubishi", True),
            ("Lexus", True),
            ("Mercedes-Benz", True),
            ("BMW", True),
            ("Audi", False),
            ("Hyundai", False),
            ("Kia", False),
            ("Mazda", False),
            ("Subaru", False),
            ("Land Rover", True),
            ("Suzuki", False),
        ]
        for idx, (b_name, is_feat) in enumerate(brands_data):
            Brand.objects.get_or_create(
                name=b_name,
                defaults={
                    "slug": slugify(b_name),
                    "is_featured": is_feat,
                    "sort_order": idx,
                    "description": f"Browse quality {b_name} vehicles available at Sinha Motors in Bangladesh.",
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(brands_data)} Brands verified/seeded.")
        )

        # 3. Body Types
        body_types_data = [
            ("Sedan", "car"),
            ("SUV", "car"),
            ("Hatchback", "car"),
            ("Microbus", "car"),
            ("Pickup", "car"),
            ("Coupe", "car"),
            ("Wagon", "car"),
        ]
        for idx, (bt_name, icon) in enumerate(body_types_data):
            BodyType.objects.get_or_create(
                name=bt_name,
                defaults={
                    "slug": slugify(bt_name),
                    "icon": icon,
                    "sort_order": idx,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(body_types_data)} Body Types verified/seeded.")
        )

        # 4. Features
        features_data = [
            ("ABS Brakes", "safety"),
            ("Airbags System", "safety"),
            ("Reverse Camera", "safety"),
            ("Sunroof / Moonroof", "comfort"),
            ("Leather Interior", "comfort"),
            ("Push Start", "comfort"),
            ("Keyless Entry", "comfort"),
            ("Climate Control AC", "comfort"),
            ("Navigation / Touchscreen", "tech"),
            ("Cruise Control", "tech"),
            ("Alloy Wheels", "exterior"),
            ("LED Headlights", "exterior"),
        ]
        for f_name, group in features_data:
            Feature.objects.get_or_create(
                name=f_name,
                defaults={
                    "slug": slugify(f_name),
                    "group": group,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(features_data)} Features verified/seeded.")
        )

        # 5. Value Props
        value_props_data = [
            (
                "shield-check",
                "Verified Documents",
                "100% authentic BRTA registration, duty, and auction sheets verified before delivery.",
            ),
            (
                "car",
                "Inspected Vehicles",
                "Every car passes a comprehensive multi-point mechanical, body, and electrical inspection.",
            ),
            (
                "gauge",
                "Transparent Pricing",
                "Competitive showroom pricing with no hidden charges or surprise documentation fees.",
            ),
            (
                "wrench",
                "After-Sales Support",
                "Guidance on scheduled servicing, genuine parts sourcing, and ownership transfers.",
            ),
        ]
        for idx, (icon, title, text) in enumerate(value_props_data):
            ValueProp.objects.get_or_create(
                title=title,
                defaults={
                    "icon": icon,
                    "text": text,
                    "sort_order": idx,
                    "is_active": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"✓ {len(value_props_data)} Value Props verified/seeded."
            )
        )

        # 6. Home Sections
        home_sections_data = [
            (
                "hero",
                "Hero Slideshow",
                "Sinha Motors",
                "Drive Your Next Chapter",
                0,
            ),
            (
                "quick_search",
                "Quick Search Bar",
                "Find Your Car",
                "Filter by brand, model, price, or body type",
                1,
            ),
            (
                "featured",
                "Featured Inventory",
                "Showroom Highlights",
                "Hand-picked luxury and reconditioned cars ready for immediate delivery",
                2,
            ),
            (
                "brands",
                "Browse by Brand",
                "Leading Marques",
                "Explore trusted Japanese and European automobile manufacturers",
                3,
            ),
            (
                "body_types",
                "Browse by Body Type",
                "Tailored to Your Lifestyle",
                "Find the ideal silhouette for city commutes or country highways",
                4,
            ),
            (
                "why_us",
                "Why Sinha Motors",
                "The Sinha Standard",
                "Hand-picked cars and honest paperwork for over a decade",
                5,
            ),
            (
                "stats",
                "Showroom Stats",
                "By the Numbers",
                "Our track record in Bangladeshi automobile retail",
                6,
            ),
            (
                "services",
                "Showroom Services",
                "Complete Automotive Solutions",
                "From purchase and pre-orders to trade-ins and registration",
                7,
            ),
            (
                "latest",
                "Latest Arrivals",
                "Fresh in Stock",
                "Recently imported reconditioned cars now on our showroom floor",
                8,
            ),
            (
                "testimonials",
                "Client Testimonials",
                "Owner Experiences",
                "Hear what distinguished drivers say about Sinha Motors",
                9,
            ),
            (
                "video",
                "Showroom Walkaround",
                "Video Spotlight",
                "Experience our Dhaka showroom and featured cars in motion",
                10,
            ),
            (
                "cta",
                "Ready to Drive?",
                "Contact Us Today",
                "Speak directly with our team on WhatsApp or visit our showroom",
                11,
            ),
        ]
        for key, title, eyebrow, subtitle, order in home_sections_data:
            HomeSection.objects.get_or_create(
                key=key,
                defaults={
                    "title": title,
                    "eyebrow": eyebrow,
                    "subtitle": subtitle,
                    "sort_order": order,
                    "is_active": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(
                f"✓ {len(home_sections_data)} Home Sections verified/seeded."
            )
        )

        # 7. Services
        services_data = [
            (
                "Buy a Car",
                "buy-a-car",
                "Browse our curated showroom of reconditioned and pre-owned vehicles with authentic paperwork.",
            ),
            (
                "Sell / Trade-in",
                "sell-your-car",
                "Receive a fair valuation and seamless trade-in process for your existing vehicle.",
            ),
            (
                "Finance Guidance",
                "car-financing",
                "Assistance with bank car loan applications and flexible installment plans.",
            ),
            (
                "Vehicle Inspection",
                "vehicle-inspection",
                "Detailed condition reports and auction sheet verifications for peace of mind.",
            ),
            (
                "Registration Support",
                "brta-registration",
                "End-to-end assistance with BRTA vehicle registration, fitness, and tax renewal.",
            ),
        ]
        for idx, (title, slug, summary) in enumerate(services_data):
            Service.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "summary": summary,
                    "body": summary,
                    "sort_order": idx,
                    "is_active": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(services_data)} Services verified/seeded.")
        )

        # 8. FAQs
        faqs_data = [
            (
                "Are all reconditioned cars imported from Japan?",
                "Yes, our reconditioned inventory is sourced directly from Japanese auction houses with authentic verifiable auction sheets.",
                "global",
            ),
            (
                "How can I verify the auction sheet and mileage?",
                "We provide original auction sheet verification for every imported vehicle so you can confirm authentic mileage and grade.",
                "global",
            ),
            (
                "How does vehicle valuation work when selling my car?",
                "You can submit your car details and photos via our Sell Your Car form or visit our showroom for an on-site physical appraisal.",
                "sell",
            ),
            (
                "What documents are required for a bank car loan?",
                "Typically you will need national ID (NID), bank statements for the past 6 months, salary or trade license documents, and TIN certificate.",
                "finance",
            ),
        ]
        for idx, (q, a, scope) in enumerate(faqs_data):
            FAQ.objects.get_or_create(
                question=q,
                defaults={
                    "answer": a,
                    "scope": scope,
                    "sort_order": idx,
                    "is_active": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(faqs_data)} FAQs verified/seeded.")
        )

        # 9. Legal Pages
        pages_data = [
            (
                "Privacy Policy",
                "privacy",
                """<p><em>Draft – review with a legal professional.</em></p>
<p>Sinha Motors values your privacy. This policy explains how we collect and protect your personal information when you contact us or browse our inventory.</p>
<h3>Information Collected</h3>
<p>We collect information you provide directly through our inquiry forms, including your name, phone number, email address, and vehicle valuation details.</p>
<h3>Usage</h3>
<p>Your details are used solely to reply to inquiries, schedule showroom test drives, and provide vehicle pricing via phone or WhatsApp.</p>""",
            ),
            (
                "Terms of Service",
                "terms",
                """<p><em>Draft – review with a legal professional.</em></p>
<p>Welcome to Sinha Motors. By browsing this website, you agree to these terms.</p>
<h3>Vehicle Pricing & Availability</h3>
<p>Vehicle specifications, prices, and availability are subject to prior sale and confirmation by our showroom sales team.</p>
<h3>Paperwork</h3>
<p>All sales contracts and registration transfers are executed in accordance with Bangladeshi law and BRTA regulations.</p>""",
            ),
        ]
        for title, slug, body in pages_data:
            Page.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "body": body,
                    "is_published": True,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(pages_data)} Legal Pages verified/seeded.")
        )

        # 10. Blog Categories & Posts
        cat_guide, _ = Category.objects.get_or_create(
            name="Buying Guides", defaults={"slug": "buying-guides"}
        )
        cat_market, _ = Category.objects.get_or_create(
            name="Market Insights", defaults={"slug": "market-insights"}
        )

        blog_posts = [
            (
                "How to Read Japanese Auction Sheets: A Buyer's Guide in Bangladesh",
                "how-to-read-japanese-auction-sheets",
                "Learn how auction grades from 3 to 6 and exterior/interior marks (A, B, C) reflect the true condition of reconditioned cars.",
                """Japanese auto auctions are regarded as the gold standard for transparency when buying reconditioned vehicles in Bangladesh. However, deciphering the auction sheet requires understanding the inspection symbols used by examiners at USS, TAA, and CAA.

### 1. Overall Vehicle Grade
The overall score is usually located in the top-right corner of the auction sheet:
- **Grade 5 or 6:** Pristine condition, virtually showroom-new with negligible mileage.
- **Grade 4.5:** Excellent condition with minor scratches or chips that are barely noticeable.
- **Grade 4.0:** Clean condition with standard wear consistent with age. Very popular for private imports in Bangladesh.
- **Grade 3.5:** Higher mileage or noticeable body touch-ups.
- **Grade R / RA:** Repaired vehicle (minor to major accident history). Always exercise caution.

### 2. Interior and Exterior Letter Grades
Below the number grade, you will find letter ratings:
- **A:** Near-flawless, original smell, clean upholstery.
- **B:** Standard clean interior with light, normal use.
- **C:** Noticeable stains, wear, or cigarette burns.

### 3. Body Diagram Symbols
The vehicle diagram shows specific defect codes:
- **A1, A2, A3:** Scratch depth (from hairline to deep).
- **U1, U2, U3:** Dent size.
- **W1, W2, W3:** Wave or previous paint repair quality.
- **XX:** Replaced panel.

At Sinha Motors, we verify every auction sheet directly from Japanese inspection databases before any vehicle enters our showroom. Ask our team for the original auction sheet for any car in our inventory.""",
                cat_guide,
                True,
            ),
            (
                "Hybrid vs Petrol in Dhaka Traffic: Which Car Saves More?",
                "hybrid-vs-petrol-dhaka-traffic",
                "Comparing fuel efficiency, regenerative braking in congestion, and battery maintenance in Bangladesh's climate.",
                """With stop-and-go congestion in Dhaka and fluctuating octane prices, selecting between a conventional petrol engine and a self-charging hybrid (HEV) has become a primary decision for Bangladeshi car buyers.

### City Mileage Realities
In standard Dhaka commuting (averaging 15–20 km/h), conventional 1500cc petrol cars typically achieve 8 to 11 km/L.
In contrast, vehicles equipped with Toyota's Hybrid Synergy Drive or Honda's e:HEV frequently yield 16 to 22 km/L in identical traffic conditions. The electric motor powers acceleration from dead stops, eliminating engine idling at traffic signals.

### Braking and Maintenance
Regenerative braking in hybrids captures kinetic energy during deceleration, significantly extending brake pad lifespan compared to conventional cars that experience rapid pad wear in urban traffic.

### Heat and Battery Longevity
Modern hybrid nickel-metal hydride and lithium-ion battery packs include dedicated cooling fans. Regular cleaning of the battery cooling duct guarantees trouble-free operation exceeding 8 to 10 years in Bangladesh's humid climate.

Visit Sinha Motors to test-drive both hybrid and petrol models back-to-back and see the difference firsthand.""",
                cat_market,
                True,
            ),
        ]

        for p_title, p_slug, p_excerpt, p_body, p_cat, p_pub in blog_posts:
            Post.objects.get_or_create(
                slug=p_slug,
                defaults={
                    "title": p_title,
                    "excerpt": p_excerpt,
                    "body": p_body,
                    "category": p_cat,
                    "is_published": p_pub,
                },
            )
        self.stdout.write(
            self.style.SUCCESS(f"✓ {len(blog_posts)} Blog Posts verified/seeded.")
        )

        self.stdout.write(
            self.style.SUCCESS(
                "\n🎉 Full showroom site foundation successfully seeded!"
            )
        )
