"""
SalonSphere Models
==================
Defines the data layer for the entire marketplace platform.

Models:
    UserProfile     — extends Django User with role (customer | owner)
    Salon           — salon listings by owners
    Service         — services offered by a salon
    Barber          — barbers attached to a salon
    Appointment     — bookings made by customers
    HairstyleSuggestion — face-shape based style recommendations
    Review          — customer reviews for salons
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


# ─────────────────────────────────────────────
# USER PROFILE  (Role extension)
# ─────────────────────────────────────────────
class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('owner',    'Salon Owner'),
    ]

    user   = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role   = models.CharField(max_length=10, choices=ROLE_CHOICES, default='customer')
    phone  = models.CharField(max_length=15, blank=True)
    city   = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_owner(self):
        return self.role == 'owner'

    def is_customer(self):
        return self.role == 'customer'


# ─────────────────────────────────────────────
# SALON
# ─────────────────────────────────────────────
class Salon(models.Model):
    owner          = models.ForeignKey(User, on_delete=models.CASCADE, related_name='salons')
    salon_name     = models.CharField(max_length=120)
    address        = models.TextField()
    city           = models.CharField(max_length=100, db_index=True)
    latitude       = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude      = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    contact_number = models.CharField(max_length=20)
    description    = models.TextField(blank=True)
    rating         = models.DecimalField(
        max_digits=3, decimal_places=1, default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    salon_image    = models.ImageField(upload_to='salons/', blank=True, null=True)
    is_active      = models.BooleanField(default=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'salon_name']

    def __str__(self):
        return f"{self.salon_name} — {self.city}"

    def get_star_range(self):
        return range(int(self.rating))

    def get_empty_star_range(self):
        return range(5 - int(self.rating))

    def update_rating(self):
        """Recalculate average from reviews."""
        reviews = self.reviews.all()
        if reviews.exists():
            avg = reviews.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg, 1)
            self.save(update_fields=['rating'])

    def total_reviews(self):
        return self.reviews.count()


# ─────────────────────────────────────────────
# SERVICE  (services a salon offers)
# ─────────────────────────────────────────────
class Service(models.Model):
    CATEGORY_CHOICES = [
        ('haircut',   'Haircut'),
        ('beard',     'Beard & Shave'),
        ('color',     'Hair Color'),
        ('treatment', 'Treatment'),
        ('combo',     'Combo Package'),
    ]

    salon            = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name='services')
    name             = models.CharField(max_length=100)
    category         = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='haircut')
    price            = models.DecimalField(max_digits=8, decimal_places=2)
    duration_minutes = models.PositiveIntegerField(default=30)
    icon             = models.CharField(max_length=10, default='✂️')
    is_active        = models.BooleanField(default=True)

    class Meta:
        ordering = ['category', 'price']

    def __str__(self):
        return f"{self.name} — {self.salon.salon_name} (${self.price})"


# ─────────────────────────────────────────────
# BARBER
# ─────────────────────────────────────────────
class Barber(models.Model):
    SPECIALIZATION_CHOICES = [
        ('classic', 'Classic Cuts'),
        ('modern',  'Modern Styles'),
        ('fades',   'Fades & Tapers'),
        ('beard',   'Beard & Grooming'),
        ('color',   'Hair Coloring'),
        ('kids',    'Kids Cuts'),
    ]

    salon               = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name='barbers')
    name                = models.CharField(max_length=100)
    specialization      = models.CharField(max_length=20, choices=SPECIALIZATION_CHOICES)
    experience          = models.PositiveIntegerField(help_text='Years of experience')
    photo               = models.ImageField(upload_to='barbers/', blank=True, null=True)
    rating              = models.DecimalField(
        max_digits=3, decimal_places=1, default=5.0,
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)]
    )
    availability_status = models.BooleanField(default=True, help_text='Is this barber available for booking?')
    bio                 = models.TextField(blank=True)
    instagram           = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ['-rating', 'name']

    def __str__(self):
        return f"{self.name} @ {self.salon.salon_name}"

    def get_star_range(self):
        return range(int(self.rating))

    def get_empty_star_range(self):
        return range(5 - int(self.rating))


# ─────────────────────────────────────────────
# APPOINTMENT
# ─────────────────────────────────────────────
class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('approved',  'Approved'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    TIME_SLOTS = [
        ('09:00', '9:00 AM'),  ('09:30', '9:30 AM'),
        ('10:00', '10:00 AM'), ('10:30', '10:30 AM'),
        ('11:00', '11:00 AM'), ('11:30', '11:30 AM'),
        ('12:00', '12:00 PM'), ('12:30', '12:30 PM'),
        ('13:00', '1:00 PM'),  ('13:30', '1:30 PM'),
        ('14:00', '2:00 PM'),  ('14:30', '2:30 PM'),
        ('15:00', '3:00 PM'),  ('15:30', '3:30 PM'),
        ('16:00', '4:00 PM'),  ('16:30', '4:30 PM'),
        ('17:00', '5:00 PM'),  ('17:30', '5:30 PM'),
        ('18:00', '6:00 PM'),
    ]

    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    salon      = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name='appointments')
    barber     = models.ForeignKey(Barber, on_delete=models.CASCADE, related_name='appointments')
    service    = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    date       = models.DateField()
    time       = models.CharField(max_length=5, choices=TIME_SLOTS)
    status     = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    notes      = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-time']
        # Prevent double-booking: same barber, same date, same slot
        unique_together = ['barber', 'date', 'time']

    def __str__(self):
        return f"{self.user.username} → {self.barber.name} @ {self.salon.salon_name} on {self.date}"

    def is_upcoming(self):
        from django.utils import timezone
        return self.date >= timezone.now().date() and self.status in ['pending', 'approved']


# ─────────────────────────────────────────────
# HAIRSTYLE SUGGESTION
# ─────────────────────────────────────────────
class HairstyleSuggestion(models.Model):
    FACE_SHAPE_CHOICES = [
        ('oval',    'Oval'),
        ('round',   'Round'),
        ('square',  'Square'),
        ('heart',   'Heart'),
        ('diamond', 'Diamond'),
    ]

    face_shape     = models.CharField(max_length=20, choices=FACE_SHAPE_CHOICES, db_index=True)
    hairstyle_name = models.CharField(max_length=100)
    description    = models.TextField()
    image_url      = models.URLField(blank=True, help_text='External image URL')
    image          = models.ImageField(upload_to='hairstyles/', blank=True, null=True)
    barber_tip     = models.CharField(max_length=200, blank=True)
    tags           = models.CharField(max_length=200, blank=True)
    is_active      = models.BooleanField(default=True)

    class Meta:
        ordering = ['face_shape', 'hairstyle_name']

    def __str__(self):
        return f"{self.hairstyle_name} ({self.get_face_shape_display()} face)"

    def get_image(self):
        """Return local image URL if available, else external URL."""
        if self.image:
            return self.image.url
        return self.image_url or ''


# ─────────────────────────────────────────────
# REVIEW
# ─────────────────────────────────────────────
class Review(models.Model):
    salon      = models.ForeignKey(Salon, on_delete=models.CASCADE, related_name='reviews')
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating     = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment    = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['salon', 'user']  # one review per user per salon

    def __str__(self):
        return f"{self.user.username} → {self.salon.salon_name}: {self.rating}★"

    def get_star_range(self):
        return range(self.rating)

    def get_empty_star_range(self):
        return range(5 - self.rating)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Recalculate salon rating after every review save
        self.salon.update_rating()
