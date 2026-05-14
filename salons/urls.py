"""SalonSphere URL patterns."""
from django.urls import path
from . import views

urlpatterns = [
    # ── Public ──
    path('',                                    views.home,                    name='home'),
    path('salons/',                             views.salon_list,              name='salon_list'),
    path('salons/<int:pk>/',                    views.salon_detail,            name='salon_detail'),
    path('hairstyles/',                         views.hairstyle_suggestions,   name='hairstyles'),

    # ── Auth ──
    path('register/',                           views.register_customer,       name='register_customer'),
    path('register/owner/',                     views.register_owner,          name='register_owner'),
    path('login/',                              views.login_view,              name='login'),
    path('logout/',                             views.logout_view,             name='logout'),
    path('dashboard/',                          views.dashboard,               name='dashboard'),

    # ── Customer ──
    path('my/dashboard/',                       views.customer_dashboard,      name='customer_dashboard'),
    path('book/<int:salon_pk>/',                views.book_appointment,        name='book_appointment'),
    path('cancel/<int:pk>/',                    views.cancel_appointment,      name='cancel_appointment'),

    # ── Owner ──
    path('owner/dashboard/',                    views.owner_dashboard,         name='owner_dashboard'),
    path('owner/salon/register/',               views.register_salon,          name='register_salon'),
    path('owner/salon/<int:pk>/edit/',          views.edit_salon,              name='edit_salon'),
    path('owner/salon/<int:pk>/delete/',        views.delete_salon,            name='delete_salon'),

    # Barbers
    path('owner/salon/<int:salon_pk>/barbers/', views.manage_barbers,          name='manage_barbers'),
    path('owner/salon/<int:salon_pk>/barbers/add/', views.add_barber,          name='add_barber'),
    path('owner/barber/<int:pk>/edit/',         views.edit_barber,             name='edit_barber'),
    path('owner/barber/<int:pk>/delete/',       views.delete_barber,           name='delete_barber'),

    # Services
    path('owner/salon/<int:salon_pk>/services/',views.manage_services,         name='manage_services'),
    path('owner/service/<int:pk>/delete/',      views.delete_service,          name='delete_service'),

    # Appointments
    path('owner/appointment/<int:pk>/status/',  views.update_appointment_status, name='update_appt_status'),
]
