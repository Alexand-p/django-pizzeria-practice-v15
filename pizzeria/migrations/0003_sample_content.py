from django.db import migrations


def add_examples(apps, schema_editor):
    News = apps.get_model('pizzeria', 'News')
    PromoCode = apps.get_model('pizzeria', 'PromoCode')
    Vacancy = apps.get_model('pizzeria', 'Vacancy')
    News.objects.get_or_create(title='Добро пожаловать в нашу пиццерию!', defaults={'body': 'Мы обновили сайт: здесь доступны меню, новости, отзывы посетителей и промокоды.'})
    PromoCode.objects.get_or_create(code='STUDENT10', defaults={'description': 'Учебная скидка на пиццу', 'discount_percent': 10})
    Vacancy.objects.get_or_create(title='Курьер', defaults={'description': 'Доставка заказов по городу. Гибкий график, ответственность и пунктуальность.'})


def remove_examples(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [('pizzeria', '0002_site_content')]
    operations = [migrations.RunPython(add_examples, remove_examples)]
