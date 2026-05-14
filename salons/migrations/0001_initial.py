from django.conf import settings
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel('UserProfile', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('role', models.CharField(choices=[('customer','Customer'),('owner','Salon Owner')], default='customer', max_length=10)),
            ('phone', models.CharField(blank=True, max_length=15)),
            ('city', models.CharField(blank=True, max_length=100)),
            ('avatar', models.ImageField(blank=True, null=True, upload_to='avatars/')),
            ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel('Salon', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('salon_name', models.CharField(max_length=120)),
            ('address', models.TextField()),
            ('city', models.CharField(db_index=True, max_length=100)),
            ('latitude', models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)),
            ('longitude', models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)),
            ('contact_number', models.CharField(max_length=20)),
            ('description', models.TextField(blank=True)),
            ('rating', models.DecimalField(decimal_places=1, default=0.0, max_digits=3, validators=[django.core.validators.MinValueValidator(0.0), django.core.validators.MaxValueValidator(5.0)])),
            ('salon_image', models.ImageField(blank=True, null=True, upload_to='salons/')),
            ('is_active', models.BooleanField(default=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='salons', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-rating', 'salon_name']}),
        migrations.CreateModel('Service', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('name', models.CharField(max_length=100)),
            ('category', models.CharField(choices=[('haircut','Haircut'),('beard','Beard & Shave'),('color','Hair Color'),('treatment','Treatment'),('combo','Combo Package')], default='haircut', max_length=20)),
            ('price', models.DecimalField(decimal_places=2, max_digits=8)),
            ('duration_minutes', models.PositiveIntegerField(default=30)),
            ('icon', models.CharField(default='✂️', max_length=10)),
            ('is_active', models.BooleanField(default=True)),
            ('salon', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='services', to='salons.salon')),
        ], options={'ordering': ['category', 'price']}),
        migrations.CreateModel('Barber', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('name', models.CharField(max_length=100)),
            ('specialization', models.CharField(choices=[('classic','Classic Cuts'),('modern','Modern Styles'),('fades','Fades & Tapers'),('beard','Beard & Grooming'),('color','Hair Coloring'),('kids','Kids Cuts')], max_length=20)),
            ('experience', models.PositiveIntegerField()),
            ('photo', models.ImageField(blank=True, null=True, upload_to='barbers/')),
            ('rating', models.DecimalField(decimal_places=1, default=5.0, max_digits=3, validators=[django.core.validators.MinValueValidator(1.0), django.core.validators.MaxValueValidator(5.0)])),
            ('availability_status', models.BooleanField(default=True)),
            ('bio', models.TextField(blank=True)),
            ('instagram', models.CharField(blank=True, max_length=60)),
            ('salon', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='barbers', to='salons.salon')),
        ], options={'ordering': ['-rating', 'name']}),
        migrations.CreateModel('Appointment', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('date', models.DateField()),
            ('time', models.CharField(choices=[('09:00','9:00 AM'),('09:30','9:30 AM'),('10:00','10:00 AM'),('10:30','10:30 AM'),('11:00','11:00 AM'),('11:30','11:30 AM'),('12:00','12:00 PM'),('12:30','12:30 PM'),('13:00','1:00 PM'),('13:30','1:30 PM'),('14:00','2:00 PM'),('14:30','2:30 PM'),('15:00','3:00 PM'),('15:30','3:30 PM'),('16:00','4:00 PM'),('16:30','4:30 PM'),('17:00','5:00 PM'),('17:30','5:30 PM'),('18:00','6:00 PM')], max_length=5)),
            ('status', models.CharField(choices=[('pending','Pending'),('approved','Approved'),('completed','Completed'),('cancelled','Cancelled')], default='pending', max_length=15)),
            ('notes', models.TextField(blank=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('updated_at', models.DateTimeField(auto_now=True)),
            ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='appointments', to=settings.AUTH_USER_MODEL)),
            ('salon', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='appointments', to='salons.salon')),
            ('barber', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='appointments', to='salons.barber')),
            ('service', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='appointments', to='salons.service')),
        ], options={'ordering': ['-date','-time'], 'unique_together': {('barber','date','time')}}),
        migrations.CreateModel('HairstyleSuggestion', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('face_shape', models.CharField(choices=[('oval','Oval'),('round','Round'),('square','Square'),('heart','Heart'),('diamond','Diamond')], db_index=True, max_length=20)),
            ('hairstyle_name', models.CharField(max_length=100)),
            ('description', models.TextField()),
            ('image_url', models.URLField(blank=True)),
            ('image', models.ImageField(blank=True, null=True, upload_to='hairstyles/')),
            ('barber_tip', models.CharField(blank=True, max_length=200)),
            ('tags', models.CharField(blank=True, max_length=200)),
            ('is_active', models.BooleanField(default=True)),
        ], options={'ordering': ['face_shape','hairstyle_name']}),
        migrations.CreateModel('Review', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
            ('rating', models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)])),
            ('comment', models.TextField(blank=True)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
            ('salon', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to='salons.salon')),
            ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='reviews', to=settings.AUTH_USER_MODEL)),
        ], options={'ordering': ['-created_at'], 'unique_together': {('salon','user')}}),
    ]
