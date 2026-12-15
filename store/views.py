from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegistrationForm
from .models import Category, Order, OrderItem, Product


def home(request):
    categories = Category.objects.all()
    featured_products = Product.objects.filter(availability=True, stock__gt=0).select_related(
        "category"
    )[:8]
    latest_products = Product.objects.filter(availability=True, stock__gt=0).select_related(
        "category"
    ).order_by("-created_at")[:8]
    return render(
        request,
        "store/home.html",
        {
            "categories": categories,
            "featured_products": featured_products,
            "latest_products": latest_products,
        },
    )


def product_list(request):
    products = Product.objects.filter(availability=True, stock__gt=0).select_related("category")
    query = request.GET.get("q", "").strip()
    selected_category = request.GET.get("category", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query)
        )
    if selected_category:
        products = products.filter(category__slug=selected_category)
    return render(
        request,
        "store/product_list.html",
        {
            "products": products,
            "categories": Category.objects.all(),
            "query": query,
            "selected_category": selected_category,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    return render(request, "store/product_detail.html", {"product": product})


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    try:
        quantity = int(request.POST.get("quantity", "1"))
        Cart(request).add(product, quantity)
    except (ValueError, TypeError):
        messages.error(request, "That quantity is invalid or exceeds available stock.")
        return redirect("product_detail", slug=product.slug)
    messages.success(request, f"{product.name} added to your cart.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("cart")


def cart_detail(request):
    cart = Cart(request)
    lines = cart.get_lines()
    return render(
        request,
        "store/cart.html",
        {"lines": lines, "subtotal": sum((line["line_total"] for line in lines), Decimal("0.00"))},
    )


@require_POST
def update_cart(request, product_id):
    quantity_value = request.POST.get("quantity", "")
    try:
        quantity = int(quantity_value)
        Cart(request).set_quantity(product_id, quantity)
    except Product.DoesNotExist:
        Cart(request).remove(product_id)
        messages.info(request, "That product is no longer available and was removed.")
        return redirect("cart")
    except (ValueError, TypeError):
        messages.error(request, "Please choose a valid quantity within the available stock.")
        return redirect("cart")
    messages.success(request, "Your cart was updated.")
    return redirect("cart")


@require_POST
def remove_from_cart(request, product_id):
    Cart(request).remove(product_id)
    messages.success(request, "Item removed from your cart.")
    return redirect("cart")


@login_required
def checkout(request):
    cart = Cart(request)
    lines = cart.get_lines()
    if not lines:
        messages.info(request, "Your cart is empty. Add a product before checking out.")
        return redirect("cart")

    form = CheckoutForm(request.POST or None, initial={"email": request.user.email})
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                # Locking is effective on databases that support row-level locks; stock is
                # checked again inside the transaction for SQLite development installs.
                locked_lines = []
                total = Decimal("0.00")
                for line in lines:
                    product = Product.objects.select_for_update().get(pk=line["product"].pk)
                    quantity = line["quantity"]
                    if not product.availability or product.stock < quantity:
                        raise ValueError(f"Only {product.stock} of {product.name} remain in stock.")
                    locked_lines.append((product, quantity))
                    total += product.price * quantity

                order = form.save(commit=False)
                order.user = request.user
                order.total_amount = total
                order.save()
                for product, quantity in locked_lines:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.price,
                        quantity=quantity,
                    )
                    product.stock -= quantity
                    product.availability = product.stock > 0
                    product.save(update_fields=["stock", "availability"])
        except Product.DoesNotExist:
            messages.error(request, "A product in your cart is no longer available.")
            return redirect("cart")
        except ValueError as exc:
            messages.error(request, str(exc))
            return redirect("cart")

        cart.clear()
        return redirect("order_success", order_id=order.pk)

    return render(
        request,
        "store/checkout.html",
        {"form": form, "lines": lines, "subtotal": sum((line["line_total"] for line in lines), Decimal("0.00"))},
    )


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=order_id, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items")
    return render(request, "store/orders.html", {"orders": orders})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to ShopEase! Your account is ready.")
        return redirect("home")
    return render(request, "store/register.html", {"form": form})
