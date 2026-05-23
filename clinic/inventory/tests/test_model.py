from decimal import Decimal
from django.urls import reverse
from django.test import TestCase
from django.contrib.auth import get_user_model

from drug.models import Drug
from patients.models import Patient
from inventory.models import Warehouse, InventoryItem, InventoryTransaction

User = get_user_model()


class InventoryTest(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="admin",
            password="123"
        )

        self.drug = Drug.objects.create(
            name="Methadone",
            unit="ml",
            price=50000
        )

        self.warehouse = Warehouse.objects.create(
            name="Main Warehouse"
        )

        self.patient = Patient.objects.create(
            first_name="Ali",
            last_name="Ahmadi",
            national_code="1234567890",
            file_number="P001",
            drug=self.drug
        )


    def test_inventory_item_creation(self):

        item = InventoryItem.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            quantity=100
        )

        self.assertEqual(item.quantity, 100)

    def test_inventory_transaction_add(self):

        transaction = InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type="ADD",
            quantity=50,
            created_by=self.user
        )

        self.assertEqual(transaction.transaction_type, "ADD")

    def test_remove_transaction_with_patient_debt(self):
        quantity = Decimal("5")
        unit_price = Decimal("15000")
        paid_amount = Decimal("30000")  # total = 75000 => debt = 45000
        total_price = quantity * unit_price
        remaining_debt = total_price - paid_amount

        tx = InventoryTransaction.objects.create(
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            paid_amount=paid_amount,
            remaining_debt=remaining_debt,
            created_by=self.user,
            patient=self.patient,
            reason="تحویل تستی",
        )

        self.assertEqual(tx.total_price, Decimal("75000"))
        self.assertEqual(tx.remaining_debt, Decimal("45000"))
        self.assertEqual(tx.patient, self.patient)

