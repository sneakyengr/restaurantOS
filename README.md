# 🍽 RestaurantOS — Django POS System

A clean, fast Point-of-Sale system built with Django, featuring role-based login,
a tile-based menu UI, and end-of-shift reporting. UI follows Material Design 3.
Currency: Pakistani Rupees (Rs.)

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Seed demo data (staff + menu items + user accounts)
python seed.py

# 4. Start the server
python manage.py runserver
```

Then open **http://127.0.0.1:8000/login/**

---

## Login Accounts (created by seed.py)

| Role    | Username | Password    | Access                          |
|---------|----------|-------------|---------------------------------|
| Manager | manager  | manager123  | Full access — all dashboards    |
| Waiter  | alice    | waiter123   | Own orders only                 |
| Waiter  | bob      | waiter123   | Own orders only                 |
| Waiter  | carlos   | waiter123   | Own orders only                 |
| Waiter  | diana    | waiter123   | Own orders only                 |

---

## Role-Based Access

### Manager
- Sees the **Staff Selection** home screen (can act on behalf of any waiter)
- Full access to the **Manager Dashboard** (pending payments, live order view)
- Can **start and close shifts**
- Access to **End of Shift** summary and past shift reports

### Waiter
- Redirected directly to **their own orders page** on login
- Can create new orders, add/remove menu items, and request payment
- Cannot access the Manager Dashboard or End of Shift screens
- Cannot view or modify other waiters' orders

---

## Features

### 🔐 Authentication
- Login screen with username/password
- Automatic role-based redirect after login
- All views protected — unauthenticated users redirected to `/login/`
- Sign out button available on every page

### 🧑‍🍳 Staff Selection (Manager)
- Home screen shows all active staff as clickable cards
- Each staff member gets their own running orders per shift

### 🍕 Menu Tile Grid
- Visual tile cards: food image + name + price in Rs.
- **+/−** buttons to adjust quantities in real time
- Cart sidebar with running total (Rs.)
- Category filter chips (Starters, Mains, Drinks, Desserts)
- Auto-saves via AJAX — no submit button needed

### 🕐 Shift Management
- Start a named shift from the home screen (Manager only)
- All orders are tied to the active shift
- Multiple staff can take orders simultaneously

### 📊 Manager Dashboard
- Live view of pending, in-progress, and completed orders
- One-click **Mark as Paid** for pending orders
- Auto-refreshes every 30 seconds
- Revenue stats in Rs.

### 📋 End of Shift Report
- Total revenue for the shift (Rs.)
- Per-staff breakdown: orders, items sold, revenue bar
- Close shift (finalises all open orders)
- Past shift history with individual drill-down reports

---

## Admin Panel

Visit **http://127.0.0.1:8000/admin/** (requires a superuser account).

```bash
python manage.py createsuperuser
```

### Managing Users & Roles

Under **User Profiles**:
- Set `role` to `manager` or `waiter`
- For waiters, link the profile to a `Staff` record

### Adding Menu Items

Under **Menu Items**:
- Set `name`, `price` (in Rs.), `category`
- Upload an image **or** paste a public image URL into `image_url`
- Set `display_order` to control tile ordering
- Toggle `is_available` to hide items from the POS

---

## Project Structure

```
restaurant_mgmt/
├── config/
│   ├── settings.py       # Django settings (LOGIN_URL, etc.)
│   ├── urls.py           # Root URL config
│   └── wsgi.py
├── restaurant/
│   ├── models.py         # Staff, MenuItem, Shift, Order, OrderItem, UserProfile
│   ├── views.py          # All views + role decorators + AJAX endpoint
│   ├── urls.py           # App URL patterns (incl. /login/ /logout/)
│   ├── admin.py          # Admin configuration
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_userprofile.py
│   └── templates/
│       └── restaurant/
│           ├── base.html             # MD3 design system + top app bar
│           ├── login.html            # Standalone login page (no base)
│           ├── home.html             # Staff selection + shift start
│           ├── staff_orders.html     # Waiter's order list
│           ├── menu.html             # Tile grid + cart sidebar
│           ├── manager_dashboard.html # Live manager view
│           ├── end_of_shift.html     # Shift summary + close
│           ├── shift_report.html     # Past shift archive
│           └── order_summary.html    # Single order receipt
├── seed.py               # Demo data + user accounts loader
├── manage.py
└── requirements.txt
```

---

## UI Design

The interface follows **Material Design 3** guidelines:

- Dark warm colour scheme (amber primary, green tertiary)
- MD3 shape tokens (rounded corners: pill buttons, card surfaces)
- MD3 elevation system (surface container tiers instead of heavy shadows)
- MD3 typography scale (Roboto, weight 400/500)
- Filled, Tonal, Outlined, and Text button variants
- Chip filters, Badge counters, Status dots

### Customising Colours

Edit the CSS variables in `base.html` `:root`:

```css
--md-primary:           #FFB951;   /* Amber — main accent */
--md-tertiary:          #A8D4A0;   /* Green — success / paid */
--md-background:        #15120D;   /* Dark warm background */
```

### Currency

Search for `Rs.` in templates to change to another currency symbol.
Prices are stored as plain `DecimalField` with no currency logic in the model.
