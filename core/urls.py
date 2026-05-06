from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('booking/', views.booking, name='booking'),
    path('donation/', views.donation, name='donation'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('book-slot/', views.book_slot, name='book_slot'),
    path('admin_main/', views.custom_admin, name='custom_admin'),
    path('admin_main/create_booking/', views.create_booking, name='create_booking'),
    path('admin_main/update_booking/<int:id>/', views.update_booking, name='update_booking'),
    path('admin_main/delete_booking/<int:id>/', views.delete_booking, name='delete_booking'),
    path('admin_main/create_donation/', views.create_donation, name='create_donation'),
    path('admin_main/update_donation/<int:id>/', views.update_donation, name='update_donation'),
    path('admin_main/delete_donation/<int:id>/', views.delete_donation, name='delete_donation'),
]
