import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("pizzeria", "0004_site_completion")]
    operations = [
        migrations.AlterField(
            model_name="promocode",
            name="discount_percent",
            field=models.PositiveSmallIntegerField(
                validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(90)],
                verbose_name="Скидка, %",
            ),
        ),
    ]
