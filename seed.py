"""
Run: python seed.py
Seeds the database with sample staff and menu items.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from restaurant.models import Staff, MenuItem

# Staff
staff_names = ['Alice', 'Bob', 'Carlos', 'Diana']
for name in staff_names:
    Staff.objects.get_or_create(name=name)
    print(f"  ✓ Staff: {name}")

# Menu Items — using publicly available placeholder food images
items = [
    # Starters
    dict(name='Bruschetta',          price=8.50,  category='Starters', display_order=1,
         image_url='https://images.unsplash.com/photo-1572695157366-5e585ab2b69f?w=400&q=80'),
    dict(name='Garlic Bread',        price=5.00,  category='Starters', display_order=2,
         image_url='https://images.unsplash.com/photo-1619531040576-f9416740661f?w=400&q=80'),
    dict(name='Caesar Salad',        price=9.00,  category='Starters', display_order=3,
         image_url='https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400&q=80'),
    # Mains
    dict(name='Margherita Pizza',    price=14.00, category='Mains',    display_order=10,
         image_url='https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=400&q=80'),
    dict(name='Grilled Chicken',     price=16.50, category='Mains',    display_order=11,
         image_url='https://images.unsplash.com/photo-1598515213692-b7bc30a2dc3c?w=400&q=80'),
    dict(name='Beef Burger',         price=13.00, category='Mains',    display_order=12,
         image_url='https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400&q=80'),
    dict(name='Pasta Carbonara',     price=15.00, category='Mains',    display_order=13,
         image_url='https://images.unsplash.com/photo-1612874742237-6526221588e3?w=400&q=80'),
    dict(name='Grilled Salmon',      price=19.00, category='Mains',    display_order=14,
         image_url='https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?w=400&q=80'),
    # Drinks
    dict(name='Fresh Lemonade',      price=4.50,  category='Drinks',   display_order=20,
         image_url='https://images.unsplash.com/photo-1621263764928-df1444c5e859?w=400&q=80'),
    dict(name='Iced Coffee',         price=5.00,  category='Drinks',   display_order=21,
         image_url='https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400&q=80'),
    # Desserts
    dict(name='Tiramisu',            price=7.50,  category='Desserts', display_order=30,
         image_url='https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&q=80'),
    dict(name='Chocolate Lava Cake', price=8.00,  category='Desserts', display_order=31,
         image_url='https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&q=80'),
]

for item_data in items:
    obj, created = MenuItem.objects.get_or_create(
        name=item_data['name'],
        defaults=item_data
    )
    print(f"  {'✓ Created' if created else '· Exists'}: {obj.name}")

print("\n✅ Done! Run: python manage.py runserver")
