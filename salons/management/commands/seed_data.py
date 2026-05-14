"""
SalonSphere Seed Data
=====================
Creates sample salons, owners, barbers, services, and customers
for immediate demo use.

Usage:
    python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from salons.models import UserProfile, Salon, Service, Barber, Appointment

OWNERS = [
    {'username': 'owner_elite',  'first_name': 'Marcus',    'last_name': 'Rivera',  'email': 'marcus@elite.com',  'password': 'Owner@1234'},
    {'username': 'owner_urban',  'first_name': 'James',     'last_name': 'Chen',    'email': 'james@urban.com',   'password': 'Owner@1234'},
    {'username': 'owner_modern', 'first_name': 'Darius',    'last_name': 'Williams','email': 'darius@modern.com', 'password': 'Owner@1234'},
]

SALONS = [
    {
        'salon_name': 'Elite Barber Studio',
        'address': '42 Prestige Avenue, Downtown',
        'city': 'New York',
        'contact_number': '+1-212-555-0101',
        'description': 'Premium barbershop experience in the heart of Manhattan. Our master barbers specialize in classic and modern cuts, hot towel shaves, and beard grooming. Walk in looking ordinary, walk out extraordinary.',
        'rating': 4.9,
        'owner_idx': 0,
    },
    {
        'salon_name': 'Urban Style Salon',
        'address': '15 Trend Street, Midtown',
        'city': 'Los Angeles',
        'contact_number': '+1-310-555-0202',
        'description': 'Where creativity meets precision. Urban Style Salon blends street-culture aesthetics with technical barbering excellence. Fades, tapers, designs — we do it all with passion.',
        'rating': 4.7,
        'owner_idx': 1,
    },
    {
        'salon_name': 'Modern Fade Salon',
        'address': '8 Groove Boulevard, Westside',
        'city': 'Chicago',
        'contact_number': '+1-312-555-0303',
        'description': 'Chicago\'s premier fade specialists. Our team of certified barbers delivers flawless skin fades, taper fades, and creative hair designs. Booking in advance is recommended — we\'re that good.',
        'rating': 4.8,
        'owner_idx': 2,
    },
    {
        'salon_name': 'The Gentleman\'s Club',
        'address': '99 Classic Row, Uptown',
        'city': 'New York',
        'contact_number': '+1-212-555-0404',
        'description': 'Old-school charm meets new-school expertise. Traditional straight-razor shaves, classic pompadours, and luxury beard oils await you at The Gentleman\'s Club.',
        'rating': 4.6,
        'owner_idx': 0,
    },
    {
        'salon_name': 'Fresh Cutz',
        'address': '3 Vibe Lane, East Side',
        'city': 'Miami',
        'contact_number': '+1-305-555-0505',
        'description': 'Miami\'s hottest urban barbershop. Fresh Cutz keeps you looking sharp for the beach, the club, or the boardroom. High-energy atmosphere, top-tier skills.',
        'rating': 4.5,
        'owner_idx': 1,
    },
]

SERVICES_TEMPLATE = [
    {'name': 'Classic Haircut',      'category': 'haircut',   'price': 25, 'duration_minutes': 30, 'icon': '✂️'},
    {'name': 'Skin Fade',            'category': 'haircut',   'price': 35, 'duration_minutes': 45, 'icon': '💈'},
    {'name': 'Beard Trim & Shape',   'category': 'beard',     'price': 20, 'duration_minutes': 20, 'icon': '🪒'},
    {'name': 'Hot Towel Shave',      'category': 'beard',     'price': 30, 'duration_minutes': 30, 'icon': '🪒'},
    {'name': 'Haircut + Beard Combo','category': 'combo',     'price': 45, 'duration_minutes': 60, 'icon': '💎'},
    {'name': 'Hair Color',           'category': 'color',     'price': 65, 'duration_minutes': 90, 'icon': '🎨'},
    {'name': 'Scalp Treatment',      'category': 'treatment', 'price': 40, 'duration_minutes': 45, 'icon': '💆'},
]

BARBERS_TEMPLATE = [
    {'name': 'Alex Rivera',   'specialization': 'fades',   'experience': 8,  'rating': 4.9, 'bio': 'Fade master with 8 years cutting for celebrities and everyday clients.'},
    {'name': 'Sam Chen',      'specialization': 'modern',  'experience': 6,  'rating': 4.8, 'bio': 'Trained in Tokyo. Creates textured, movement-driven modern cuts.'},
    {'name': 'Troy Williams', 'specialization': 'classic', 'experience': 12, 'rating': 4.7, 'bio': 'Old-school techniques, timeless results. Pompadours are his specialty.'},
    {'name': 'Leo Torres',    'specialization': 'beard',   'experience': 5,  'rating': 4.8, 'bio': 'Beard sculptor. Straight-razor shaves and precision beard designs.'},
]


class Command(BaseCommand):
    help = 'Populates SalonSphere with sample data for demonstration'

    def handle(self, *args, **options):
        self.stdout.write('\n🌱 Seeding SalonSphere...\n')

        # Create owners
        owner_users = []
        for data in OWNERS:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name':  data['last_name'],
                    'email':      data['email'],
                }
            )
            if created:
                user.set_password(data['password'])
                user.save()
                UserProfile.objects.create(user=user, role='owner', phone='+1-555-0001')
                self.stdout.write(f"  👤 Owner: {user.username} / {data['password']}")
            owner_users.append(user)

        # Create a sample customer
        cust, created = User.objects.get_or_create(
            username='customer1',
            defaults={'first_name': 'John', 'last_name': 'Doe', 'email': 'john@example.com'}
        )
        if created:
            cust.set_password('Customer@1234')
            cust.save()
            UserProfile.objects.create(user=cust, role='customer', city='New York')
            self.stdout.write(f'  👤 Customer: customer1 / Customer@1234')

        # Create salons
        salon_objs = []
        for data in SALONS:
            owner = owner_users[data['owner_idx']]
            salon, created = Salon.objects.get_or_create(
                salon_name=data['salon_name'],
                defaults={
                    'owner':          owner,
                    'address':        data['address'],
                    'city':           data['city'],
                    'contact_number': data['contact_number'],
                    'description':    data['description'],
                    'rating':         data['rating'],
                }
            )
            salon_objs.append(salon)
            if created:
                # Add services
                for svc_data in SERVICES_TEMPLATE:
                    Service.objects.get_or_create(
                        salon=salon,
                        name=svc_data['name'],
                        defaults=svc_data
                    )
                # Add barbers
                for b_data in BARBERS_TEMPLATE[:2]:  # 2 barbers per salon
                    Barber.objects.get_or_create(
                        salon=salon,
                        name=b_data['name'],
                        defaults=b_data
                    )
                self.stdout.write(f'  🏪 Salon: {salon.salon_name} ({salon.city})')

        self.stdout.write(self.style.SUCCESS(
            f'\n✨ Done! Created {len(salon_objs)} salons with barbers and services.\n'
            f'\n🔐 Login credentials:\n'
            f'   Admin:    python manage.py createsuperuser\n'
            f'   Owner 1:  owner_elite / Owner@1234\n'
            f'   Owner 2:  owner_urban / Owner@1234\n'
            f'   Owner 3:  owner_modern / Owner@1234\n'
            f'   Customer: customer1 / Customer@1234\n'
            f'\n🚀 Run: python manage.py runserver\n'
        ))
