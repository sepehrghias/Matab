from decimal import Decimal

from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.utils import timezone
from django.urls import reverse
from drug.models import Drug
from django.contrib.auth import get_user_model
from patients.models import Patient
from inventory.models import Warehouse, InventoryItem, InventoryTransaction
from prescription.models import Prescription
from django.conf import settings # برای دسترسی به USER_MODEL
# from rest_framework_simplejwt.tokens import RefreshToken # اگر نیاز به احراز هویت دارید

User = get_user_model()
class BaseAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)
        self.drug = Drug.objects.create(
            name="استامینوفن",
            unit="tablet",
            price=20000
        )

        # --- ایجاد اشیاء پایه ---
        self.patient = Patient.objects.create(
            first_name="علی",
            last_name="اکبری",
            national_code="1234567890",
            file_number="MR-001",
            drug=self.drug
        )

        self.warehouse = Warehouse.objects.create(name="انبار اصلی")
        # اطمینان از وجود موجودی کافی برای تست‌ها
        self.item = InventoryItem.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            quantity=Decimal("100.00")  # این باید Decimal باشد
        )


class PrescriptionAPITests(BaseAPITestCase):

    def setUp(self):
        super().setUp()
        self.prescription = Prescription.objects.create(
            patient=self.patient,
            drug=self.drug,
            amount=Decimal("2.00"),
            next_visit_date=timezone.now().date(),
            created_by=self.user,
        )

    def test_list_prescriptions(self):
        url = reverse("prescription-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # حداقل یک نسخه باید باشد (همانی که در setUp ساختیم)
        self.assertGreaterEqual(len(response.data), 1)

    def test_retrieve_prescription(self):
        url = reverse("prescription-detail", args=[self.prescription.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.prescription.id)
        self.assertEqual(response.data["patient"], self.patient.id)
        self.assertEqual(response.data["drug"], self.drug.id)

    def test_create_prescription_simple(self):
        """
        تست CRUD ساده ViewSet (بدون create_and_deliver).
        perform_create باید created_by را برابر user قرار دهد.
        """
        url = reverse("prescription-list")
        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "3.50",
            "next_visit_date": timezone.now().date().isoformat(),
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

        pres = Prescription.objects.get(id=response.data["id"])
        self.assertEqual(pres.patient, self.patient)
        self.assertEqual(pres.drug, self.drug)
        self.assertEqual(pres.amount, Decimal("3.50"))
        self.assertEqual(pres.created_by, self.user)

    def test_update_prescription(self):
        url = reverse("prescription-detail", args=[self.prescription.id])
        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "5.00",
            "next_visit_date": timezone.now().date().isoformat(),
        }

        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        self.prescription.refresh_from_db()
        self.assertEqual(self.prescription.amount, Decimal("5.00"))

    def test_delete_prescription(self):
        url = reverse("prescription-detail", args=[self.prescription.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Prescription.objects.filter(id=self.prescription.id).exists())


    def test_create_and_deliver_success(self):
        url = reverse("prescription-create-and-deliver")

        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "3.00",
            "warehouse": self.warehouse.id,
            "unit_price": "70000",
            "paid_amount": "100000",
            "next_visit_date": "2025-01-01",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)

        # نسخه ساخته شده
        self.assertTrue(Prescription.objects.filter(patient=self.patient, drug=self.drug, amount=Decimal("3.00")).exists())
        prescription = Prescription.objects.get(id=response.data["id"])

        # موجودی کاهش یافته
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, Decimal("97.00"))  # 100 - 3

        # تراکنش مالی ثبت شده
        transaction = InventoryTransaction.objects.filter(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            patient=self.patient,
            reason__icontains=str(prescription.id),
        ).first()
        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.quantity, Decimal("3.00"))
        self.assertEqual(transaction.unit_price, Decimal("70000"))
        self.assertEqual(transaction.total_price, Decimal('210000'))
        self.assertEqual(transaction.paid_amount, Decimal("100000"))
        self.assertEqual(transaction.remaining_debt, Decimal("110000"))

        # بدهی بیمار به‌روزرسانی شده
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.debt, Decimal("110000"))

        # پاسخ API شامل فیلدهای مالی
        self.assertEqual(response.data["total_price"], "210000.00")
        self.assertEqual(response.data["paid_amount"], "100000")
        self.assertEqual(response.data["remaining_debt"], "110000.00")


    def test_create_and_deliver_insufficient_inventory(self):
        # موجودی فعلی 100 است. درخواست 200 → باید خطا بدهد.
        url = reverse("prescription-create-and-deliver")

        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "200.00",
            "warehouse": self.warehouse.id,
            "unit_price": "50000",
            "paid_amount": "50000",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("موجودی", response.data["detail"])

        # نه نسخه‌ای ساخته شود، نه تراکنشی، نه موجودی کم شود
        self.assertEqual(Prescription.objects.count(), 1)  # فقط نسخه setUp
        self.assertEqual(InventoryTransaction.objects.count(), 0)
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, Decimal("100.00"))

    def test_create_and_deliver_invalid_decimal(self):
        url = reverse("prescription-create-and-deliver")

        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "abc",      # نامعتبر
            "warehouse": self.warehouse.id,
            "unit_price": "70000",
            "paid_amount": "100000",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("نامعتبر", response.data["detail"])


    def test_create_and_deliver_paid_more_than_total(self):
        url = reverse("prescription-create-and-deliver")

        data = {
            "patient": self.patient.id,
            "drug": self.drug.id,
            "amount": "1.00",
            "warehouse": self.warehouse.id,
            "unit_price": "50000",
            "paid_amount": "60000",  # بیشتر از total_price=50000
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("paid_amount", response.data["detail"])

    def test_create_and_deliver_missing_required_fields(self):
        url = reverse("prescription-create-and-deliver")

        data = {
            # "patient": self.patient.id,  عمداً حذف شده
            "drug": self.drug.id,
            "amount": "1.00",
            "warehouse": self.warehouse.id,
            "unit_price": "50000",
            "paid_amount": "30000",
        }

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("الزامی هستند", response.data["detail"])

    def test_by_patient_success(self):
        # قبلاً در setUp یک نسخه برای patient ایجاد کرده‌ایم
        # یک نسخه دیگر هم اضافه می‌کنیم:
        Prescription.objects.create(
            patient=self.patient,
            drug=self.drug,
            amount=Decimal("4.00"),
            created_by=self.user,
        )

        url = reverse("prescription-by-patient", kwargs={"patient_id": self.patient.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # باید حداقل دو نسخه این بیمار را برگرداند
        self.assertGreaterEqual(len(response.data), 2)
        for item in response.data:
            self.assertEqual(item["patient"], self.patient.id)

    def test_by_patient_not_found(self):
        url = reverse("prescription-by-patient", kwargs={"patient_id": 99999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("بیمار یافت نشد", response.data["detail"])

