from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from functools import wraps
import json

from .models import MenuItem, Staff, Order, OrderItem, Shift, UserProfile


# ─── Auth Helpers ─────────────────────────────────────────────────────────────

def get_user_profile(user):
    """Safely get user profile; superusers without a profile act as managers."""
    return getattr(user, 'profile', None)


def _redirect_by_role(user):
    """Return the appropriate redirect response after login."""
    profile = get_user_profile(user)
    if profile is None or profile.is_manager():
        return redirect('home')
    if profile.staff:
        return redirect('staff_orders', staff_id=profile.staff.pk)
    return redirect('home')


def manager_required(view_func):
    """Decorator: requires login AND manager role."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        profile = get_user_profile(request.user)
        # Superusers without a profile also get manager access
        if profile is None and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if profile is None or not profile.is_manager():
            messages.error(request, "Manager access required.")
            return _redirect_by_role(request.user)
        return view_func(request, *args, **kwargs)
    return wrapper


def waiter_or_manager_required(view_func):
    """Decorator: requires login. Managers can access any staff view."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        profile = get_user_profile(request.user)
        # Managers and superusers can access any staff view
        if profile is None and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        if profile and profile.is_manager():
            return view_func(request, *args, **kwargs)
        # Waiters can only access their own staff page
        staff_id = kwargs.get('staff_id')
        if staff_id and profile and profile.staff and profile.staff.pk == staff_id:
            return view_func(request, *args, **kwargs)
        if staff_id and profile and profile.staff and profile.staff.pk != staff_id:
            messages.error(request, "You can only access your own orders.")
            return redirect('staff_orders', staff_id=profile.staff.pk)
        return view_func(request, *args, **kwargs)
    return wrapper


# ─── Login / Logout ───────────────────────────────────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return _redirect_by_role(request.user)

    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return _redirect_by_role(user)
        else:
            error = 'Invalid username or password. Please try again.'

    return render(request, 'restaurant/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


# ─── Home / Staff Select ──────────────────────────────────────────────────────

@login_required(login_url='/login/')
def home(request):
    profile = get_user_profile(request.user)

    # Waiters go directly to their orders page
    if profile and profile.is_waiter():
        if profile.staff:
            return redirect('staff_orders', staff_id=profile.staff.pk)
        messages.warning(request, "Your account is not linked to a staff member. Ask your manager.")

    staff_list   = Staff.objects.filter(is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()
    return render(request, 'restaurant/home.html', {
        'staff_list':   staff_list,
        'active_shift': active_shift,
    })


@require_POST
@login_required(login_url='/login/')
@manager_required
def start_shift(request):
    name = request.POST.get('shift_name', f"Shift {timezone.now().strftime('%b %d %H:%M')}")
    Shift.objects.filter(is_active=True).update(is_active=False)
    shift = Shift.objects.create(name=name)
    request.session['shift_id'] = shift.pk
    messages.success(request, f'Shift "{shift.name}" started!')
    return redirect('home')


# ─── Staff Orders List ────────────────────────────────────────────────────────

@login_required(login_url='/login/')
@waiter_or_manager_required
def staff_orders(request, staff_id):
    staff        = get_object_or_404(Staff, pk=staff_id, is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()

    open_orders = Order.objects.filter(
        staff=staff, shift=active_shift, status=Order.OPEN
    ).prefetch_related('items__menu_item')

    pending_orders = Order.objects.filter(
        staff=staff, shift=active_shift, status=Order.PENDING
    ).prefetch_related('items__menu_item')

    profile = get_user_profile(request.user)
    return render(request, 'restaurant/staff_orders.html', {
        'staff':          staff,
        'open_orders':    open_orders,
        'pending_orders': pending_orders,
        'active_shift':   active_shift,
        'is_manager':     profile is None or profile.is_manager(),
    })


@require_POST
@login_required(login_url='/login/')
@waiter_or_manager_required
def new_order(request, staff_id):
    staff        = get_object_or_404(Staff, pk=staff_id, is_active=True)
    active_shift = Shift.objects.filter(is_active=True).first()
    table_number = request.POST.get('table_number', '').strip()
    order = Order.objects.create(
        staff=staff,
        shift=active_shift,
        table_number=table_number or None,
    )
    return redirect('menu', staff_id=staff_id, order_id=order.pk)


# ─── Menu / Order Entry ───────────────────────────────────────────────────────

@login_required(login_url='/login/')
@waiter_or_manager_required
def menu(request, staff_id, order_id):
    staff        = get_object_or_404(Staff, pk=staff_id, is_active=True)
    order        = get_object_or_404(Order, pk=order_id, staff=staff, status=Order.OPEN)
    active_shift = Shift.objects.filter(is_active=True).first()
    menu_items   = MenuItem.objects.filter(is_available=True)

    order_map  = {
        item.menu_item_id: item.quantity
        for item in order.items.select_related('menu_item')
    }
    categories = list(menu_items.values_list('category', flat=True).distinct())

    return render(request, 'restaurant/menu.html', {
        'staff':        staff,
        'order':        order,
        'menu_items':   menu_items,
        'order_map':    json.dumps(order_map),
        'order_total':  order.total(),
        'active_shift': active_shift,
        'categories':   categories,
    })


@require_POST
@login_required(login_url='/login/')
def update_item(request):
    data         = json.loads(request.body)
    order_id     = data.get('order_id')
    menu_item_id = data.get('menu_item_id')
    delta        = int(data.get('delta', 0))

    order     = get_object_or_404(Order, pk=order_id, status=Order.OPEN)
    menu_item = get_object_or_404(MenuItem, pk=menu_item_id)

    order_item, _ = OrderItem.objects.get_or_create(
        order=order, menu_item=menu_item,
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
        'quantity':    new_qty,
        'order_total': float(order.total()),
        'item_count':  order.item_count(),
    })


@require_POST
@login_required(login_url='/login/')
def request_payment(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if not order.items.exists():
        messages.error(request, "Can't request payment for an empty order.")
        return redirect('menu', staff_id=order.staff_id, order_id=order.pk)
    order.request_payment()
    messages.success(request, f"Order #{order.pk} sent for payment ✓")
    return redirect('staff_orders', staff_id=order.staff_id)


# ─── Manager Dashboard ────────────────────────────────────────────────────────

@login_required(login_url='/login/')
@manager_required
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
            'pending_orders':  pending_orders,
            'open_orders':     open_orders,
            'paid_orders':     paid_orders,
            'pending_count':   pending_orders.count(),
            'open_count':      open_orders.count(),
            'paid_count':      paid_orders.count(),
            'total_revenue':   active_shift.total_revenue(),
            'pending_revenue': active_shift.pending_revenue(),
        })

    return render(request, 'restaurant/manager_dashboard.html', context)


@require_POST
@login_required(login_url='/login/')
@manager_required
def mark_paid(request, order_id):
    order = get_object_or_404(Order, pk=order_id, status=Order.PENDING)
    order.mark_paid()
    messages.success(request, f"Order #{order.pk} marked as paid ✓")
    return redirect('manager_dashboard')


# ─── End of Shift ─────────────────────────────────────────────────────────────

@login_required(login_url='/login/')
@manager_required
def end_of_shift(request):
    active_shift = Shift.objects.filter(is_active=True).first()
    past_shifts  = Shift.objects.filter(is_active=False).order_by('-closed_at')[:10]

    context = {
        'active_shift': active_shift,
        'past_shifts':  past_shifts,
    }
    if active_shift:
        context['staff_summary']  = active_shift.staff_summary()
        context['total_revenue']  = active_shift.total_revenue()
        context['total_orders']   = active_shift.orders.filter(status=Order.PAID).count()
        context['pending_count']  = active_shift.orders.filter(status=Order.PENDING).count()

    return render(request, 'restaurant/end_of_shift.html', context)


@require_POST
@login_required(login_url='/login/')
@manager_required
def close_shift(request):
    active_shift = Shift.objects.filter(is_active=True).first()
    if active_shift:
        active_shift.close()
        messages.success(request, f'Shift "{active_shift.name}" closed. Great work!')
    return redirect('end_of_shift')


@login_required(login_url='/login/')
@manager_required
def shift_report(request, shift_id):
    shift = get_object_or_404(Shift, pk=shift_id)
    return render(request, 'restaurant/shift_report.html', {
        'shift':         shift,
        'staff_summary': shift.staff_summary(),
        'total_revenue': shift.total_revenue(),
        'total_orders':  shift.orders.filter(status=Order.PAID).count(),
    })


@login_required(login_url='/login/')
def order_summary(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'restaurant/order_summary.html', {'order': order})
