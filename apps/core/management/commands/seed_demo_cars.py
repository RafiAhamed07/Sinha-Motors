import io
import random
from decimal import Decimal

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from PIL import Image, ImageDraw

from apps.core.services.image_pipeline import process_image_file
from apps.inventory.models import BodyType, Brand, Car, CarImage, CarModel, Feature


def create_demo_placeholder_image(
    car_title: str,
    photo_index: int,
    base_color: tuple[int, int, int],
) -> io.BytesIO:
    """Generate a clean, professional placeholder image with gradient and label."""
    width, height = 1200, 900
    img = Image.new("RGB", (width, height), color=base_color)
    draw = ImageDraw.Draw(img)

    # Draw dark overlay vignette / border
    border_color = (
        max(0, base_color[0] - 25),
        max(0, base_color[1] - 25),
        max(0, base_color[2] - 25),
    )
    draw.rectangle([20, 20, width - 20, height - 20], outline=border_color, width=4)

    # Subtle grid accent lines
    for y in range(100, height, 150):
        draw.line([(30, y), (width - 30, y)], fill=border_color, width=1)

    # Text banner
    text_label = f"DEMO SPECIMEN - {car_title.upper()} - PHOTO {photo_index}"
    draw.text((60, height - 80), text_label, fill=(225, 15, 26))
    draw.text((60, height - 55), "SINHA MOTORS DEMO INVENTORY", fill=(184, 186, 194))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    buf.seek(0)
    return buf


class Command(BaseCommand):
    help = "Seed >= 6 realistic demo cars flagged with is_demo=True and generated gallery images."

    def handle(self, *args, **options):
        # Ensure base data is present
        toyota, _ = Brand.objects.get_or_create(
            name="Toyota", defaults={"slug": "toyota"}
        )
        honda, _ = Brand.objects.get_or_create(name="Honda", defaults={"slug": "honda"})
        lexus, _ = Brand.objects.get_or_create(name="Lexus", defaults={"slug": "lexus"})
        nissan, _ = Brand.objects.get_or_create(
            name="Nissan", defaults={"slug": "nissan"}
        )
        mercedes, _ = Brand.objects.get_or_create(
            name="Mercedes-Benz", defaults={"slug": "mercedes-benz"}
        )

        # Models
        harrier, _ = CarModel.objects.get_or_create(brand=toyota, name="Harrier")
        prado, _ = CarModel.objects.get_or_create(
            brand=toyota, name="Land Cruiser Prado"
        )
        allion, _ = CarModel.objects.get_or_create(brand=toyota, name="Allion")
        vezel, _ = CarModel.objects.get_or_create(brand=honda, name="Vezel")
        rx450, _ = CarModel.objects.get_or_create(brand=lexus, name="RX450h")
        x_trail, _ = CarModel.objects.get_or_create(brand=nissan, name="X-Trail")
        c_class, _ = CarModel.objects.get_or_create(
            brand=mercedes, name="C200 AMG Line"
        )

        # Body types
        suv = BodyType.objects.filter(slug="suv").first() or BodyType.objects.create(
            name="SUV", slug="suv"
        )
        sedan = BodyType.objects.filter(
            slug="sedan"
        ).first() or BodyType.objects.create(name="Sedan", slug="sedan")

        all_features = list(Feature.objects.all())

        demo_car_specs = [
            {
                "brand": toyota,
                "model": harrier,
                "trim": "Z Leather Package",
                "year": 2021,
                "body_type": suv,
                "price": Decimal("8450000.00"),
                "condition": "reconditioned",
                "status": "available",
                "mileage": 28400,
                "fuel": "hybrid",
                "transmission": "cvt",
                "engine_cc": 2487,
                "power_hp": 219,
                "drive": "awd",
                "color_ext": "Pearl White",
                "color_int": "Black Leather",
                "seats": 5,
                "auction_grade": "4.5",
                "color_rgb": (28, 30, 36),
                "is_featured": True,
            },
            {
                "brand": toyota,
                "model": prado,
                "trim": "TX L-Package",
                "year": 2020,
                "body_type": suv,
                "price": Decimal("14800000.00"),
                "condition": "reconditioned",
                "status": "available",
                "mileage": 34100,
                "fuel": "octane",
                "transmission": "automatic",
                "engine_cc": 2693,
                "power_hp": 163,
                "drive": "4wd",
                "color_ext": "Attitude Black",
                "color_int": "Beige Leather",
                "seats": 7,
                "auction_grade": "5.0",
                "color_rgb": (18, 18, 22),
                "is_featured": True,
            },
            {
                "brand": lexus,
                "model": rx450,
                "trim": "F-Sport AWD",
                "year": 2022,
                "body_type": suv,
                "price": Decimal("16500000.00"),
                "condition": "reconditioned",
                "status": "available",
                "mileage": 19500,
                "fuel": "hybrid",
                "transmission": "cvt",
                "engine_cc": 3456,
                "power_hp": 308,
                "drive": "awd",
                "color_ext": "Sonic Titanium",
                "color_int": "Circuit Red",
                "seats": 5,
                "auction_grade": "5.0",
                "color_rgb": (34, 32, 38),
                "is_featured": True,
            },
            {
                "brand": honda,
                "model": vezel,
                "trim": "e:HEV Z",
                "year": 2021,
                "body_type": suv,
                "price": Decimal("4650000.00"),
                "condition": "reconditioned",
                "status": "available",
                "mileage": 22000,
                "fuel": "hybrid",
                "transmission": "cvt",
                "engine_cc": 1496,
                "power_hp": 131,
                "drive": "fwd",
                "color_ext": "Sand Khaki Pearl",
                "color_int": "Black",
                "seats": 5,
                "auction_grade": "4.5",
                "color_rgb": (25, 29, 26),
                "is_featured": False,
            },
            {
                "brand": toyota,
                "model": allion,
                "trim": "A15 G-Plus",
                "year": 2019,
                "body_type": sedan,
                "price": Decimal("3650000.00"),
                "condition": "used",
                "status": "available",
                "mileage": 42000,
                "fuel": "octane",
                "transmission": "cvt",
                "engine_cc": 1496,
                "power_hp": 109,
                "drive": "fwd",
                "color_ext": "Silver Metallic",
                "color_int": "Grey Fabric",
                "seats": 5,
                "auction_grade": "4.0",
                "color_rgb": (30, 32, 35),
                "is_featured": False,
            },
            {
                "brand": nissan,
                "model": x_trail,
                "trim": "20Xi e-4ORCE",
                "year": 2022,
                "body_type": suv,
                "price": Decimal("6850000.00"),
                "condition": "reconditioned",
                "status": "reserved",
                "mileage": 14200,
                "fuel": "hybrid",
                "transmission": "automatic",
                "engine_cc": 1497,
                "power_hp": 204,
                "drive": "awd",
                "color_ext": "Diamond Black",
                "color_int": "Tan Leather",
                "seats": 5,
                "auction_grade": "5.0",
                "color_rgb": (20, 22, 24),
                "is_featured": False,
            },
            {
                "brand": mercedes,
                "model": c_class,
                "trim": "AMG Line Premium",
                "year": 2021,
                "body_type": sedan,
                "price": Decimal("11200000.00"),
                "condition": "used",
                "status": "sold",
                "mileage": 28000,
                "fuel": "octane",
                "transmission": "automatic",
                "engine_cc": 1496,
                "power_hp": 204,
                "drive": "rwd",
                "color_ext": "Selenite Grey",
                "color_int": "Black Artico",
                "seats": 5,
                "auction_grade": "4.5",
                "color_rgb": (26, 26, 28),
                "is_featured": False,
            },
        ]

        created_count = 0
        for data in demo_car_specs:
            title = f"{data['year']} {data['brand'].name} {data['model'].name} {data['trim']}".strip()
            slug_base = slugify(
                f"demo-{data['year']}-{data['brand'].name}-{data['model'].name}-{data['trim']}"
            )

            car, created = Car.objects.get_or_create(
                slug=slug_base,
                defaults={
                    "title": title,
                    "brand": data["brand"],
                    "model": data["model"],
                    "trim": data["trim"],
                    "year": data["year"],
                    "body_type": data["body_type"],
                    "price_bdt": data["price"],
                    "price_note": "Negotiable",
                    "condition": data["condition"],
                    "status": data["status"],
                    "mileage_km": data["mileage"],
                    "fuel": data["fuel"],
                    "transmission": data["transmission"],
                    "engine_cc": data["engine_cc"],
                    "power_hp": data["power_hp"],
                    "drive": data["drive"],
                    "color_exterior": data["color_ext"],
                    "color_interior": data["color_int"],
                    "seats": data["seats"],
                    "auction_grade": data["auction_grade"],
                    "short_description": f"Immaculate {data['year']} {data['brand'].name} {data['model'].name} in {data['color_ext']}. Verified Japanese auction sheet.",
                    "description": f"Presenting this superb condition {title}. Featuring authentic verified documentation, showroom appraisal, original {data['auction_grade']} auction grade, and premium {data['color_int']} interior.",
                    "is_published": True,
                    "is_featured": data["is_featured"],
                    "is_new_arrival": (data["status"] == "available"),
                    "is_demo": True,
                },
            )

            if created and all_features:
                car.features.set(random.sample(all_features, min(6, len(all_features))))

            # Create 4 to 6 gallery images with generated demo placeholders
            if created or car.images.count() == 0:
                num_photos = 5
                for p_idx in range(1, num_photos + 1):
                    is_cover = p_idx == 1
                    img_buf = create_demo_placeholder_image(
                        car.title, p_idx, data["color_rgb"]
                    )
                    file_name = f"demo_{car.slug}_{p_idx}.jpg"

                    car_img = CarImage(
                        car=car,
                        alt=f"{car.title} – Photo {p_idx}",
                        is_cover=is_cover,
                        sort_order=p_idx,
                    )
                    car_img.image.save(
                        f"cars/demo/{file_name}",
                        ContentFile(img_buf.getvalue()),
                        save=False,
                    )
                    car_img.save()

                    try:
                        processed = process_image_file(
                            car_img.image,
                            target_folder="cars/demo",
                            slug_hint=f"{car.slug}-{p_idx}",
                        )
                        if processed:
                            car_img.width = processed["width"]
                            car_img.height = processed["height"]
                            car_img.placeholder = processed["placeholder"]
                            car_img.renditions = processed["renditions"]
                            car_img.save(
                                update_fields=[
                                    "width",
                                    "height",
                                    "placeholder",
                                    "renditions",
                                ]
                            )
                    except Exception:
                        pass

            created_count += 1
            self.stdout.write(
                self.style.SUCCESS(f"✓ Seeded demo car: {title} (is_demo=True)")
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"\n🎉 Successfully seeded {created_count} realistic demo cars with full specs & galleries."
            )
        )
