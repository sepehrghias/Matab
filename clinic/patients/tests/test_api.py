from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from drug.models import Drug
from patients.models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):

    def setUp(self):
        # ایجاد کاربر و توکن
        self.user = User.objects.create_user(username="test", password="password123")
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)

        # ایجاد دارو
        self.drug = Drug.objects.create(
            name="متادون", unit="ml", price=20000
        )

        # ایجاد بیمار اولیه
        self.patient = Patient.objects.create(
            first_name="علی",
            last_name="رضایی",
            national_code="1234567890",
            file_number="P0001",
            drug=self.drug,
        )

        # URL ها
        self.list_url = "/api/patients/"
        self.detail_url = f"/api/patients/{self.patient.id}/"

    def test_list_patients(self):
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(len(res.data["results"]), 1)
        self.assertEqual(res.data["results"][0]["drug_name"], "متادون")

    def test_create_patient(self):
        data = {
            "first_name": "مریم",
            "last_name": "کاظمی",
            "national_code": "1112223334",
            "file_number": "P0002",
            "drug": self.drug.id,
        }
        res = self.client.post(self.list_url, data, format="json")

        self.assertEqual(res.status_code, 201)
        self.assertEqual(Patient.objects.count(), 2)

    def test_retrieve_patient(self):
        res = self.client.get(self.detail_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["file_number"], "P0001")

    def test_update_patient(self):
        data = {
            "first_name": "علی اکبر",
            "last_name": "رضایی",
            "national_code": "1234567890",
            "file_number": "P0001",
            "drug": self.drug.id,
        }
        res = self.client.put(self.detail_url, data, format="json")

        self.assertEqual(res.status_code, 200)
        updated = Patient.objects.get(id=self.patient.id)
        self.assertEqual(updated.first_name, "علی اکبر")

    def test_delete_patient(self):
        res = self.client.delete(self.detail_url)
        self.assertEqual(res.status_code, 204)
        self.assertEqual(Patient.objects.count(), 0)

    def test_cannot_access_without_token(self):
        client = APIClient()
        res = client.get(self.list_url)
        self.assertEqual(res.status_code, 401)

    def test_patient_list_search_by_drug_name(self):
        Patient.objects.create(
            first_name="سارا",
            last_name="محمدی",
            national_code="1111111111",
            file_number="P0003",
            drug=self.drug,
        )

        other_drug = Drug.objects.create(
            name="بوپرنورفین", unit="tablet", price=50000
        )
        Patient.objects.create(
            first_name="رضا",
            last_name="کریمی",
            national_code="2222222222",
            file_number="P0004",
            drug=other_drug,
        )

        res = self.client.get(self.list_url, {"search": "متادون"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["count"], 2)
        self.assertEqual(len(res.data["results"]), 2)

    def test_patient_list_search_by_file_number(self):
        res = self.client.get(self.list_url, {"search": "P0001"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["file_number"], "P0001")

    def test_patient_list_is_paginated_by_twenty(self):
        for index in range(2, 24):
            Patient.objects.create(
                first_name=f"Patient{index}",
                last_name="Test",
                national_code=f"{index:010d}",
                file_number=f"P{index:04d}",
                drug=self.drug,
            )

        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["count"], 23)
        self.assertEqual(len(res.data["results"]), 20)
        self.assertIsNotNone(res.data["next"])

        second_page = self.client.get(self.list_url, {"page": 2})
        self.assertEqual(second_page.status_code, 200)
        self.assertEqual(len(second_page.data["results"]), 3)
