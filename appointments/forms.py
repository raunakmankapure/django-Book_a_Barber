from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Appointment, Barber, Service
from datetime import date, datetime, time

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-input'
            
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['first_name'].widget.attrs['placeholder'] = 'Enter your first name'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Enter your last name'
        self.fields['email'].widget.attrs['placeholder'] = 'Enter your email address'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a password'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm your password'
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user
    
class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['customer_name', 'customer_email', 'customer_phone', 'barber', 'service', 'appointment_date', 'appointment_time', 'notes']
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter your full name'
            }),
            'customer_email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter your email address'
            }),
            'customer_phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+1234567890'
            }),
            'barber': forms.Select(attrs={
                'class': 'form-select'
            }),
            'service': forms.Select(attrs={
                'class': 'form-select'
            }),
            'appointment_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date',
                'min': date.today().isoformat()
            }),
            'appointment_time': forms.TimeInput(attrs={
                'class': 'form-input',
                'type': 'time'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 3,
                'placeholder': 'Any special requests or notes...'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill user information if logged in
        if user and user.is_authenticated:
            self.fields['customer_name'].initial = f"{user.first_name} {user.last_name}".strip()
            self.fields['customer_email'].initial = user.email
    
    def clean_appointment_date(self):
        appointment_date = self.cleaned_data['appointment_date']
        if appointment_date < date.today():
            raise forms.ValidationError("Appointment date cannot be in the past.")
        return appointment_date
    
    def clean_appointment_time(self):
        appointment_time = self.cleaned_data['appointment_time']
        # Business hours: 9 AM to 6 PM
        if appointment_time < time(9, 0) or appointment_time > time(18, 0):
            raise forms.ValidationError("Appointments are only available between 9:00 AM and 6:00 PM.")
        return appointment_time
    
    def clean(self):
        cleaned_data = super().clean()
        barber = cleaned_data.get('barber')
        appointment_date = cleaned_data.get('appointment_date')
        appointment_time = cleaned_data.get('appointment_time')
        
        if barber and appointment_date and appointment_time:
            # Check if the time slot is already booked
            existing_appointment = Appointment.objects.filter(
                barber=barber,
                appointment_date=appointment_date,
                appointment_time=appointment_time
            ).exclude(status='cancelled')
            
            if existing_appointment.exists():
                raise forms.ValidationError("This time slot is already booked. Please choose a different time.")
        
        return cleaned_data 