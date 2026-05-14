"""
SalonSphere Forms
=================
All forms used across the platform.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import (
    UserProfile, Salon, Service, Barber,
    Appointment, Review
)


# ─── helper: apply bootstrap class to all fields ───
def _bootstrap(fields):
    for field in fields.values():
        cls = 'form-select' if isinstance(field.widget, (forms.Select, forms.RadioSelect)) else 'form-control'
        field.widget.attrs.setdefault('class', cls)


# ─────────────────────────────────────────────
# CUSTOMER REGISTRATION
# ─────────────────────────────────────────────
class CustomerRegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name  = forms.CharField(max_length=50, required=True)
    phone      = forms.CharField(max_length=15, required=False)
    city       = forms.CharField(max_length=100, required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email      = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        if commit:
            user.save()
            UserProfile.objects.create(
                user  = user,
                role  = 'customer',
                phone = self.cleaned_data.get('phone', ''),
                city  = self.cleaned_data.get('city', ''),
            )
        return user


# ─────────────────────────────────────────────
# SALON OWNER REGISTRATION
# ─────────────────────────────────────────────
class OwnerRegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name  = forms.CharField(max_length=50, required=True)
    phone      = forms.CharField(max_length=15, required=False)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email      = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        if commit:
            user.save()
            UserProfile.objects.create(
                user  = user,
                role  = 'owner',
                phone = self.cleaned_data.get('phone', ''),
            )
        return user


# ─────────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────────
class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# ─────────────────────────────────────────────
# SALON REGISTRATION / EDIT
# ─────────────────────────────────────────────
class SalonForm(forms.ModelForm):
    class Meta:
        model  = Salon
        fields = [
            'salon_name', 'address', 'city', 'contact_number',
            'description', 'salon_image', 'latitude', 'longitude',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'address':     forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)
        self.fields['salon_image'].required = False
        self.fields['latitude'].required    = False
        self.fields['longitude'].required   = False


# ─────────────────────────────────────────────
# SERVICE FORM
# ─────────────────────────────────────────────
class ServiceForm(forms.ModelForm):
    class Meta:
        model  = Service
        fields = ['name', 'category', 'price', 'duration_minutes', 'icon', 'is_active']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# ─────────────────────────────────────────────
# BARBER FORM
# ─────────────────────────────────────────────
class BarberForm(forms.ModelForm):
    class Meta:
        model  = Barber
        fields = [
            'name', 'specialization', 'experience',
            'photo', 'rating', 'availability_status', 'bio', 'instagram',
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)
        self.fields['photo'].required     = False
        self.fields['instagram'].required = False
        self.fields['bio'].required       = False


# ─────────────────────────────────────────────
# APPOINTMENT BOOKING
# ─────────────────────────────────────────────
class AppointmentForm(forms.ModelForm):
    date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': timezone.now().date().isoformat(),
        })
    )

    class Meta:
        model  = Appointment
        fields = ['barber', 'service', 'date', 'time', 'notes']
        widgets = {
            'barber':  forms.Select(attrs={'class': 'form-select'}),
            'service': forms.Select(attrs={'class': 'form-select'}),
            'time':    forms.Select(attrs={'class': 'form-select'}),
            'notes':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                             'placeholder': 'Any special requests?'}),
        }

    def __init__(self, salon=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if salon:
            self.fields['barber'].queryset  = Barber.objects.filter(
                salon=salon, availability_status=True)
            self.fields['service'].queryset = Service.objects.filter(
                salon=salon, is_active=True)
        self.fields['service'].empty_label = '— Select a Service —'

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.now().date():
            raise forms.ValidationError("Cannot book past dates.")
        return date

    def clean(self):
        cleaned = super().clean()
        barber  = cleaned.get('barber')
        date    = cleaned.get('date')
        time    = cleaned.get('time')
        if barber and date and time:
            qs = Appointment.objects.filter(
                barber=barber, date=date, time=time,
                status__in=['pending', 'approved']
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    f"{barber.name} is already booked at this time. Please choose another slot."
                )
        return cleaned


# ─────────────────────────────────────────────
# REVIEW FORM
# ─────────────────────────────────────────────
class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(
        min_value=1, max_value=5,
        widget=forms.HiddenInput(attrs={'id': 'review-rating-input'})
    )

    class Meta:
        model  = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Share your experience with this salon...',
            })
        }
