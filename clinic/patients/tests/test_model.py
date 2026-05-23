from django.test import TestCase
from drug.models import Drug
from patients.models import Patient


class PatientTest(TestCase):

    def setUp(self):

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

    def test_patient_creation(self):

        self.assertEqual(self.patient.first_name, "Ali")
        self.assertEqual(self.patient.file_number, "P001")

    def test_patient_str(self):

        self.assertEqual(str(self.patient), "Ali Ahmadi")
