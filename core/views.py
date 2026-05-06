from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from .models import Booking, Donation, User, LoginLog
from django.contrib.auth.decorators import login_required
import json
from datetime import datetime

def home(request):
    show_success = request.session.pop('booking_success', False)
    show_failed = request.session.pop('booking_failed', False)
    return render(request, 'index.html', {'show_success': show_success, 'show_failed': show_failed})

def booking(request):
    if request.method == "POST":
        date_str = request.POST.get('date')
        selected_times_str = request.POST.getlist('times[]')
        
        if not date_str or not selected_times_str:
            return HttpResponse("Date and time slots required", status=400)
        
        try:
            with transaction.atomic():
                user_id = request.session.get('user_id')
                user = None
                if user_id:
                    try:
                        user = User.objects.get(id=user_id)
                    except User.DoesNotExist:
                        user = None
                created_count = 0
                created_times = []
                for time_str in selected_times_str:
                    if not Booking.objects.filter(date=date_str, time=time_str).exists():
                        Booking.objects.create(date=date_str, time=time_str, user=user)
                        created_count += 1
                        created_times.append(time_str)
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    if created_count > 0:
                        return JsonResponse({
                            'status': 'success',
                            'message': f'Booking confirmed for {created_count} slot{"s" if created_count > 1 else ""}!',
                            'created_count': created_count,
                            'created_times': created_times
                        })
                    else:
                        return JsonResponse({
                            'status': 'fail',
                            'message': 'All selected slots already booked.'
                        })
                
                # Fallback for non-AJAX
                if created_count > 0:
                    request.session['booking_success'] = True
                    if request.session.get('user_id'):
                        return redirect('dashboard')
                    return redirect('/')
                else:
                    request.session['booking_failed'] = True
                    if request.session.get('user_id'):
                        return redirect('dashboard')
                    return redirect('/')
        except Exception as e:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            return HttpResponse(f"Error: {str(e)}", status=500)

    # GET - availability
    date_str = request.GET.get('date', '')
    booked_count = 0
    booked_times = set()
    
    if date_str:
        booked_qs = Booking.objects.filter(date=date_str).values_list('time', flat=True)
        booked_times = set(booked_qs)
        booked_count = booked_qs.count()
    
    time_slots = [
        ('09:00', '9 AM'), ('10:00', '10 AM'), ('11:00', '11 AM'), 
        ('12:00', '12 PM'), ('13:00', '1 PM'), ('14:00', '2 PM'), 
        ('15:00', '3 PM'), ('16:00', '4 PM'), ('17:00', '5 PM')
    ]
    
    slots = []
    for time_val, display in time_slots:
        slots.append({
            'time': time_val,
            'display': display,
            'booked': time_val in booked_times
        })
    
    available_count = len(time_slots) - booked_count
    context = {
        'date': date_str, 
        'time_slots': slots,
        'booked_count': booked_count,
        'available_count': available_count
    }
    return render(request, 'booking.html', context)

@login_required
def custom_admin(request):
    if request.GET.get('format') == 'json':
        bookings = Booking.objects.all().order_by('-date', '-time')[:100].values('id', 'date', 'time')
        donations = Donation.objects.all().order_by('-date')[:100].values('id', 'name', 'amount', 'method', 'date', 'phone', 'email')
        return JsonResponse({
            'bookings': list(bookings),
            'donations': list(donations)
        })

    bookings = Booking.objects.all().order_by('-date', '-time')[:100]
    donations = Donation.objects.all().order_by('-date')[:100]

    return render(request, 'admin.html', {
        'bookings': bookings,
        'donations': donations,
    })

@login_required
@csrf_exempt
def create_booking(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            date = data.get('date')
            time = data.get('time')
            if Booking.objects.filter(date=date, time=time).exists():
                return JsonResponse({'success': False, 'message': 'Slot already booked'})
            Booking.objects.create(date=date, time=time)
            return JsonResponse({'success': True, 'message': 'Booking created'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
@csrf_exempt
def update_booking(request, id):
    try:
        booking = Booking.objects.get(id=id)
        data = json.loads(request.body)
        booking.date = data.get('date', booking.date)
        booking.time = data.get('time', booking.time)
        booking.save()
        return JsonResponse({'success': True, 'message': 'Booking updated'})
    except Booking.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Booking not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
@csrf_exempt
def delete_booking(request, id):
    try:
        booking = Booking.objects.get(id=id)
        booking.delete()
        return JsonResponse({'success': True, 'message': 'Booking deleted'})
    except Booking.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Booking not found'}, status=404)

@login_required
@csrf_exempt
def create_donation(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            Donation.objects.create(
                name=data['name'],
                amount=data['amount'],
                method=data['method'],
                phone=data.get('phone', ''),
                email=data.get('email', '')
            )
            return JsonResponse({'success': True, 'message': 'Donation created'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
@csrf_exempt
def update_donation(request, id):
    try:
        donation = Donation.objects.get(id=id)
        data = json.loads(request.body)
        donation.name = data.get('name', donation.name)
        donation.amount = data.get('amount', donation.amount)
        donation.method = data.get('method', donation.method)
        donation.phone = data.get('phone', donation.phone)
        donation.email = data.get('email', donation.email)
        donation.save()
        return JsonResponse({'success': True, 'message': 'Donation updated'})
    except Donation.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Donation not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
@csrf_exempt
def delete_donation(request, id):
    try:
        donation = Donation.objects.get(id=id)
        donation.delete()
        return JsonResponse({'success': True, 'message': 'Donation deleted'})
    except Donation.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Booking not found'}, status=404)

def donation(request):
    """
    Render the donation page with QR code and payment methods.
    """
    return render(request, 'donation.html')

def login_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")

        user, created = User.objects.get_or_create(
            phone=phone,
            defaults={"username": phone}
        )
        if created or not user.username:
            user.username = name or phone
            user.save()

        # Log login
        LoginLog.objects.create(
            name=name,
            phone=phone,
            user=user
        )

        request.session['user_id'] = user.id
        return redirect('dashboard')

    return render(request, "login.html")

def dashboard(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    user = User.objects.get(id=user_id)
    bookings = Booking.objects.filter(user=user).order_by('-date', '-time')

    return render(request, "dashboard.html", {
        "user": user,
        "bookings": bookings
    })

def book_slot(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return redirect('login')

    user = User.objects.get(id=user_id)

    Booking.objects.create(user=user)

    return redirect('dashboard')
