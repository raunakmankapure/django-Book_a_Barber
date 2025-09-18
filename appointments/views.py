from Demos.win32ts_logoff_disconnected import username
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Barber, Service, Appointment
from .forms import AppointmentForm, CustomUserCreationForm
from .services import sms_service
from django.conf import settings
import json
from datetime import date, timedelta


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Classic Cuts.')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()

    return render(request, 'appointments/register.html', {'form': form})


def profile(request):
    user_appointments = Appointment.objects.filter(customer_email=request.user.email).order_by('-created_at')
    return render(request, 'appointments/profile.html', {'appointments': user_appointments})


def barber_dashboard(request):
    barbers = Barber.objects.filter(is_available=True)

    today = date.today()
    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)

    barber_schedules = []

    for barber in barbers:
        appointments = Appointment.objects.filter(
            barber=barber,
            appointment_date__range=[start_date, end_date]
        ).order_by('appointment_date', 'appointment_time')

        schedule_by_date = {}
        current_date = start_date
        while current_date <= end_date:
            schedule_by_date[current_date] = appointments.filter(appointment_date=current_date)
            current_date += timedelta(days=1)

        total_appointments = appointments.count()
        pending_appointments = appointments.filter(status='pending').count()
        confirmed_appointments = appointments.filter(status='confirmed').count()
        completed_appointments = appointments.filter(status='completed').count()

        barber_schedules.append({
            'barber': barber,
            'schedule_by_date': schedule_by_date,
            'total_appointments': total_appointments,
            'pending_appointments': pending_appointments,
            'confirmed_appointments': confirmed_appointments,
            'completed_appointments': completed_appointments,
        })

    data = {
        'barber_schedules': barber_schedules,
        'start_date': start_date,
        'end_date': end_date,
        'today': today,
    }

    return render(request, 'appointments/barber_dashboard.html', data)


def home(request):
    barbers = Barber.objects.filter(is_available=True)
    services = Service.objects.all()
    recent_appointments = Appointment.objects.filter(status='confirmed').order_by('-created_at')[:3]

    context = {
        'barbers': barbers,
        'services': services,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'appointments/home.html', context)


def book_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save()

            # Send SMS notification for booking
            if settings.SMS_ENABLED:
                try:
                    success, message_id = sms_service.send_appointment_booking_sms(appointment)
                    if success:
                        messages.success(request,
                                         f'Appointment booked successfully! SMS confirmation sent to {appointment.customer_phone}')
                    else:
                        messages.success(request,
                                         f'Appointment booked successfully for {appointment.appointment_date} at {appointment.appointment_time}!')
                        messages.warning(request, 'SMS notification could not be sent. Please check your phone number.')
                except Exception as e:
                    messages.success(request,
                                     f'Appointment booked successfully for {appointment.appointment_date} at {appointment.appointment_time}!')
                    messages.warning(request, 'SMS notification could not be sent.')
            else:
                messages.success(request,
                                 f'Appointment booked successfully for {appointment.appointment_date} at {appointment.appointment_time}!')

            return redirect('appointment_success', appointment_id=appointment.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = AppointmentForm(user=request.user)

    barbers = Barber.objects.filter(is_available=True)
    services = Service.objects.all()

    context = {
        'form': form,
        'barbers': barbers,
        'services': services,
    }
    return render(request, 'appointments/book.html', context)


def appointment_success(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'appointments/success.html', {'appointment': appointment})


def appointments_list(request):
    appointments = Appointment.objects.all().order_by('-created_at')
    return render(request, 'appointments/list.html', {'appointments': appointments})


@require_http_methods(["POST"])
def update_appointment_status(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    data = json.loads(request.body)
    new_status = data.get('status')
    old_status = appointment.status

    if new_status in dict(Appointment.STATUS_CHOICES):
        appointment.status = new_status
        appointment.save()

        # Send SMS notification based on status change
        if settings.SMS_ENABLED and old_status != new_status:
            try:
                if new_status == 'confirmed':
                    sms_service.send_appointment_confirmation_sms(appointment)
                elif new_status == 'cancelled':
                    sms_service.send_appointment_cancellation_sms(appointment)
                elif new_status == 'completed':
                    sms_service.send_appointment_completion_sms(appointment)
            except Exception as e:
                # Log the error but don't fail the status update
                print(f"SMS notification failed: {e}")

        return JsonResponse({'success': True, 'status': new_status})

    return JsonResponse({'success': False, 'error': 'Invalid status'})
