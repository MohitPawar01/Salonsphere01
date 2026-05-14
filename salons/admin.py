"""
SalonSphere Admin
=================
Full admin configuration with list displays, filters, and bulk actions.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    UserProfile, Salon, Service, Barber,
    Appointment, HairstyleSuggestion, Review,
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display  = ['user', 'role', 'phone', 'city']
    list_filter   = ['role']
    search_fields = ['user__username', 'user__email', 'city']


@admin.register(Salon)
class SalonAdmin(admin.ModelAdmin):
    list_display  = ['salon_name', 'city', 'owner', 'rating', 'is_active', 'created_at', 'image_preview']
    list_filter   = ['city', 'is_active']
    list_editable = ['is_active', 'rating']
    search_fields = ['salon_name', 'city', 'owner__username']
    ordering      = ['-rating']

    def image_preview(self, obj):
        if obj.salon_image:
            return format_html(
                '<img src="{}" width="50" height="40" style="object-fit:cover;border-radius:6px;" />',
                obj.salon_image.url
            )
        return '—'
    image_preview.short_description = 'Image'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display  = ['icon', 'name', 'salon', 'category', 'price', 'duration_minutes', 'is_active']
    list_filter   = ['category', 'is_active', 'salon']
    list_editable = ['price', 'is_active']
    search_fields = ['name', 'salon__salon_name']


@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display  = ['name', 'salon', 'specialization', 'experience', 'rating', 'availability_status', 'photo_preview']
    list_filter   = ['specialization', 'availability_status', 'salon']
    list_editable = ['availability_status', 'rating']
    search_fields = ['name', 'salon__salon_name']

    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" width="40" height="40" style="border-radius:50%;object-fit:cover;" />',
                obj.photo.url
            )
        return '✂️'
    photo_preview.short_description = 'Photo'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ['user', 'salon', 'barber', 'service', 'date', 'time', 'status', 'created_at']
    list_filter   = ['status', 'date', 'salon']
    list_editable = ['status']
    search_fields = ['user__username', 'salon__salon_name', 'barber__name']
    date_hierarchy = 'date'
    ordering      = ['-date', '-time']
    readonly_fields = ['created_at', 'updated_at']

    actions = ['approve', 'complete', 'cancel_appts']

    def approve(self, request, qs):
        qs.filter(status='pending').update(status='approved')
        self.message_user(request, 'Appointments approved.')
    approve.short_description = '✅ Approve selected'

    def complete(self, request, qs):
        qs.filter(status='approved').update(status='completed')
        self.message_user(request, 'Appointments completed.')
    complete.short_description = '🏁 Mark as completed'

    def cancel_appts(self, request, qs):
        qs.exclude(status='completed').update(status='cancelled')
        self.message_user(request, 'Appointments cancelled.')
    cancel_appts.short_description = '❌ Cancel selected'


@admin.register(HairstyleSuggestion)
class HairstyleSuggestionAdmin(admin.ModelAdmin):
    list_display  = ['hairstyle_name', 'face_shape', 'is_active']
    list_filter   = ['face_shape', 'is_active']
    list_editable = ['is_active']
    search_fields = ['hairstyle_name']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ['user', 'salon', 'rating', 'comment_preview', 'created_at']
    list_filter   = ['rating', 'salon']
    search_fields = ['user__username', 'salon__salon_name']
    readonly_fields = ['created_at']

    def comment_preview(self, obj):
        return (obj.comment[:60] + '…') if len(obj.comment) > 60 else obj.comment
    comment_preview.short_description = 'Comment'
