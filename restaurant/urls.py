from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Home & shift
    path('',            views.home,        name='home'),
    path('start-shift/', views.start_shift, name='start_shift'),

    # Staff order flow
    path('staff/<int:staff_id>/orders/',                  views.staff_orders, name='staff_orders'),
    path('staff/<int:staff_id>/orders/new/',              views.new_order,    name='new_order'),
    path('staff/<int:staff_id>/orders/<int:order_id>/',   views.menu,         name='menu'),

    # Order actions
    path('api/update-item/',                   views.update_item,      name='update_item'),
    path('order/<int:order_id>/request-payment/', views.request_payment, name='request_payment'),
    path('order/<int:order_id>/mark-paid/',    views.mark_paid,        name='mark_paid'),
    path('order/<int:order_id>/',              views.order_summary,    name='order_summary'),

    # Manager
    path('manager/', views.manager_dashboard, name='manager_dashboard'),

    # End of shift
    path('end-of-shift/',              views.end_of_shift,  name='end_of_shift'),
    path('close-shift/',               views.close_shift,   name='close_shift'),
    path('shift/<int:shift_id>/report/', views.shift_report, name='shift_report'),
]
