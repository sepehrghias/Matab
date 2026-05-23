from django.test import TestCase
from drug.models import Drug


class DrugModelTest(TestCase):

    def setUp(self):
        self.drug = Drug.objects.create(
            name="Methadone",
            unit="ml",
            price=50000
        )

    def test_drug_creation(self):
        self.assertEqual(self.drug.name, "Methadone")
        self.assertEqual(self.drug.unit, "ml")

    def test_drug_str(self):
        self.assertEqual(str(self.drug), "Methadone")
