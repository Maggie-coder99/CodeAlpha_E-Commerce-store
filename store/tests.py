from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product


class ShopEaseWorkflowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Books")
        self.product = Product.objects.create(
            category=self.category,
            name="Test Journal",
            description="A useful journal for everyday notes.",
            price=Decimal("500.00"),
            stock=5,
        )

    def test_registration_login_and_logout(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "shopper",
                "email": "shopper@example.com",
                "password1": "StrongPass!9274",
                "password2": "StrongPass!9274",
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.assertTrue(User.objects.filter(username="shopper").exists())
        self.assertTrue("_auth_user_id" in self.client.session)
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(
            reverse("login"), {"username": "shopper", "password": "StrongPass!9274"}
        )
        self.assertRedirects(response, reverse("home"))
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_search_category_details_and_cart_updates(self):
        response = self.client.get(reverse("product_list"), {"q": "journal", "category": "books"})
        self.assertContains(response, self.product.name)
        self.assertContains(self.client.get(reverse("product_detail", args=[self.product.slug])), self.product.name)

        response = self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2}
        )
        self.assertRedirects(response, reverse("cart"))
        self.assertContains(self.client.get(reverse("cart")), "Test Journal")
        self.client.post(reverse("update_cart", args=[self.product.pk]), {"quantity": 3})
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 3)
        self.client.post(reverse("remove_from_cart", args=[self.product.pk]))
        self.assertNotIn(str(self.product.pk), self.client.session["cart"])
        rejected = self.client.post(
            reverse("add_to_cart", args=[self.product.pk]), {"quantity": 6}
        )
        self.assertRedirects(rejected, reverse("product_detail", args=[self.product.slug]))
        self.assertNotIn(str(self.product.pk), self.client.session.get("cart", {}))

    def test_checkout_stock_reduction_and_private_order_history(self):
        user = User.objects.create_user(username="buyer", password="StrongPass!9274", email="buyer@example.com")
        self.client.force_login(user)
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2})
        data = {
            "full_name": "Shopper Example",
            "email": "buyer@example.com",
            "delivery_address": "12 Example Road, Bengaluru, Karnataka",
        }
        response = self.client.post(reverse("checkout"), data)
        order = Order.objects.get(user=user)
        self.assertRedirects(response, reverse("order_success", args=[order.pk]))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(order.total_amount, Decimal("1000.00"))
        self.assertEqual(order.items.get().product_name, self.product.name)
        self.assertEqual(self.client.session["cart"], {})
        self.assertContains(self.client.get(reverse("orders")), f"#{order.pk}")

        other_user = User.objects.create_user(username="other", password="StrongPass!9274")
        self.client.force_login(other_user)
        self.assertEqual(
            self.client.get(reverse("order_success", args=[order.pk])).status_code, 404
        )

    def test_checkout_rejects_stale_cart_stock_without_creating_order(self):
        user = User.objects.create_user(username="buyer", password="StrongPass!9274")
        self.client.force_login(user)
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 4})
        self.product.stock = 2
        self.product.save()
        response = self.client.post(
            reverse("checkout"),
            {
                "full_name": "Shopper Example",
                "email": "buyer@example.com",
                "delivery_address": "12 Example Road, Bengaluru, Karnataka",
            },
        )
        self.assertRedirects(response, reverse("cart"))
        self.assertFalse(Order.objects.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 2)

    def test_admin_catalog_and_orders_are_registered(self):
        admin = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="StrongPass!9274",
        )
        self.client.force_login(admin)
        for route_name in (
            "admin:store_category_changelist",
            "admin:store_product_changelist",
            "admin:store_order_changelist",
        ):
            with self.subTest(route=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 200)
