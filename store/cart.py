from decimal import Decimal

from .models import Product


class Cart:
    SESSION_KEY = "cart"

    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(self.SESSION_KEY, {})

    def save(self):
        self.session[self.SESSION_KEY] = self.items
        self.session.modified = True

    @property
    def item_count(self):
        return sum(int(quantity) for quantity in self.items.values())

    def add(self, product, quantity=1):
        current = int(self.items.get(str(product.pk), 0))
        if not product.availability or quantity < 1 or current + quantity > product.stock:
            raise ValueError("The requested quantity is not available.")
        self.items[str(product.pk)] = current + quantity
        self.save()

    def set_quantity(self, product_id, quantity):
        product = Product.objects.get(pk=product_id)
        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")
        if quantity == 0:
            self.remove(product_id)
        elif not product.availability or quantity > product.stock:
            raise ValueError("The requested quantity is not available.")
        else:
            self.items[str(product_id)] = quantity
            self.save()

    def remove(self, product_id):
        self.items.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.items = {}
        self.save()

    def get_lines(self):
        products = Product.objects.filter(pk__in=self.items.keys()).select_related("category")
        lines = []
        valid_items = {}
        for product in products:
            quantity = int(self.items[str(product.pk)])
            if quantity > 0:
                valid_items[str(product.pk)] = quantity
                lines.append(
                    {
                        "product": product,
                        "quantity": quantity,
                        "line_total": product.price * quantity,
                    }
                )
        if valid_items != self.items:
            self.items = valid_items
            self.save()
        return lines

    @property
    def subtotal(self):
        return sum((line["line_total"] for line in self.get_lines()), Decimal("0.00"))
