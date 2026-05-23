from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token
from django.contrib.auth import get_user_model
from drug.models import Drug

User = get_user_model()


class DrugAPITests(APITestCase):

    def setUp(self):
        # ایجاد کاربر و توکن
        self.user = User.objects.create_user(username="test2", password="password123")
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)

        # ایجاد دارو
        self.drug = Drug.objects.create(
            name="بوپرنورفین", unit="tablet", price=60000
        )

        # URL ها
        self.list_url = "/api/drugs/"
        self.detail_url = f"/api/drugs/{self.drug.id}/"

    def test_list_drugs(self):
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

    def test_create_drug(self):
        data = {
            "name": "متادون",
            "unit": "ml",
            "price": 20000
        }
        res = self.client.post(self.list_url, data, format="json")

        self.assertEqual(res.status_code, 201)
        self.assertEqual(Drug.objects.count(), 2)

    def test_retrieve_drug(self):
        res = self.client.get(self.detail_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["name"], "بوپرنورفین")

    def test_update_drug(self):
        data = {
            "name": "بوپرنورفین تغییر یافته",
            "unit": "tablet",
            "price": 70000
        }
        res = self.client.put(self.detail_url, data, format="json")

        self.assertEqual(res.status_code, 200)
        updated = Drug.objects.get(id=self.drug.id)
        self.assertEqual(updated.price, 70000)

    def test_delete_drug(self):
        res = self.client.delete(self.detail_url)
        self.assertEqual(res.status_code, 204)
        self.assertEqual(Drug.objects.count(), 0)

    def test_cannot_access_without_token(self):
        client = APIClient()
        res = client.get(self.list_url)
        self.assertEqual(res.status_code, 401)
