from django.test import TestCase
from django.contrib.auth import get_user_model

from drug.models import Drug
from patients.models import Patient
from prescription.models import Prescription

User = get_user_model()


class PrescriptionTest(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="doctor",
            password="123"
        )

        self.drug = Drug.objects.create(
            name="Methadone",
            unit="ml",
            price=50000
        )

        self.patient = Patient.objects.create(
            first_name="Ali",
            last_name="Ahmadi",
            national_code="1234567890",
            file_number="P001",
            drug=self.drug
        )

    def test_prescription_creation(self):

        prescription = Prescription.objects.create(
            patient=self.patient,
            drug=self.drug,
            amount=30,
            created_by=self.user
        )

        self.assertEqual(prescription.amount, 30)

    def test_prescription_str(self):

        prescription = Prescription.objects.create(
            patient=self.patient,
            drug=self.drug,
            amount=30,
            created_by=self.user
        )

        self.assertIn("Ali", str(prescription))
