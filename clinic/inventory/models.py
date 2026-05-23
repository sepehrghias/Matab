from django.db import models
from drug.models import Drug
from patients.models import Patient
from django.conf import settings

class Warehouse(models.Model):

    name = models.CharField(max_length=100, verbose_name="نام انبار")
    location = models.CharField(max_length=200, blank=True, null=True, verbose_name="محل انبار")

    class Meta:
        verbose_name = "انبار"
        verbose_name_plural = "انبارها"

    def __str__(self):
        return self.name

class InventoryItem(models.Model):

    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, verbose_name="دارو")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name="انبار")

    quantity = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="موجودی")

    class Meta:
        verbose_name = "موجودی انبار"
        verbose_name_plural = "موجودی‌های انبار"
        unique_together = ('drug', 'warehouse')

class InventoryTransaction(models.Model):

    TRANSACTION_ADD = "ADD"
    TRANSACTION_REMOVE = "REMOVE"

    TRANSACTION_TYPE_CHOICES = (
        (TRANSACTION_ADD, "ورود / خرید"),
        (TRANSACTION_REMOVE, "خروج / تحویل به بیمار"),
    )

    drug = models.ForeignKey(Drug, on_delete=models.CASCADE, verbose_name="دارو")
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, verbose_name="انبار")

    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES, verbose_name="نوع تراکنش")

    quantity = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="مقدار")

    reason = models.CharField(max_length=255, blank=True, null=True, verbose_name="توضیحات")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="ثبت‌کننده"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ثبت")

    # --- حسابداری ---
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="inventory_transactions",
        verbose_name="بیمار",
    )
    unit_price = models.DecimalField(max_digits=12, decimal_places=0,verbose_name="قیمت واحد", default=0)
    total_price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        verbose_name="مبلغ کل",
    )
    paid_amount = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        verbose_name="مبلغ پرداخت‌شده",
    )
    remaining_debt = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        default=0,
        verbose_name="بدهی باقی‌مانده",
    )

    class Meta:
        verbose_name = "تراکنش انبار"
        verbose_name_plural = "تراکنش‌های انبار"

