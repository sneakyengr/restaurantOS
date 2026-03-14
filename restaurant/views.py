from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils import timezone
import json

from .models import MenuItem, Staff, Order, OrderItem, Shift


# ─── Home / Staff Select ──────────────────────────────────────────────────────

def home(request):
    staff_list = Staff.objects.filter(is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()
    return render(request, 'restaurant/home.html', {
        'staff_list': staff_list,
        'active_shift': active_shift,
    })


def start_shift(request):
    if request.method == 'POST':
        name = request.POST.get('shift_name', f"Shift {timezone.now().strftime('%b %d %H:%M')}")
        Shift.objects.filter(is_active=True).update(is_active=False)
        shift = Shift.objects.create(name=name)
        request.session['shift_id'] = shift.pk
        messages.success(request, f'Shift "{shift.name}" started!')
    return redirect('home')


# ─── Staff Orders List ────────────────────────────────────────────────────────

def staff_orders(request, staff_id):
    """Shows all active orders for a staff member + lets them create new ones."""
    staff = get_object_or_404(Staff, pk=staff_id, is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()

    open_orders = Order.objects.filter(
        staff=staff, shift=active_shift, status=Order.OPEN
    ).prefetch_related('items__menu_item')

    pending_orders = Order.objects.filter(
        staff=staff, shift=active_shift, status=Order.PENDING
    ).prefetch_related('items__menu_item')

    return render(request, 'restaurant/staff_orders.html', {
        'staff': staff,
        'open_orders': open_orders,
        'pending_orders': pending_orders,
        'active_shift': active_shift,
    })


@require_POST
def new_order(request, staff_id):
    """Create a new open order for a staff member."""
    staff = get_object_or_404(Staff, pk=staff_id, is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()
    table_number = request.POST.get('table_number', '').strip()
    order = Order.objects.create(
        staff=staff,
        shift=active_shift,
        table_number=table_number or None,
    )
    return redirect('menu', staff_id=staff_id, order_id=order.pk)


# ─── Menu / Order Entry ───────────────────────────────────────────────────────

def menu(request, staff_id, order_id):
    staff = get_object_or_404(Staff, pk=staff_id, is_active=True)
    order = get_object_or_404(Order, pk=order_id, staff=staff, status=Order.OPEN)
    active_shift = Shift.objects.filter(is_active=True).first()

    menu_items = MenuItem.objects.filter(is_available=True)

    order_map = {
        item.menu_item_id: item.quantity
        for item in order.items.select_related('menu_item')
    }

    categories = list(menu_items.values_list('category', flat=True).distinct())

    return render(request, 'restaurant/menu.html', {
        'staff': staff,
        'order': order,
        'menu_items': menu_items,
        'order_map': json.dumps(order_map),
        'order_total': order.total(),
        'active_shift': active_shift,
        'categories': categories,
    })


@require_POST
def update_item(request):
    """AJAX: add/remove an item from the current order."""
    data = json.loads(request.body)
    order_id = data.get('order_id')
    menu_item_id = data.get('menu_item_id')
    delta = int(data.get('delta', 0))

    order = get_object_or_404(Order, pk=order_id, status=Order.OPEN)
    menu_item = get_object_or_404(MenuItem, pk=menu_item_id)

    order_item, created = OrderItem.objects.get_or_create(
        order=order,
        menu_item=menu_item,
        defaults={'price_at_time': menu_item.price, 'quantity': 0}
    )

    order_item.quantity = max(0, order_item.quantity + delta)
    if order_item.quantity == 0:
        order_item.delete()
        new_qty = 0
    else:
        order_item.save()
        new_qty = order_item.quantity

    return JsonResponse({
        'quantity': new_qty,
        'order_total': float(order.total()),
        'item_count': order.item_count(),
    })


@require_POST
def request_payment(request, order_id):
    """Staff marks an order as ready for payment."""
    order = get_object_or_404(Order, pk=order_id)
    if not order.items.exists():
        messages.error(request, "Can't request payment for an empty order.")
        return redirect('menu', staff_id=order.staff_id, order_id=order.pk)
    order.request_payment()
    messages.success(request, f"Order #{order.pk} sent for payment ✓")
    return redirect('staff_orders', staff_id=order.staff_id)


# ─── Manager Dashboard ────────────────────────────────────────────────────────

def manager_dashboard(request):
    active_shift = Shift.objects.filter(is_active=True).first()

    context = {'active_shift': active_shift}

    if active_shift:
        pending_orders = Order.objects.filter(
            shift=active_shift, status=Order.PENDING
        ).select_related('staff').prefetch_related('items__menu_item').order_by('created_at')

        open_orders = Order.objects.filter(
            shift=active_shift, status=Order.OPEN
        ).select_related('staff').prefetch_related('items__menu_item').order_by('created_at')

        paid_orders = Order.objects.filter(
            shift=active_shift, status=Order.PAID
        ).select_related('staff').order_by('-paid_at')

        context.update({
            'pending_orders': pending_orders,
            'open_orders': open_orders,
            'paid_orders': paid_orders,
            'pending_count': pending_orders.count(),
            'open_count': open_orders.count(),
            'paid_count': paid_orders.count(),
            'total_revenue': active_shift.total_revenue(),
            'pending_revenue': active_shift.pending_revenue(),
        })

    return render(request, 'restaurant/manager_dashboard.html', context)


@require_POST
def mark_paid(request, order_id):
    """Manager confirms payment received."""
    order = get_object_or_404(Order, pk=order_id, status=Order.PENDING)
    order.mark_paid()
    messages.success(request, f"Order #{order.pk} (Table {order.table_number or '—'}) marked as paid ✓")
    return redirect('manager_dashboard')


# ─── End of Shift ─────────────────────────────────────────────────────────────

def end_of_shift(request):
    active_shift = Shift.objects.filter(is_active=True).first()
    past_shifts = Shift.objects.filter(is_active=False).order_by('-closed_at')[:10]

    context = {
        'active_shift': active_shift,
        'past_shifts': past_shifts,
    }

    if active_shift:
        context['staff_summary'] = active_shift.staff_summary()
        context['total_revenue'] = active_shift.total_revenue()
        context['total_orders'] = active_shift.orders.filter(status=Order.PAID).count()
        context['pending_count'] = active_shift.orders.filter(status=Order.PENDING).count()

    return render(request, 'restaurant/end_of_shift.html', context)


@require_POST
def close_shift(request):
    active_shift = Shift.objects.filter(is_active=True).first()
    if active_shift:
        active_shift.close()
        messages.success(request, f'Shift "{active_shift.name}" has been closed. Great work!')
    return redirect('end_of_shift')


def shift_report(request, shift_id):
    shift = get_object_or_404(Shift, pk=shift_id)
    return render(request, 'restaurant/shift_report.html', {
        'shift': shift,
        'staff_summary': shift.staff_summary(),
        'total_revenue': shift.total_revenue(),
        'total_orders': shift.orders.filter(status=Order.PAID).count(),
    })


def order_summary(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'restaurant/order_summary.html', {'order': order})
