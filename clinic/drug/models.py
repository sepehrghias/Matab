from django.db import models

class Drug(models.Model):

    UNIT_CHOICES = (
        ("ml", "میلی‌لیتر"),
        ("tablet", "قرص"),
        ("bottle", "بطری"),
    )

    name = models.CharField(max_length=200, verbose_name="نام دارو")
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, verbose_name="واحد مصرف")
    price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="قیمت (ریال)")

    class Meta:
        verbose_name = "دارو"
        verbose_name_plural = "داروها"

    def __str__(self):
        return self.name
