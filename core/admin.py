from django.contrib import admin
from django.utils.html import format_html
from .models import Booking, Donation, LoginLog, User

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'time']
    list_filter = ['date']
    search_fields = ['user__phone', 'user__username']

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ['name', 'amount', 'method', 'phone', 'date']
    list_filter = ['method', 'date']
    search_fields = ['name', 'phone', 'email']

@admin.register(LoginLog)
class LoginLogAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'login_time', 'user']
    list_filter = ['login_time']
    search_fields = ['name', 'phone', 'user__username']
    date_hierarchy = 'login_time'

admin.site.index_title = "Karunalayam Dashboard"
admin.site.site_header = "Karunalayam Admin Panel"
admin.site.site_title = "Karunalayam Admin"
