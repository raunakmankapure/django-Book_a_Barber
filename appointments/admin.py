from django.contrib import admin
from .models import Barber, Service, Appointment

@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialization', 'experience_years', 'is_available']
    list_filter = ['is_available', 'experience_years']
    search_fields = ['name', 'specialization']

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration_minutes', 'price']
    list_filter = ['duration_minutes']
    search_fields = ['name']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['customer_name', 'barber', 'service', 'appointment_date', 'appointment_time', 'status']
    list_filter = ['status', 'appointment_date', 'barber', 'service']
    search_fields = ['customer_name', 'customer_email']
    date_hierarchy = 'appointment_date'
    actions = ['mark_as_confirmed', 'mark_as_completed', 'mark_as_cancelled']
    
    def mark_as_confirmed(self, request, queryset):
        queryset.update(status='confirmed')
    mark_as_confirmed.short_description = "Mark selected appointments as confirmed"
    
    def mark_as_completed(self, request, queryset):
        queryset.update(status='completed')
    mark_as_completed.short_description = "Mark selected appointments as completed"
    
    def mark_as_cancelled(self, request, queryset):
        queryset.update(status='cancelled')
    mark_as_cancelled.short_description = "Mark selected appointments as cancelled"