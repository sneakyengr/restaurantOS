from django.db import models
from django.utils import timezone


class Staff(models.Model):
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Staff"
        ordering = ['name']

    def __str__(self):
        return self.name

    def total_revenue(self, shift=None):
        orders = self.orders.filter(is_closed=False)
        if shift:
            orders = self.orders.filter(shift=shift)
        return sum(o.total() for o in orders)


class MenuItem(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    image_url = models.URLField(blank=True, null=True, help_text="Use a URL if not uploading an image file")
    is_available = models.BooleanField(default=True)
    category = models.CharField(max_length=50, default='Main')
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return f"{self.name} (${self.price})"

    def get_image(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return None


class Shift(models.Model):
    """Represents a work shift. End-of-shift closes all open orders."""
    name = models.CharField(max_length=100, help_text="e.g. Monday Lunch, Friday Dinner")
    opened_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-opened_at']

    def __str__(self):
        return f"{self.name} — {self.opened_at.strftime('%b %d, %Y')}"

    def close(self):
        self.closed_at = timezone.now()
        self.is_active = False
        self.save()
        # Cancel any orders still open (not yet paid) when shift closes
        self.orders.filter(status__in=[Order.OPEN, Order.PENDING]).update(status=Order.PAID)

    def total_revenue(self):
        """Only count paid orders."""
        return sum(o.total() for o in self.orders.filter(status=Order.PAID))

    def pending_revenue(self):
        """Revenue from orders awaiting payment."""
        return sum(o.total() for o in self.orders.filter(status=Order.PENDING))

    def staff_summary(self):
        summary = []
        for staff in Staff.objects.filter(is_active=True):
            orders = self.orders.filter(staff=staff, status=Order.PAID)
            revenue = sum(o.total() for o in orders)
            items_sold = sum(
                item.quantity for o in orders for item in o.items.all()
            )
            if revenue > 0:
                summary.append({
                    'staff': staff,
                    'orders': orders.count(),
                    'items_sold': items_sold,
                    'revenue': revenue,
                })
        return summary


class Order(models.Model):
    OPEN    = 'open'
    PENDING = 'pending_payment'
    PAID    = 'paid'
    STATUS_CHOICES = [
        (OPEN,    'Open'),
        (PENDING, 'Pending Payment'),
        (PAID,    'Paid'),
    ]

    staff = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, related_name='orders')
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    table_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    paid_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=OPEN)
    notes = models.TextField(blank=True)

    # Keep is_closed as a property so existing templates don't break
    @property
    def is_closed(self):
        return self.status == self.PAID

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        table = f"T{self.table_number}" if self.table_number else f"#{self.pk}"
        return f"Order {table} — {self.staff} — {self.get_status_display()}"

    def total(self):
        return sum(item.subtotal() for item in self.items.all())

    def item_count(self):
        return sum(item.quantity for item in self.items.all())

    def request_payment(self):
        if self.status == self.OPEN and self.items.exists():
            self.status = self.PENDING
            self.save()
            return True
        return False

    def mark_paid(self):
        if self.status == self.PENDING:
            self.status = self.PAID
            self.paid_at = timezone.now()
            self.save()
            return True
        return False


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price_at_time = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"

    def subtotal(self):
        return self.price_at_time * self.quantity

    def save(self, *args, **kwargs):
        if not self.pk and self.menu_item:
            self.price_at_time = self.menu_item.price
        super().save(*args, **kwargs)
