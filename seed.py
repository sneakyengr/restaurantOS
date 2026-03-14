"""
Run: python seed.py
Seeds the database with sample staff, menu items, and user accounts.

Default accounts created:
  Manager : username=manager   password=manager123
  Waiters : username=alice     password=waiter123
            username=bob       password=waiter123
            username=carlos    password=waiter123
            username=diana     password=waiter123
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from restaurant.models import Staff, MenuItem, UserProfile

print("\n── Staff ──────────────────────────────────")
staff_names = ['Alice', 'Bob', 'Carlos', 'Diana']
staff_objs  = {}
for name in staff_names:
    s, created = Staff.objects.get_or_create(name=name)
    staff_objs[name] = s
    print(f"  {'✓ Created' if created else '· Exists'}: Staff {name}")

print("\n── Users ──────────────────────────────────")

# Manager account
mgr_user, created = User.objects.get_or_create(username='manager')
if created:
    mgr_user.set_password('manager123')
    mgr_user.save()
UserProfile.objects.get_or_create(
    user=mgr_user,
    defaults={'role': UserProfile.MANAGER}
)
print(f"  {'✓ Created' if created else '· Exists'}: manager / manager123  [Manager]")

# Waiter accounts — one per staff member
for name in staff_names:
    uname = name.lower()
    w_user, created = User.objects.get_or_create(username=uname)
    if created:
        w_user.set_password('waiter123')
        w_user.save()
    UserProfile.objects.get_or_create(
        user=w_user,
        defaults={'role': UserProfile.WAITER, 'staff': staff_objs[name]}
    )
    print(f"  {'✓ Created' if created else '· Exists'}: {uname} / waiter123  [Waiter → {name}]")

print("\n── Menu Items ─────────────────────────────")
items = [
    # Starters
    dict(name='Bruschetta',          price=850,   category='Starters', display_order=1,
         image_url='https://images.unsplash.com/photo-1572695157366-5e585ab2b69f?w=400&q=80'),
    dict(name='Garlic Bread',        price=500,   category='Starters', display_order=2,
         image_url='https://images.unsplash.com/photo-1619531040576-f9416740661f?w=400&q=80'),
    dict(name='Caesar Salad',        price=900,   category='Starters', display_order=3,
         image_url='https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400&q=80'),
    # Mains
    dict(name='Margherita Pizza',    price=1400,  category='Mains',    display_order=10,
         image_url='https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80'),
    dict(name='Grilled Chicken',     price=1650,  category='Mains',    display_order=11,
         image_url='https://images.unsplash.com/photo-1598515213692-b7bc30a2dc3c?w=400&q=80'),
    dict(name='Beef Burger',         price=1300,  category='Mains',    display_order=12,
         image_url='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400&q=80'),
    dict(name='Pasta Carbonara',     price=1500,  category='Mains',    display_order=13,
         image_url='https://images.unsplash.com/photo-1612874742237-6526221588e3?w=400&q=80'),
    dict(name='Grilled Salmon',      price=1900,  category='Mains',    display_order=14,
         image_url='https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=400&q=80'),
    # Drinks
    dict(name='Fresh Lemonade',      price=450,   category='Drinks',   display_order=20,
         image_url='https://images.unsplash.com/photo-1621263764928-df1444c5e859?w=400&q=80'),
    dict(name='Iced Coffee',         price=500,   category='Drinks',   display_order=21,
         image_url='https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400&q=80'),
    # Desserts
    dict(name='Tiramisu',            price=750,   category='Desserts', display_order=30,
         image_url='https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&q=80'),
    dict(name='Chocolate Lava Cake', price=800,   category='Desserts', display_order=31,
         image_url='https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&q=80'),
]

for item_data in items:
    obj, created = MenuItem.objects.get_or_create(
        name=item_data['name'],
        defaults=item_data
    )
    print(f"  {'✓ Created' if created else '· Exists'}: {obj.name}")

print("\n✅ Done! Run: python manage.py runserver")
print("\nLogin credentials:")
print("  Manager  →  manager  / manager123")
print("  Waiters  →  alice    / waiter123  (or bob / carlos / diana)")
