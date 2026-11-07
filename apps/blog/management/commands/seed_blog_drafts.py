from django.core.management.base import BaseCommand

from apps.blog.models import Category, Post


class Command(BaseCommand):
    help = "Seed initial SEO draft blog posts (flagged as draft is_published=False) for Sinha Motors."

    def handle(self, *args, **options):
        # 1. Categories
        cat_guide, _ = Category.objects.get_or_create(
            name="Buyer Guide", defaults={"slug": "buyer-guide"}
        )
        cat_auction, _ = Category.objects.get_or_create(
            name="Auction & Quality", defaults={"slug": "auction-and-quality"}
        )
        cat_legal, _ = Category.objects.get_or_create(
            name="Registration & Legal", defaults={"slug": "registration-and-legal"}
        )
        cat_tech, _ = Category.objects.get_or_create(
            name="Technology & Fuel", defaults={"slug": "technology-and-fuel"}
        )
        cat_finance, _ = Category.objects.get_or_create(
            name="Car Finance", defaults={"slug": "car-finance"}
        )

        posts_data = [
            {
                "title": "How to buy a reconditioned car in Bangladesh",
                "slug": "how-to-buy-a-reconditioned-car-in-bangladesh",
                "category": cat_guide,
                "excerpt": (
                    "A complete roadmap for Bangladeshi buyers navigating Japanese reconditioned car imports, "
                    "Dhaka showroom inventories, auction sheets, and port clearance."
                ),
                "body": (
                    "Purchasing a Japanese reconditioned car is one of the most popular and value-driven choices "
                    "for car buyers in Bangladesh. With models from Toyota, Honda, and Nissan dominating Dhaka's streets, "
                    "understanding the import cycle and valuation process is crucial before making a commitment.\n\n"
                    "### 1. Understanding Reconditioned vs Used\n"
                    "In Bangladesh, a 'reconditioned' car refers to a vehicle driven in Japan (typically for 3 to 5 years), "
                    "inspected through Japanese auto auctions (USS, TAA, CAA, etc.), and shipped directly to Chittagong or Mongla Port. "
                    "Unlike locally used cars, these vehicles have strict odometer verification and documented maintenance histories.\n\n"
                    "### 2. The Golden Rule: Verify the Auction Sheet\n"
                    "Never purchase a reconditioned vehicle without verifying its Japanese auction sheet. "
                    "A legitimate auction sheet documents:\n"
                    "- Genuine auction grade (ranging from Grade 3.5 to Grade 5 or S)\n"
                    "- Actual odometer reading at the time of Japanese bidding\n"
                    "- Interior/exterior ratings (A, B, C) and panel replacements (W1, W2, XX markings)\n\n"
                    "At Sinha Motors, our team provides online verification for every car so you know exactly what was bid on in Tokyo or Osaka.\n\n"
                    "### 3. Calculating the Total On-Road Cost\n"
                    "Beyond the showroom price, account for BRTA registration, supplementary advance income tax (AIT), "
                    "fitness certificates, and comprehensive insurance. Ensure the showroom handles the complete BRTA clearance."
                ),
                "author_name": "Sinha Motors Editorial",
            },
            {
                "title": "Understanding auction grades",
                "slug": "understanding-auction-grades",
                "category": cat_auction,
                "excerpt": (
                    "Decode Japanese auction sheets: learn what Grade 5, 4.5, 4, 3.5, and R mean, "
                    "and how to detect fake or altered auction sheets in Bangladesh."
                ),
                "body": (
                    "When browsing Japanese reconditioned cars in Dhaka showrooms, the 'Auction Grade' is the single "
                    "most authoritative indicator of a vehicle's mechanical and cosmetic condition.\n\n"
                    "### Auction Grade Breakdown\n"
                    "- **Grade S / 6:** Practically brand-new vehicle with less than a few thousand kilometers.\n"
                    "- **Grade 5:** Exceptional condition, minimal mileage (under 30,000 km), no body damage.\n"
                    "- **Grade 4.5:** Very high grade with minor wear normal for its age. One of the best balance points of price and condition.\n"
                    "- **Grade 4.0:** Clean condition with slight scratches, stone chips, or minor interior blemishes. Mechanically sound.\n"
                    "- **Grade 3.5:** High mileage or visible scratches/dents that may require repainting or denting.\n"
                    "- **Grade R / RA / A:** Accident history, repaired chassis panels, or modified body. Requires thorough mechanical check.\n\n"
                    "### Interior & Exterior Sub-Grades\n"
                    "In addition to the overall grade, Japanese inspectors assign letter grades (A, B, C, D) for the cabin "
                    "and exterior body. Always cross-check the chassis number on official verification portals before paying a token deposit."
                ),
                "author_name": "Sinha Motors Editorial",
            },
            {
                "title": "Car registration & tax guide (BRTA)",
                "slug": "car-registration-and-tax-guide-brta",
                "category": cat_legal,
                "excerpt": (
                    "Everything you need to know about Bangladesh Road Transport Authority (BRTA) registration fees, "
                    "Advance Income Tax (AIT), fitness renewal, and digital smart registration cards."
                ),
                "body": (
                    "Registering a newly imported reconditioned car or transferring ownership of a pre-owned vehicle in Bangladesh "
                    "requires filing through the Bangladesh Road Transport Authority (BRTA).\n\n"
                    "### Key Components of BRTA Fees\n"
                    "1. **Registration Fee:** Determined based on cubic capacity (CC) — typically 1500cc, 1800cc, 2000cc, or above.\n"
                    "2. **Advance Income Tax (AIT):** Annual tax levied by NBR on private passenger vehicles. 1500cc cars incur ৳25,000 annually, "
                    "scaling upwards for 2000cc and luxury SUVs.\n"
                    "3. **Digital Registration Plate & RFID Tag:** Issued upon physical vehicle inspection at BRTA circles (Mirpur, Ekuria, etc.).\n"
                    "4. **Smart Card Driving & Registration:** Biometric chip-embedded ownership document.\n\n"
                    "*Note: BRTA tax tariffs and NBR supplementary duties are subject to National Budget updates. Sinha Motors staff handles complete client registration documentation.*"
                ),
                "author_name": "Sinha Motors Editorial",
            },
            {
                "title": "Hybrid vs petrol: what suits Dhaka traffic",
                "slug": "hybrid-vs-petrol-what-suits-dhaka-traffic",
                "category": cat_tech,
                "excerpt": (
                    "Comparing fuel efficiency, battery replacement longevity, and stop-and-go performance "
                    "between Japanese hybrids and conventional petrol engines in congested Dhaka commutes."
                ),
                "body": (
                    "With bumper-to-bumper traffic along Dhaka's major corridors (Gulshan, Airport Road, Mohakhali, Mirpur), "
                    "engine idling in conventional petrol cars burns excessive fuel without moving.\n\n"
                    "### Why Hybrids Excel in Stop-and-Go Traffic\n"
                    "Japanese full hybrids (such as Toyota's Synergy Drive in the Prius, Axio, Fielder, and Vezel Hybrid) "
                    "shut down the combustion engine when stationary or creeping below 20-30 km/h. "
                    "The electric motor drives low-speed motion, delivering phenomenal economy (14–18 km/L in city traffic vs 7–9 km/L on petrol).\n\n"
                    "### Battery Life & Maintenance in Bangladesh\n"
                    "Modern nickel-metal hydride (NiMH) and lithium-ion traction batteries in Japanese imports last 8 to 12 years. "
                    "Specialized hybrid repair centers in Dhaka now offer module-level reconditioning and complete battery pack replacement at affordable costs."
                ),
                "author_name": "Sinha Motors Editorial",
            },
            {
                "title": "Pre-purchase inspection checklist",
                "slug": "pre-purchase-inspection-checklist",
                "category": cat_guide,
                "excerpt": (
                    "A step-by-step 20-point checklist to inspect before buying any reconditioned or used vehicle in Dhaka: "
                    "engine diagnostics, chassis alignment, AC performance, and paperwork."
                ),
                "body": (
                    "Before handing over token money or signing ownership documents, follow this essential pre-purchase inspection checklist:\n\n"
                    "### 1. Paperwork & Verification\n"
                    "- Japanese Export Certificate (match chassis number and export date)\n"
                    "- Japanese Auction Sheet (check genuine odometer and damage codes)\n"
                    "- Bill of Lading & Customs assessment papers\n\n"
                    "### 2. Under the Hood & Powertrain\n"
                    "- Cold start sound: listen for chain rattle or irregular idling\n"
                    "- Engine oil condition: look for milky sludge (head gasket warning) or burnt smell\n"
                    "- Transmission engagement: smooth shifts between P, R, N, and D without clunking\n\n"
                    "### 3. Body & Chassis Integrity\n"
                    "- Check factory spot welds along the apron, pillars, and boot floor\n"
                    "- Look for overspray along door rubbers or inconsistent panel gaps"
                ),
                "author_name": "Sinha Motors Editorial",
            },
            {
                "title": "Car loan basics",
                "slug": "car-loan-basics",
                "category": cat_finance,
                "excerpt": (
                    "Guide to commercial bank and NBFI auto loans in Bangladesh: interest rates, down payments, "
                    "debt-burden ratio (DBR), and required salary documentation."
                ),
                "body": (
                    "Financing your dream car through auto loans has become accessible in Bangladesh, with leading banks "
                    "and non-bank financial institutions (NBFIs) offering up to 50% financing for reconditioned and new vehicles.\n\n"
                    "### Loan Eligibility Criteria\n"
                    "- **Salaried Professionals:** Minimum gross monthly salary of ৳40,000 to ৳50,000, 6 months bank statements, and salary certificates.\n"
                    "- **Business Owners:** Minimum 2 years of business operation, trade license, e-TIN, and 1-year company bank statements.\n\n"
                    "### Loan Terms & Down Payment\n"
                    "Bangladesh Bank regulations currently permit up to 50% vehicle financing (down payment of 50%). "
                    "Loan tenures generally range from 12 to 60 months with equal monthly installments (EMI).\n\n"
                    "*Use the Sinha Motors online EMI calculator on any car listing to estimate your monthly commitment.*"
                ),
                "author_name": "Sinha Motors Editorial",
            },
        ]

        count = 0
        for item in posts_data:
            post, created = Post.objects.get_or_create(
                slug=item["slug"],
                defaults={
                    "title": item["title"],
                    "category": item["category"],
                    "excerpt": item["excerpt"],
                    "body": item["body"],
                    "author_name": item["author_name"],
                    "is_published": False,  # Flagged as draft as required!
                },
            )
            if created:
                count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"Created draft post: '{post.title}'")
                )
            else:
                self.stdout.write(
                    self.style.NOTICE(f"Draft post already exists: '{post.title}'")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded {count} draft blog posts (all marked as draft: is_published=False)."
            )
        )
