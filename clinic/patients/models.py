from django.db import models
from drug.models import Drug


class Patient(models.Model):

    first_name = models.CharField(max_length=100, verbose_name="نام")
    last_name = models.CharField(max_length=100, verbose_name="نام خانوادگی")

    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, verbose_name="دارو")

    phone = models.CharField(max_length=11, blank=True, null=True, verbose_name="تلفن")
    phone2 = models.CharField(max_length=11, blank=True, null=True, verbose_name="تلفن دوم")

    national_code = models.CharField(max_length=10, verbose_name="کد ملی")

    file_number = models.CharField(max_length=20, unique=True, verbose_name="شماره پرونده")

    last_visit = models.DateTimeField(null=True, blank=True, verbose_name="آخرین مراجعه")

    debt = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="بدهی")

    dosage = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="دوز مصرفی", blank=True, null=True)

    active = models.BooleanField(default=True, verbose_name="فعال")

    class Meta:
        verbose_name = "بیمار"
        verbose_name_plural = "بیماران"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
