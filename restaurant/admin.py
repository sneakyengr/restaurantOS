from django.contrib import admin
from .models import Staff, MenuItem, Shift, Order, OrderItem, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'role', 'staff']
    list_filter   = ['role']
    list_editable = ['role', 'staff']
    raw_id_fields = ['user']


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display  = ['name', 'is_active']
    list_editable = ['is_active']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display  = ['name', 'category', 'price', 'is_available', 'display_order']
    list_editable = ['price', 'is_available', 'display_order']
    list_filter   = ['category', 'is_available']


class OrderItemInline(admin.TabularInline):
    model          = OrderItem
    extra          = 0
    readonly_fields = ['price_at_time', 'subtotal']

    def subtotal(self, obj):
        return f"Rs. {obj.subtotal():.2f}"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'staff', 'shift', 'table_number', 'created_at', 'status', 'total']
    list_filter  = ['status', 'shift', 'staff']
    inlines      = [OrderItemInline]

    def total(self, obj):
        return f"Rs. {obj.total():.2f}"


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ['name', 'opened_at', 'closed_at', 'is_active', 'total_revenue']
    list_filter  = ['is_active']

    def total_revenue(self, obj):
        return f"Rs. {obj.total_revenue():.2f}"
