from django.db import migrations


def update_staff_photos(apps, schema_editor):
    StaffContact = apps.get_model("pizzeria", "StaffContact")
    photo_by_email = {
        "admin@pizzeria.example": "images/staff-alexey.png",
        "orders@pizzeria.example": "images/staff-olga.png",
        "delivery@pizzeria.example": "images/staff-andrey.png",
    }
    for email, photo in photo_by_email.items():
        StaffContact.objects.filter(email=email).update(photo=photo)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("pizzeria", "0005_limit_promo_discount"),
    ]

    operations = [
        migrations.RunPython(update_staff_photos, noop_reverse),
    ]
