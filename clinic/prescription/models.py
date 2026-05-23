from django.db import models
from django.conf import settings

from patients.models import Patient
from drug.models import Drug


class Prescription(models.Model):

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name="بیمار")

    drug = models.ForeignKey(Drug, on_delete=models.PROTECT, verbose_name="دارو")

    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="مقدار")

    next_visit_date = models.DateField(null=True, blank=True, verbose_name="تاریخ مراجعه بعدی")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="ثبت‌کننده"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ نسخه")

    class Meta:
        verbose_name = "نسخه"
        verbose_name_plural = "نسخه‌ها"

    def __str__(self):
        return f"{self.patient}: - {self.amount} {self.drug}"
