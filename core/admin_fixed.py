from django.contrib import admin
from django.utils.html import format_html
from .models import Booking, Donation

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['date_display', 'time_display', 'status_badge', 'quick_actions']
    list_filter = ['date']
    search_fields = ['date', 'time']
    date_hierarchy = 'date'

    def date_display(self, obj):
        return obj.date.strftime('%Y-%m-%d') if obj.date else 'N/A'
    date_display.short_description = 'Date'

    def time_display(self, obj):
        return f"{obj.time.strftime('%I:%M %p')}" if obj.time else 'N/A'
    time_display.short_description = 'Time'
    
    readonly_fields = []
    
    fieldsets = (
        ('Booking Details', {
            'fields': ('date', 'time', 'user')
        }),
    )
    
    def status_badge(self, obj):
        return format_html(
            '<span style="padding: 4px 8px; border-radius: 12px; '
            'background: #28a745; color: white; font-size: 0.8rem; '
            'font-weight: 600;">BOOKED</span>'
        )
    status_badge.short_description = 'Status'
    
    def quick_actions(self, obj):
        return format_html(
            '<a href="#" onclick="deleteBooking(%d); return false;" '
            'style="color: #dc3545; font-weight: 600;" class="quick-delete">'
            '<i class="fas fa-trash"></i> Delete</a>',
            obj.id
        )
    quick_actions.short_description = 'Actions'
    quick_actions.allow_tags = True
    
    class Media:
        js = ('admin/js/booking_actions.js',)

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ['name', 'amount_display', 'method_badge', 'date_display', 'phone_or_email']
    list_filter = ['method', 'date']
    search_fields = ['name', 'phone', 'email']
    
    readonly_fields = ['date']
    
    fieldsets = (
        ('Donor Info', {
            'fields': ('name', 'phone', 'email')
        }),
        ('Donation Details', {
            'fields': ('amount', 'method')
        }),
        ('Meta', {
            'fields': ('date',),
            'classes': ('collapse',)
        }),
    )
    
    def amount_display(self, obj):
        return format_html(
            '<span style="font-size: 1.2rem; font-weight: 700; color: #28a745;">₹%.2f</span>',
            obj.amount
        )
    amount_display.short_description = 'Amount'
    
    def method_badge(self, obj):
        colors = {'UPI': '#17a2b8', 'Bank': '#6f42c1', 'Cash': '#ffc107'}
        return format_html(
            '<span style="padding: 4px 8px; border-radius: 12px; '
            'background: %s; color: white; font-size: 0.8rem; font-weight: 600;">%s</span>',
            colors.get(obj.method, "#6c757d"), obj.method
        )
    method_badge.short_description = 'Method'
    
    def date_display(self, obj):
        return obj.date.strftime('%Y-%m-%d %H:%M')
    date_display.short_description = 'Date'
    
    def phone_or_email(self, obj):
        if obj.phone:
            return obj.phone
        return obj.email or 'N/A'
    phone_or_email.short_description = 'Contact'

admin.site.index_title = "Karunalayam Dashboard"
admin.site.site_header = "Karunalayam Admin Panel"
admin.site.site_title = "Karunalayam Admin"
