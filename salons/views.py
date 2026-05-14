"""
SalonSphere Views
=================
Handles all HTTP requests for the platform.

View groups:
    Public       — home, salon list, salon detail, hairstyles
    Auth         — register (customer/owner), login, logout
    Customer     — dashboard, book appointment, cancel
    Owner        — dashboard, salon CRUD, barber CRUD, manage bookings
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.utils import timezone

from .models import (
    UserProfile, Salon, Service, Barber,
    Appointment, HairstyleSuggestion, Review,
)
from .forms import (
    CustomerRegisterForm, OwnerRegisterForm, LoginForm,
    SalonForm, ServiceForm, BarberForm, AppointmentForm, ReviewForm,
)


# ═══════════════════════════════════════════════
# DECORATORS / HELPERS
# ═══════════════════════════════════════════════

def owner_required(view_func):
    """Redirect non-owners away from owner-only views."""
    @login_required
    def wrapper(request, *args, **kwargs):
        try:
            if request.user.profile.is_owner():
                return view_func(request, *args, **kwargs)
        except UserProfile.DoesNotExist:
            pass
        messages.error(request, 'You need a salon owner account to access this page.')
        return redirect('home')
    return wrapper


def get_user_role(user):
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return 'customer'


# ═══════════════════════════════════════════════
# PUBLIC VIEWS
# ═══════════════════════════════════════════════

def home(request):
    """Landing page with featured salons and stats."""
    featured   = Salon.objects.filter(is_active=True).order_by('-rating')[:6]
    top_cities = Salon.objects.filter(is_active=True).values('city') \
                              .annotate(count=Count('id')).order_by('-count')[:8]
    context = {
        'featured_salons': featured,
        'top_cities':      top_cities,
        'total_salons':    Salon.objects.filter(is_active=True).count(),
        'total_barbers':   Barber.objects.filter(availability_status=True).count(),
        'total_bookings':  Appointment.objects.filter(status='completed').count(),
    }
    return render(request, 'home.html', context)


def salon_list(request):
    """Explore all salons — with search and sort."""
    salons = Salon.objects.filter(is_active=True)

    # Search
    q    = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    if q:
        salons = salons.filter(
            Q(salon_name__icontains=q) |
            Q(city__icontains=q) |
            Q(description__icontains=q)
        )
    if city:
        salons = salons.filter(city__icontains=city)

    # Sort
    sort = request.GET.get('sort', '-rating')
    valid_sorts = ['-rating', 'rating', 'salon_name', '-created_at']
    if sort in valid_sorts:
        salons = salons.order_by(sort)

    cities = Salon.objects.filter(is_active=True).values_list('city', flat=True).distinct()

    return render(request, 'salons/salons.html', {
        'salons': salons,
        'cities': sorted(set(cities)),
        'q':      q,
        'city':   city,
        'sort':   sort,
    })


def salon_detail(request, pk):
    """Full salon page with barbers, services, and reviews."""
    salon    = get_object_or_404(Salon, pk=pk, is_active=True)
    barbers  = salon.barbers.filter(availability_status=True)
    services = salon.services.filter(is_active=True)
    reviews  = salon.reviews.select_related('user').order_by('-created_at')[:10]

    # Rating distribution (for the bar chart)
    dist = {}
    for i in range(1, 6):
        dist[i] = salon.reviews.filter(rating=i).count()

    # Review form (only logged-in customers who haven't reviewed yet)
    review_form = None
    user_reviewed = False
    if request.user.is_authenticated:
        user_reviewed = salon.reviews.filter(user=request.user).exists()
        if not user_reviewed:
            review_form = ReviewForm()

    if request.method == 'POST' and request.user.is_authenticated and not user_reviewed:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            r         = review_form.save(commit=False)
            r.salon   = salon
            r.user    = request.user
            r.save()
            messages.success(request, 'Thanks for your review! ⭐')
            return redirect('salon_detail', pk=pk)

    return render(request, 'salons/salon_detail.html', {
        'salon':         salon,
        'barbers':       barbers,
        'services':      services,
        'reviews':       reviews,
        'review_form':   review_form,
        'user_reviewed': user_reviewed,
        'dist':          dist,
    })


# ═══════════════════════════════════════════════
# HAIRSTYLE SUGGESTIONS
# ═══════════════════════════════════════════════

# Curated data with real Unsplash portrait photos
HAIRSTYLE_DATA = {
    'oval': {
        'label': 'Oval', 'icon': '🥚', 'color': '#6c757d',
        'description': 'The most versatile face shape — almost any style works beautifully.',
        'tip': 'Lucky you! You can pull off virtually any hairstyle.',
        'styles': [
            {'name': 'Classic Pompadour', 'desc': 'Timeless volume on top, slick sides.',
             'tags': ['classic','formal'], 'barber_tip': 'Ask for a skin fade with 3-4 inches on top.',
             'img': 'https://images.unsplash.com/photo-1503951914875-452162b0f3f1?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Textured Quiff',    'desc': 'Modern texture and movement for daily wear.',
             'tags': ['modern','casual'], 'barber_tip': 'Use matte clay for texture.',
             'img': 'https://images.unsplash.com/photo-1605497788044-5a32c7078486?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Crew Cut',          'desc': 'Clean, low-maintenance and professional.',
             'tags': ['short','easy'],   'barber_tip': '#2 on sides, scissor cut on top.',
             'img': 'https://images.unsplash.com/photo-1622253692010-333f2da6031d?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Slicked Back',      'desc': 'Bold and sophisticated statement look.',
             'tags': ['bold','sleek'],   'barber_tip': 'Medium-hold pomade for a glossy finish.',
             'img': 'https://images.unsplash.com/photo-1621605815971-fbc98d665033?w=400&h=500&fit=crop&crop=face'},
        ],
    },
    'round': {
        'label': 'Round', 'icon': '⭕', 'color': '#0d6efd',
        'description': 'Add height and length to create an elongated, sharper silhouette.',
        'tip': 'Go tall on top, keep sides tight. Avoid width at the sides.',
        'styles': [
            {'name': 'High Fade + Volume', 'desc': 'Tall top elongates the face beautifully.',
             'tags': ['fade','height'],   'barber_tip': 'High skin fade, 4+ inches on top.',
             'img': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Faux Hawk',          'desc': 'Edgy and stylish with great height.',
             'tags': ['edgy','trendy'],   'barber_tip': 'Very short sides, style top upward.',
             'img': 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Ivy League',         'desc': 'Refined side part — smart and elongating.',
             'tags': ['classic','pro'],   'barber_tip': 'Ask for a hard part on the side.',
             'img': 'https://images.unsplash.com/photo-1552374196-c4e7ffc6e126?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Angular Fringe',     'desc': 'Angular fringe adds structure and length.',
             'tags': ['fringe','modern'], 'barber_tip': 'Keep fringe angled and textured.',
             'img': 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=400&h=500&fit=crop&crop=face'},
        ],
    },
    'square': {
        'label': 'Square', 'icon': '🟦', 'color': '#198754',
        'description': 'Strong jaw, angular features. Softer styles create beautiful balance.',
        'tip': 'Soften sharp lines with texture. Avoid blunt cuts at the jaw.',
        'styles': [
            {'name': 'Textured Fringe', 'desc': 'Soft fringe draws eyes up, softens jaw.',
             'tags': ['fringe','soft'],   'barber_tip': 'Wispy, textured fringe — not blunt.',
             'img': 'https://images.unsplash.com/photo-1504257432389-52343af06ae3?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Messy Waves',     'desc': 'Natural waves break up angular features.',
             'tags': ['casual','natural'],'barber_tip': 'Sea salt spray for natural texture.',
             'img': 'https://images.unsplash.com/photo-1560250097-0b93528c311a?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Caesar Cut',      'desc': 'Short forward fringe — clean and decisive.',
             'tags': ['short','clean'],  'barber_tip': '1–2 inches on top, scissor cut.',
             'img': 'https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Low Taper Fade',  'desc': 'Subtle taper complements the strong jaw.',
             'tags': ['taper','subtle'], 'barber_tip': 'Fade starts low, around the ears.',
             'img': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=400&h=500&fit=crop&crop=face'},
        ],
    },
    'heart': {
        'label': 'Heart', 'icon': '❤️', 'color': '#dc3545',
        'description': 'Wider forehead, narrow chin. Volume near the jaw creates perfect balance.',
        'tip': 'Add width at chin/temples to balance the wider forehead.',
        'styles': [
            {'name': 'Side Swept Bangs', 'desc': 'Swept bangs break up the forehead width.',
             'tags': ['bangs','elegant'], 'barber_tip': 'Deep side part with long sweeping fringe.',
             'img': 'https://images.unsplash.com/photo-1463453091185-61582044d556?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Textured Crop',    'desc': 'Volume at temples balances the narrow chin.',
             'tags': ['crop','modern'],  'barber_tip': 'Scissor-cut top with textured finish.',
             'img': 'https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Medium Shaggy',    'desc': 'Layered shaggy adds fullness at jaw.',
             'tags': ['medium','layers'],'barber_tip': 'Layered cut with thinning shears.',
             'img': 'https://images.unsplash.com/photo-1545167622-3a6ac756afa4?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Low Fade + Curls', 'desc': 'Natural curls + low fade = perfect balance.',
             'tags': ['curls','natural'],'barber_tip': 'Embrace natural curl pattern with curl cream.',
             'img': 'https://images.unsplash.com/photo-1518791841217-8f162f1912da?w=400&h=500&fit=crop&crop=face'},
        ],
    },
    'diamond': {
        'label': 'Diamond', 'icon': '💎', 'color': '#6f42c1',
        'description': 'Narrow forehead and jaw with wide cheekbones. Add width at top and chin.',
        'tip': 'Volume at forehead and chin balances the wide cheekbones.',
        'styles': [
            {'name': 'Full Fringe',     'desc': 'Full fringe adds width at the forehead.',
             'tags': ['fringe','full'],  'barber_tip': 'Keep fringe full and straight across.',
             'img': 'https://images.unsplash.com/photo-1525373612132-b3e820b87cea?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Short Sides Long Top', 'desc': 'Classic contrast — wide top, tapered sides.',
             'tags': ['contrast','long'],'barber_tip': 'Undercut with 4+ inches of length on top.',
             'img': 'https://images.unsplash.com/photo-1583195764036-6dc248ac07d9?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Chin Strap Beard','desc': 'A chin strap beard adds jaw definition.',
             'tags': ['beard','width'],  'barber_tip': 'Keep strap thin and well-defined.',
             'img': 'https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=400&h=500&fit=crop&crop=face'},
            {'name': 'Layered Medium',  'desc': 'Medium layers add width at top and bottom.',
             'tags': ['medium','layers'],'barber_tip': 'Ask for layers at crown and ends.',
             'img': 'https://images.unsplash.com/photo-1504593811423-6dd665756598?w=400&h=500&fit=crop&crop=face'},
        ],
    },
}

def hairstyle_suggestions(request):
    selected = request.GET.get('face_shape', 'oval')
    if selected not in HAIRSTYLE_DATA:
        selected = 'oval'

    current = HAIRSTYLE_DATA[selected]
    face_shapes = [(k, v['label'], v['icon']) for k, v in HAIRSTYLE_DATA.items()]

    # Also pull any DB suggestions
    db_styles = HairstyleSuggestion.objects.filter(face_shape=selected, is_active=True)

    return render(request, 'hairstyles/hairstyles.html', {
        'face_shapes': face_shapes,
        'selected':    selected,
        'current':     current,
        'all_data':    HAIRSTYLE_DATA,
        'db_styles':   db_styles,
    })


# ═══════════════════════════════════════════════
# AUTHENTICATION
# ═══════════════════════════════════════════════

def register_customer(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = CustomerRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome to SalonSphere, {user.first_name}! 🎉')
        return redirect('customer_dashboard')
    return render(request, 'auth/register_customer.html', {'form': form})


def register_owner(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = OwnerRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome! Your owner account is ready. Now register your salon.')
        return redirect('register_salon')
    return render(request, 'auth/register_owner.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password'],
        )
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect(request.GET.get('next', 'dashboard'))
        messages.error(request, 'Invalid username or password.')
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard(request):
    """Route to correct dashboard based on role."""
    role = get_user_role(request.user)
    if role == 'owner':
        return redirect('owner_dashboard')
    return redirect('customer_dashboard')


# ═══════════════════════════════════════════════
# CUSTOMER VIEWS
# ═══════════════════════════════════════════════

@login_required
def customer_dashboard(request):
    today    = timezone.now().date()
    all_appt = Appointment.objects.filter(
        user=request.user
    ).select_related('salon', 'barber', 'service').order_by('-date', '-time')

    upcoming = all_appt.filter(date__gte=today, status__in=['pending', 'approved'])
    past     = all_appt.filter(
        Q(date__lt=today) | Q(status__in=['completed', 'cancelled'])
    ).distinct().order_by('-date')[:20]

    return render(request, 'dashboards/customer_dashboard.html', {
        'upcoming': upcoming,
        'past':     past,
        'total':    all_appt.count(),
        'approved': all_appt.filter(status='approved').count(),
        'completed':all_appt.filter(status='completed').count(),
    })


@login_required
def book_appointment(request, salon_pk):
    """Booking page — scoped to one salon."""
    salon = get_object_or_404(Salon, pk=salon_pk, is_active=True)

    # Pre-select barber if passed via URL
    barber_id = request.GET.get('barber')

    form = AppointmentForm(salon=salon, data=request.POST or None)
    if barber_id:
        form.fields['barber'].initial = barber_id

    if request.method == 'POST' and form.is_valid():
        appt        = form.save(commit=False)
        appt.user   = request.user
        appt.salon  = salon
        if appt.service:
            # store price snapshot (not a model field but useful)
            pass
        appt.save()
        messages.success(
            request,
            f'Appointment booked at {salon.salon_name} on {appt.date} at {appt.get_time_display()}! ✅'
        )
        return redirect('customer_dashboard')

    return render(request, 'booking/book_appointment.html', {
        'salon':  salon,
        'form':   form,
    })


@login_required
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, user=request.user)
    if appt.status in ['pending', 'approved']:
        appt.status = 'cancelled'
        appt.save()
        messages.success(request, 'Appointment cancelled.')
    else:
        messages.error(request, 'This appointment cannot be cancelled.')
    return redirect('customer_dashboard')


# ═══════════════════════════════════════════════
# SALON OWNER VIEWS
# ═══════════════════════════════════════════════

@owner_required
def owner_dashboard(request):
    salons = Salon.objects.filter(owner=request.user)
    # Gather all appointments across owner's salons
    appts = Appointment.objects.filter(
        salon__in=salons
    ).select_related('user', 'barber', 'service', 'salon').order_by('-created_at')[:50]

    return render(request, 'dashboards/owner_dashboard.html', {
        'salons':         salons,
        'appointments':   appts,
        'total_salons':   salons.count(),
        'total_barbers':  Barber.objects.filter(salon__in=salons).count(),
        'pending_count':  appts.filter(status='pending').count(),
        'approved_count': appts.filter(status='approved').count(),
    })


@owner_required
def register_salon(request):
    form = SalonForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        salon       = form.save(commit=False)
        salon.owner = request.user
        salon.save()
        messages.success(request, f'"{salon.salon_name}" is now live on SalonSphere! 🎉')
        return redirect('owner_dashboard')
    return render(request, 'salons/register_salon.html', {'form': form, 'action': 'Register'})


@owner_required
def edit_salon(request, pk):
    salon = get_object_or_404(Salon, pk=pk, owner=request.user)
    form  = SalonForm(request.POST or None, request.FILES or None, instance=salon)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Salon updated successfully.')
        return redirect('owner_dashboard')
    return render(request, 'salons/register_salon.html', {'form': form, 'action': 'Edit', 'salon': salon})


@owner_required
def delete_salon(request, pk):
    salon = get_object_or_404(Salon, pk=pk, owner=request.user)
    if request.method == 'POST':
        salon.delete()
        messages.success(request, 'Salon removed.')
    return redirect('owner_dashboard')


# ─── BARBER MANAGEMENT ───

@owner_required
def add_barber(request, salon_pk):
    salon = get_object_or_404(Salon, pk=salon_pk, owner=request.user)
    form  = BarberForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        barber       = form.save(commit=False)
        barber.salon = salon
        barber.save()
        messages.success(request, f'{barber.name} added to {salon.salon_name}.')
        return redirect('manage_barbers', salon_pk=salon.pk)
    return render(request, 'salons/barber_form.html', {
        'form': form, 'salon': salon, 'action': 'Add'
    })


@owner_required
def edit_barber(request, pk):
    barber = get_object_or_404(Barber, pk=pk, salon__owner=request.user)
    form   = BarberForm(request.POST or None, request.FILES or None, instance=barber)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'{barber.name} updated.')
        return redirect('manage_barbers', salon_pk=barber.salon.pk)
    return render(request, 'salons/barber_form.html', {
        'form': form, 'salon': barber.salon, 'action': 'Edit', 'barber': barber
    })


@owner_required
def delete_barber(request, pk):
    barber = get_object_or_404(Barber, pk=pk, salon__owner=request.user)
    salon_pk = barber.salon.pk
    if request.method == 'POST':
        barber.delete()
        messages.success(request, 'Barber removed.')
    return redirect('manage_barbers', salon_pk=salon_pk)


@owner_required
def manage_barbers(request, salon_pk):
    salon   = get_object_or_404(Salon, pk=salon_pk, owner=request.user)
    barbers = salon.barbers.all()
    return render(request, 'salons/manage_barbers.html', {
        'salon': salon, 'barbers': barbers
    })


# ─── SERVICE MANAGEMENT ───

@owner_required
def manage_services(request, salon_pk):
    salon    = get_object_or_404(Salon, pk=salon_pk, owner=request.user)
    services = salon.services.all()
    form     = ServiceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        svc       = form.save(commit=False)
        svc.salon = salon
        svc.save()
        messages.success(request, f'Service "{svc.name}" added.')
        return redirect('manage_services', salon_pk=salon.pk)
    return render(request, 'salons/manage_services.html', {
        'salon': salon, 'services': services, 'form': form
    })


@owner_required
def delete_service(request, pk):
    svc = get_object_or_404(Service, pk=pk, salon__owner=request.user)
    salon_pk = svc.salon.pk
    if request.method == 'POST':
        svc.delete()
        messages.success(request, 'Service removed.')
    return redirect('manage_services', salon_pk=salon_pk)


# ─── APPOINTMENT MANAGEMENT ───

@owner_required
def update_appointment_status(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, salon__owner=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['approved', 'completed', 'cancelled']:
            appt.status = new_status
            appt.save()
            messages.success(request, f'Appointment marked as {new_status}.')
    return redirect('owner_dashboard')
