from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone
import django.core.validators


class Migration(migrations.Migration):
    dependencies = [
        ('pizzeria', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(name='News', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=180, verbose_name='Заголовок')),
            ('body', models.TextField(verbose_name='Текст новости')),
            ('published_at', models.DateTimeField(default=django.utils.timezone.now, verbose_name='Дата публикации')),
            ('is_published', models.BooleanField(default=True, verbose_name='Опубликована')),
        ], options={'ordering': ['-published_at'], 'verbose_name': 'Новость', 'verbose_name_plural': 'Новости'}),
        migrations.CreateModel(name='Review', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('text', models.TextField(verbose_name='Текст отзыва')),
            ('rating', models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)], verbose_name='Оценка')),
            ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создан')),
            ('author', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL, verbose_name='Автор')),
        ], options={'ordering': ['-created_at'], 'verbose_name': 'Отзыв', 'verbose_name_plural': 'Отзывы'}),
        migrations.CreateModel(name='PromoCode', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('code', models.CharField(max_length=30, unique=True, verbose_name='Код')),
            ('description', models.CharField(max_length=255, verbose_name='Описание')),
            ('discount_percent', models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1)], verbose_name='Скидка, %')),
            ('active', models.BooleanField(default=True, verbose_name='Активен')),
            ('expires_at', models.DateField(blank=True, null=True, verbose_name='Действует до')),
        ], options={'verbose_name': 'Промокод', 'verbose_name_plural': 'Промокоды'}),
        migrations.CreateModel(name='Vacancy', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('title', models.CharField(max_length=150, verbose_name='Должность')),
            ('description', models.TextField(verbose_name='Описание')),
            ('is_active', models.BooleanField(default=True, verbose_name='Активна')),
        ], options={'verbose_name': 'Вакансия', 'verbose_name_plural': 'Вакансии'}),
    ]
