# ShopEase

**Everything you love, all in one place.**

ShopEase is a responsive, full-stack demonstration store built with Django, Django templates, vanilla JavaScript, CSS, and SQLite. It includes a real product catalog, registration and login, a session-backed shopping bag, transactional checkout, stock updates, private order history, and a manageable Django admin.

## Features

- Six database-backed categories: Electronics, Fashion, Accessories, Home and Living, Books, and Beauty.
- Product search, category filtering, product details, stock information, and image uploads.
- Responsive storefront with custom product-card illustrations when no photo has been uploaded.
- Django registration, secure password hashing, login, logout, and authenticated order/checkout pages.
- Session-backed cart with quantity limits and stock validation.
- Checkout saves orders and item price/name snapshots in a database transaction, then reduces inventory.
- Customers can only access their own order history and confirmation pages.
- Django admin for categories, catalog, stock, and order status management.
- `seed_demo_data` command for six categories and twelve sample products.
- Focused Django tests for account workflows, browsing, cart changes, checkout, inventory, and order privacy.

## Requirements

- Windows 10/11
- Python 3.10–3.13 (Python 3.12 recommended)
- Internet access for the initial package install and optional Google Fonts; the application itself does not depend on a remote service.

## Run in VS Code on Windows

Open the project folder in VS Code, then open **Terminal → New Terminal** (PowerShell).

### 1. Check Python

Install Python from [python.org](https://www.python.org/downloads/) and enable **Add Python to PATH** during installation. In a new VS Code terminal:

```powershell
py -3.12 --version
```

If `py` is not available but `python` is, use `python` instead of `py -3.12` in the commands below.

### 2. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, allow local scripts for your Windows user and activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Django

The checked-in settings use SQLite, local media uploads, and a development-only secret key, so no additional configuration is needed to run locally. Keep `DEBUG=True` only for local development. Before deploying, set a private `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and `DJANGO_ALLOWED_HOSTS` in the hosting environment; never commit production secrets.

For a local PowerShell session, optional settings can be supplied like this:

```powershell
$env:DJANGO_DEBUG = "True"
$env:DJANGO_ALLOWED_HOSTS = "127.0.0.1,localhost"
```

### 5. Create and apply database migrations

The initial migration is included. These commands create/update the local SQLite database:

```powershell
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an administrator

```powershell
python manage.py createsuperuser
```

Follow the prompts to set an admin username and password.

### 7. Add sample categories and products

```powershell
python manage.py seed_demo_data
```

The command is safe to run again: it creates missing categories and updates the twelve demo products. Products use attractive local category illustrations until you upload photos in the admin.

### 8. Run the website

```powershell
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in a browser. The administration area is at **http://127.0.0.1:8000/admin/**.

### 9. Run the tests

```powershell
python manage.py test
```

## Try the main workflows

1. Browse the homepage, categories, or **Products**; search by name/description or filter by category.
2. Open a product and add a quantity that is within stock.
3. Update or remove items in the shopping bag.
4. Register an account or log in, then proceed to checkout.
5. Submit delivery details. The demo checkout does not collect payment.
6. See the confirmation and the order in **My Orders**. Inventory is reduced when the order is placed.
7. Log into `/admin/` to add products, upload photos, edit stock, and update order statuses.

## Project layout

| Path | Purpose |
| --- | --- |
| `manage.py` | Django command-line entry point |
| `ecommerce/settings.py` | Installed apps, SQLite, templates, static/media, and auth settings |
| `ecommerce/urls.py` | Admin, authentication, and store URL routing |
| `store/models.py` | Category, Product, Order, and OrderItem database models |
| `store/views.py`, `store/urls.py` | Catalog, registration, cart, checkout, and order pages |
| `store/forms.py` | Registration and delivery form validation |
| `store/cart.py` | Session-backed cart operations and stock checks |
| `store/admin.py` | Catalog, category, and order administration |
| `store/management/commands/seed_demo_data.py` | Repeatable sample catalog setup |
| `store/migrations/` | Database schema migration |
| `store/tests.py` | Focused application workflow tests |
| `templates/` | Shared layout and Django page templates |
| `static/css/style.css` | Responsive ShopEase visual design |
| `static/js/script.js` | Mobile navigation and dismissible notices |
| `static/images/` | Local category illustration fallbacks |
| `media/` | Local product uploads (ignored by Git) |

## Screenshots

Add current screenshots to a `screenshots/` directory and link them here before submitting:

| Page | Screenshot |
| --- | --- |
| Homepage | `screenshots/homepage.png` |
| Product listing | `screenshots/products.png` |
| Cart and checkout | `screenshots/cart-checkout.png` |
| Admin | `screenshots/admin.png` |

## GitHub submission

The `.gitignore` excludes the virtual environment, SQLite databases, uploaded media, environment files, and Python cache. Do not commit credentials, a database with personal data, or a production secret key.

Create an empty repository on GitHub (do not initialize it with a README), then from the project directory:

```powershell
git init
git add .
git commit -m "Build ShopEase Django ecommerce application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace `YOUR_USERNAME` and `YOUR_REPOSITORY` with the repository you created.
