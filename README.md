# 🍽 RestaurantOS — Django POS System

A clean, fast Point-of-Sale system for restaurants with a tile-based menu UI
and end-of-shift reporting.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Create admin user
python manage.py createsuperuser

# 4. Seed demo data (staff + menu items)
python seed.py

# 5. Start the server
python manage.py runserver
```

Then open http://127.0.0.1:8000/

---

## Features

### 🧑‍🍳 Staff Selection
- Home screen shows all active staff as clickable cards
- Each staff member gets their own running order per shift

### 🍕 Menu Tile Grid
- Visual tile cards showing food image + item name + price
- **+/−** buttons on each tile to add/remove quantities
- Real-time cart sidebar showing current order total
- Category filter pills to browse by section (Starters, Mains, Drinks, Desserts)
- Order saves automatically via AJAX — no submit button needed

### 🕐 Shift Management
- Start a named shift from the home screen
- All orders are tied to the active shift
- Multiple staff can take orders simultaneously

### 📊 End of Shift Report
- Total cash/revenue for the shift
- Per-staff breakdown: orders, items sold, revenue
- Visual revenue bar showing relative performance
- Closing the shift finalizes all open orders
- Past shift history with individual reports

---

## Admin Panel

Visit http://127.0.0.1:8000/admin/ to:

- **Add/edit staff** (`Staff` model)
- **Add/edit menu items** — upload food photos or paste image URLs
- **View all orders** with itemized receipts
- **Manage shifts**

### Adding Menu Items

In the admin panel under `Menu Items`:
- Set `name`, `price`, `category`
- Either upload an image file **or** paste a public image URL into `image_url`
- Set `display_order` to control tile ordering
- Toggle `is_available` to hide items from the POS

---

## Project Structure

```
restaurant_mgmt/
├── config/
│   ├── settings.py       # Django settings
│   └── urls.py           # Root URL config
├── restaurant/
│   ├── models.py         # Staff, MenuItem, Shift, Order, OrderItem
│   ├── views.py          # All views + AJAX endpoint
│   ├── urls.py           # App URL patterns
│   ├── admin.py          # Admin configuration
│   └── templates/
│       └── restaurant/
│           ├── base.html         # Design system + navigation
│           ├── home.html         # Staff selection + shift start
│           ├── menu.html         # Tile grid + cart sidebar
│           ├── end_of_shift.html # Live shift summary + close
│           └── shift_report.html # Past shift archive
├── seed.py               # Demo data loader
├── manage.py
└── requirements.txt
```

---

## Customization

### Colors (in `base.html` `:root`)
- `--amber` — primary accent color
- `--bg` / `--surface` / `--card` — background layers
- `--text` / `--muted` — text colors

### Adding a new category
Just set `category = "Your Category"` on a MenuItem — it appears automatically in the filter pills.

### Currency
Search for `$` in templates and update to your local currency symbol.
