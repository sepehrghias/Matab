from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from patients.models import Patient
from drug.models import Drug
from inventory.models import InventoryTransaction, Warehouse


User = get_user_model()


class PatientPayDebtAPITests(APITestCase):
    def setUp(self):
        # ایجاد یوزر و لاگین
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client.force_authenticate(self.user)

        # ایجاد یک دارو برای وابستگی ForeignKey
        self.drug = Drug.objects.create(
            name="متادون", unit="ml", price=20000
        )

        # بیمار پایه
        self.patient = Patient.objects.create(
            first_name="Ali",
            last_name="Ahmadi",
            drug=self.drug,
            national_code="1234567890",
            file_number="F-001",
            debt=Decimal("300000"),
        )

        self.warehouse = Warehouse.objects.create(
            name="Main Warehouse",
            location="Test Location",
        )

        # آدرس اکشن pay-debt
        # اگر basename دیگری داری (مثلاً 'patient'), این را عوض کن: 'patient-pay-debt'
        self.pay_debt_url = reverse(
            "patient-pay-debt",
            kwargs={"pk": self.patient.pk},
        )

        # --- سناریوی موفق: پرداخت بخشی از بدهی ---

    def test_pay_debt_partial_payment(self):
        """
        اگر amount کمتر از بدهی بیمار باشد، باید:
        - روی تراکنش‌های REMOVE با remaining_debt>0 اعمال شود
        - بدهی بیمار کاهش یابد
        - paid_amount و remaining_debt تراکنش‌ها اصلاح شود
        """

        # tx1: total_price = 200000, paid = 50000, debt = 150000
        InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("2"),  # برای مثال
            patient=self.patient,
            unit_price=Decimal("100000"),
            total_price=Decimal("200000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("150000"),
        )

        # tx2: total_price = 200000, paid = 50000, debt = 150000
        InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("2"),
            patient=self.patient,
            unit_price=Decimal("100000"),
            total_price=Decimal("200000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("150000"),
        )

        # پرداخت 100000
        payload = {"amount": 100000}

        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "پرداخت ثبت شد.")
        # ویو مقدار را با str(...) برمی‌گرداند
        self.assertEqual(response.data["paid_amount"], "100000")
        self.assertEqual(response.data["remaining_patient_debt"], "200000")

        # رفرش از DB
        tx1, tx2 = InventoryTransaction.objects.filter(
            patient=self.patient,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
        ).order_by("created_at")

        tx1.refresh_from_db()
        tx2.refresh_from_db()
        self.patient.refresh_from_db()

        # پرداخت 100000 اول روی tx1 اعمال می‌شود
        self.assertEqual(tx1.paid_amount, Decimal("150000"))  # 50000 + 100000
        self.assertEqual(tx1.remaining_debt, Decimal("50000"))  # 150000 - 100000

        # tx2 تغییری نمی‌کند
        self.assertEqual(tx2.paid_amount, Decimal("50000"))
        self.assertEqual(tx2.remaining_debt, Decimal("150000"))

        # بدهی بیمار از 300000 به 200000
        self.assertEqual(self.patient.debt, Decimal("200000"))

        # --- سناریوی موفق: پرداخت بیشتر از بدهی (مازاد نادیده گرفته می‌شود) ---

    def test_pay_debt_more_than_current_debt(self):
        """
        اگر amount بیشتر از بدهی بیمار باشد، فقط تا سقف بدهی استفاده می‌شود.
        """

        # بدهی بیمار 300000 است
        # یک تراکنش با debt 300000
        InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("3"),
            patient=self.patient,
            unit_price=Decimal("100000"),
            total_price=Decimal("300000"),
            paid_amount=Decimal("0"),
            remaining_debt=Decimal("300000"),
        )

        payload = {"amount": 500000}  # بیشتر از 300000

        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "پرداخت ثبت شد.")
        # کل بدهی 300000 پرداخت می‌شود
        self.assertEqual(response.data["paid_amount"], "300000")
        self.assertEqual(response.data["remaining_patient_debt"], "0")

        tx = InventoryTransaction.objects.get(
            patient=self.patient,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
        )
        tx.refresh_from_db()
        self.patient.refresh_from_db()

        self.assertEqual(tx.paid_amount, Decimal("300000"))
        self.assertEqual(tx.remaining_debt, Decimal("0"))
        self.assertEqual(self.patient.debt, Decimal("0"))

        # --- فقط تراکنش‌های REMOVE با remaining_debt>0 هدف قرار گرفته می‌شوند ---

    def test_pay_debt_only_remove_transactions_with_remaining_debt(self):
        """
        باید فقط تراکنش‌های نوع REMOVE که remaining_debt>0 دارند تحت تأثیر قرار گیرند.
        """

        # تراکنش REMOVE با بدهی: total=100000, paid=0, debt=100000
        tx_remove_with_debt = InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("1"),
            patient=self.patient,
            unit_price=Decimal("100000"),
            total_price=Decimal("100000"),
            paid_amount=Decimal("0"),
            remaining_debt=Decimal("100000"),
        )

        # تراکنش REMOVE ولی بدون بدهی: total=50000, paid=50000, debt=0
        tx_remove_no_debt = InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("1"),
            patient=self.patient,
            unit_price=Decimal("50000"),
            total_price=Decimal("50000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("0"),
        )

        # تراکنش ADD (خرید برای انبار) که نباید تحت تأثیر قرار بگیرد
        tx_add = InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("10"),
            patient=None,
            unit_price=Decimal("20000"),
            total_price=Decimal("200000"),
            paid_amount=Decimal("100000"),
            remaining_debt=Decimal("100000"),
        )

        # پرداخت 50000 → نصف بدهی tx_remove_with_debt
        payload = {"amount": 50000}
        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["detail"], "پرداخت ثبت شد.")

        tx_remove_with_debt.refresh_from_db()
        tx_remove_no_debt.refresh_from_db()
        tx_add.refresh_from_db()
        self.patient.refresh_from_db()

        # نصف بدهی tx_remove_with_debt کم می‌شود
        self.assertEqual(tx_remove_with_debt.paid_amount, Decimal("50000"))
        self.assertEqual(tx_remove_with_debt.remaining_debt, Decimal("50000"))

        # این دو هیچ تغییری نمی‌کنند
        self.assertEqual(tx_remove_no_debt.paid_amount, Decimal("50000"))
        self.assertEqual(tx_remove_no_debt.remaining_debt, Decimal("0"))

        self.assertEqual(tx_add.paid_amount, Decimal("100000"))
        self.assertEqual(tx_add.remaining_debt, Decimal("100000"))

        # --- خطا: amount ارسال نشده ---

    def test_pay_debt_missing_amount(self):
        payload = {}  # بدون amount
        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["detail"], "amount الزامی است.")

        # --- خطا: amount نامعتبر (غیر عددی) ---

    def test_pay_debt_invalid_amount_type(self):
        payload = {"amount": "invalid-number"}
        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["detail"], "amount نامعتبر است.")

        # --- خطا: amount <= 0 ---

    def test_pay_debt_non_positive_amount(self):
        for value in [0, -1000]:
            payload = {"amount": value}
            response = self.client.post(self.pay_debt_url, payload, format="json")

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertEqual(
                response.data["detail"],
                "amount باید بزرگتر از صفر باشد.",
            )

        # --- خطا: بیمار بدهی ندارد ---

    def test_pay_debt_patient_has_no_debt(self):
        # بیمار بدون بدهی
        self.patient.debt = Decimal("0")
        self.patient.save()

        payload = {"amount": 100000}
        response = self.client.post(self.pay_debt_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["detail"],
            "این بیمار بدهی ثبت‌شده ندارد.",
        )

        # --- خطا: بیمار پیدا نشد (404) ---

    def test_pay_debt_patient_not_found(self):
        url = reverse("patient-pay-debt", kwargs={"pk": 99999})
        payload = {"amount": 100000}
        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["detail"], "بیمار یافت نشد.")