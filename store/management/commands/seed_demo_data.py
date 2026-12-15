from decimal import Decimal

from django.core.management.base import BaseCommand

from store.models import Category, Product


PRODUCTS = [
    ("Electronics", "wireless-headphones", "Wireless Noise-Cancelling Headphones", "Rich sound, soft ear cushions and all-day battery life for work or travel.", "3499.00", 18),
    ("Electronics", "smart-watch", "Smart Fitness Watch", "Track your activity, heart rate and sleep with a bright, easy-to-read display.", "2799.00", 24),
    ("Fashion", "linen-shirt", "Classic Linen Shirt", "A breathable, relaxed-fit linen blend for effortless everyday style.", "1499.00", 30),
    ("Fashion", "everyday-sneakers", "Everyday Canvas Sneakers", "Lightweight, comfortable canvas sneakers with a flexible rubber sole.", "1899.00", 16),
    ("Accessories", "minimalist-watch", "Minimalist Wristwatch", "A timeless dial and comfortable strap make this an easy everyday favourite.", "2299.00", 12),
    ("Accessories", "leather-wallet", "Classic Leather Wallet", "A compact wallet with thoughtfully arranged card slots and a soft finish.", "999.00", 20),
    ("Home and Living", "ceramic-planter", "Hand-finished Ceramic Planter", "Bring a little greenery indoors with this durable, softly textured planter.", "799.00", 25),
    ("Home and Living", "desk-lamp", "Adjustable Desk Lamp", "A warm, focused glow and an adjustable arm for work, reading and study.", "1599.00", 14),
    ("Books", "creative-habits", "The Creative Habit Journal", "A guided journal with simple prompts to build a consistent creative practice.", "599.00", 40),
    ("Books", "mindful-mornings", "Mindful Mornings", "A practical, welcoming guide to creating calmer and more intentional routines.", "449.00", 32),
    ("Beauty", "botanical-face-serum", "Botanical Glow Face Serum", "A lightweight daily serum formulated to leave skin feeling soft and hydrated.", "899.00", 22),
    ("Beauty", "everyday-skincare-set", "Everyday Skincare Set", "A gentle three-step routine for fresh, comfortable skin every day.", "1299.00", 15),
]


class Command(BaseCommand):
    help = "Create the six ShopEase categories and twelve demo products."

    def handle(self, *args, **options):
        category_names = sorted({row[0] for row in PRODUCTS})
        categories = {}
        for name in category_names:
            category, _ = Category.objects.get_or_create(name=name)
            categories[name] = category

        created = 0
        for category_name, slug, name, description, price, stock in PRODUCTS:
            _, was_created = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "category": categories[category_name],
                    "name": name,
                    "description": description,
                    "price": Decimal(price),
                    "stock": stock,
                    "availability": True,
                },
            )
            created += int(was_created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Demo catalog ready: {len(categories)} categories, "
                f"{len(PRODUCTS)} products ({created} newly created)."
            )
        )
