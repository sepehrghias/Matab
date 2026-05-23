from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from drug.models import Drug
from patients.models import Patient
from inventory.models import (
    Warehouse,
    InventoryItem,
    InventoryTransaction,
)

User = get_user_model()


class BaseAPITestCase(APITestCase):
    """
    کلاس پایه برای ساخت یوزر، لاگین، و داده‌های اولیه (دارو + انبار).
    """
    def setUp(self):
        # کاربر
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

        # یک دارو
        self.drug = Drug.objects.create(
            name="Methadone",
            unit="ml",
            price=20000,
        )

        # یک انبار
        self.warehouse = Warehouse.objects.create(
            name="Main Warehouse",
            location="Clinic 1",
        )

        # آیتم موجودی
        self.inventory_item = InventoryItem.objects.create(
            warehouse=self.warehouse,
            drug=self.drug,
            quantity=Decimal("0"),
        )

        self.patient = Patient.objects.create(
            first_name="علی",
            last_name="رضایی",
            national_code="1234567890",
            debt=Decimal("0"),
            file_number="P001",
            drug=self.drug
        )

class WarehouseAPITests(BaseAPITestCase):
    def test_list_warehouses(self):
        url = reverse("warehouse-list")  # از basename="warehouse" در router
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # حداقل یک رکورد داریم
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], self.warehouse.name)

    def test_create_warehouse(self):
        url = reverse("warehouse-list")
        data = {
            "name": "Secondary Warehouse",
            "location": "Clinic 2",
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Warehouse.objects.count(), 2)
        self.assertEqual(response.data["name"], data["name"])

    def test_retrieve_warehouse(self):
        url = reverse("warehouse-detail", args=[self.warehouse.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.warehouse.id)

    def test_update_warehouse(self):
        url = reverse("warehouse-detail", args=[self.warehouse.id])
        data = {
            "name": "Updated Warehouse",
            "location": "New Location",
        }
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.warehouse.refresh_from_db()
        self.assertEqual(self.warehouse.name, "Updated Warehouse")

    def test_delete_warehouse(self):
        url = reverse("warehouse-detail", args=[self.warehouse.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Warehouse.objects.count(), 0)

# ok

class InventoryItemAPITests(BaseAPITestCase):

    def test_list_inventory_items(self):
        url = reverse("inventoryitem-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

        # چون warehouse یک object است، باید id اش را چک کنیم
        self.assertEqual(response.data[0]["warehouse"]["id"], self.warehouse.id)

    def test_create_inventory_item(self):
        new_wh = Warehouse.objects.create(name="Other WH", location="L2")
        url = reverse("inventoryitem-list")

        data = {
            "warehouse_id": new_wh.id,   # اصلاح شد
            "drug_id": self.drug.id,     # اصلاح شد
            "quantity": "10.00",
        }

        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(InventoryItem.objects.count(), 2)

        # در خروجی warehouse یک object است
        self.assertEqual(response.data["warehouse"]["id"], new_wh.id)
        self.assertEqual(response.data["drug"]["id"], self.drug.id)

    def test_retrieve_inventory_item(self):
        url = reverse("inventoryitem-detail", args=[self.inventory_item.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data["id"], self.inventory_item.id)
        self.assertEqual(response.data["warehouse"]["id"], self.warehouse.id)
        self.assertEqual(response.data["drug"]["id"], self.drug.id)

    def test_update_inventory_item(self):
        url = reverse("inventoryitem-detail", args=[self.inventory_item.id])

        data = {
            "warehouse_id": self.warehouse.id,   # اصلاح شد
            "drug_id": self.drug.id,             # اصلاح شد
            "quantity": "5.00",
        }

        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        self.inventory_item.refresh_from_db()
        self.assertEqual(self.inventory_item.quantity, Decimal("5.00"))

    def test_delete_inventory_item(self):
        url = reverse("inventoryitem-detail", args=[self.inventory_item.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(InventoryItem.objects.count(), 0)

#ok

class InventoryTransactionAPITests(BaseAPITestCase):
    def test_list_transactions(self):
        # اول یک تراکنش بسازیم
        InventoryTransaction.objects.create(
            warehouse=self.warehouse,
            drug=self.drug,
            quantity=Decimal("10.00"),
            transaction_type="ADD",
            created_by=self.user,
        )
        url = reverse("inventorytransaction-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["transaction_type"], "ADD")

# Ok but need other CRUD

class InventoryOperationsAPITests(BaseAPITestCase):
    def test_add_and_remove_stock_flow(self):
        # --- ۱) خرید (add_stock) ---
        add_payload = {
            "warehouse": self.warehouse.id,
            "drug": self.drug.id,
            "quantity": "10",
            "unit_price": "50000",
            "paid_amount": "300000",  # total = 500000 => debt = 200000
            "reason": "خرید آزمایشی",
        }

        url = reverse("inventory-operations-add-stock")
        response = self.client.post(url, add_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        # بررسی مقادیر برگشتی
        self.assertEqual(response.data["total_price"], "500000")
        self.assertEqual(response.data["paid_amount"], "300000")
        self.assertEqual(response.data["remaining_debt"], "200000")

        # موجودی انبار
        item = InventoryItem.objects.get(warehouse=self.warehouse, drug=self.drug)
        self.assertEqual(item.quantity, Decimal("10"))

        # تراکنش ثبت شده
        tx_add = InventoryTransaction.objects.get(
            warehouse=self.warehouse,
            drug=self.drug,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
        )
        self.assertEqual(tx_add.quantity, Decimal("10"))
        self.assertEqual(tx_add.unit_price, Decimal("50000"))
        self.assertEqual(tx_add.total_price, Decimal("500000"))
        self.assertEqual(tx_add.paid_amount, Decimal("300000"))
        self.assertEqual(tx_add.remaining_debt, Decimal("200000"))
        self.assertEqual(tx_add.created_by, self.user)

        # --- ۲) تحویل به بیمار (remove_stock) ---
        remove_payload = {
            "warehouse": self.warehouse.id,
            "drug": self.drug.id,
            "quantity": "4",
            "patient": self.patient.id,
            "unit_price": "70000",
            "paid_amount": "140000",  # total = 280000 => debt = 140000
            "reason": "تحویل مستقیم",
        }

        url = reverse("inventory-operations-remove-stock")
        response = self.client.post(url, remove_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)

        self.assertEqual(response.data["total_price"], "280000")
        self.assertEqual(response.data["paid_amount"], "140000")
        self.assertEqual(response.data["remaining_debt"], "140000")

        # موجودی بعد از تحویل
        item.refresh_from_db()
        self.assertEqual(item.quantity, Decimal("6"))  # 10 - 4

        # تراکنش REMOVE
        tx_remove = InventoryTransaction.objects.get(
            warehouse=self.warehouse,
            drug=self.drug,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
        )
        self.assertEqual(tx_remove.quantity, Decimal("4"))
        self.assertEqual(tx_remove.unit_price, Decimal("70000"))
        self.assertEqual(tx_remove.total_price, Decimal("280000"))
        self.assertEqual(tx_remove.paid_amount, Decimal("140000"))
        self.assertEqual(tx_remove.remaining_debt, Decimal("140000"))
        self.assertEqual(tx_remove.patient, self.patient)

        # بدهی بیمار باید به اندازه remaining_debt زیاد شده باشد
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.debt, Decimal("140000"))

    def test_remove_stock_insufficient_quantity(self):
        """
        سناریوی خطا: وقتی موجودی کافی نیست باید 400 برگردد.
        """

        # موجودی ایجاد نشده است (۰)
        remove_payload = {
            "warehouse": self.warehouse.id,
            "drug": self.drug.id,
            "quantity": "1",
            "patient": self.patient.id,
            "unit_price": "70000",
            "paid_amount": "0",
        }

        url = reverse("inventory-operations-remove-stock")
        response = self.client.post(url, remove_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("موجودی کافی نیست.", response.data["detail"])
# ok
