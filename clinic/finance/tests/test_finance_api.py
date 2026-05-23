from decimal import Decimal
from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from drug.models import Drug
from inventory.models import InventoryTransaction, Warehouse

User = get_user_model()


class FinanceReportAPITests(APITestCase):
    def setUp(self):
        # کاربر و لاگین
        self.user = User.objects.create_user(
            username="finance_tester",
            password="testpass123",
        )
        self.client.force_authenticate(self.user)

        # داده‌های پایه
        self.drug = Drug.objects.create(
            name="Methadone",
            unit="ml",
            price=20000,
        )
        self.warehouse = Warehouse.objects.create(
            name="Main Warehouse",
            location="Test Location",
        )

        # URL ها
        self.summary_url = reverse("finance-report-summary")
        self.monthly_income_url = reverse("finance-report-monthly-income")

    def create_transaction_with_date(self, dt, **kwargs):
        """
        یک رکورد می‌سازد و سپس تاریخ آن را با استفاده از update تغییر می‌دهد
        تا رفتار پیش‌فرض auto_now_add تاریخ مورد نظر ما را خراب نکند.
        """
        # ساخت رکورد (با تاریخ امروز ذخیره می‌شود)
        txn = InventoryTransaction.objects.create(**kwargs)
        # آپدیت مستقیم دیتابیس با تاریخی که به آن پاس داده‌ایم
        InventoryTransaction.objects.filter(pk=txn.pk).update(created_at=dt)
        return txn

    # --------- تست summary (daily) با تراکنش‌های مشخص ---------
    def test_summary_daily_with_transactions(self):
        """
        باید برای period=daily مجموع cost/revenue/profit را فقط در همان روز برگرداند.
        cost = ADD, revenue = REMOVE, profit = revenue - cost
        """

        target_date = date(2026, 4, 10)
        # created_at را عمداً در روزهای مختلف می‌گذاریم تا فیلتر روز درست کار کند.
        dt_in_day = timezone.make_aware(
            timezone.datetime(2026, 4, 10, 12, 0, 0)
        )
        dt_other_day = timezone.make_aware(
            timezone.datetime(2026, 4, 9, 12, 0, 0)
        )

        # تراکنش ADD در روز هدف → cost
        self.create_transaction_with_date(
            dt=dt_in_day,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("10"),
            unit_price=Decimal("10000"),
            total_price=Decimal("100000"),
            paid_amount=Decimal("100000"),
            remaining_debt=Decimal("0"),
        )

        # تراکنش REMOVE در روز هدف → revenue
        self.create_transaction_with_date(
            dt=dt_in_day,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("5"),
            unit_price=Decimal("20000"),
            total_price=Decimal("100000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("50000"),
        )

        # تراکنش ADD در روز دیگر (نباید در آمار وارد شود)
        self.create_transaction_with_date(
            dt=dt_other_day,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("3"),
            unit_price=Decimal("50000"),
            total_price=Decimal("150000"),
            paid_amount=Decimal("150000"),
            remaining_debt=Decimal("0"),
        )

        response = self.client.get(
            self.summary_url,
            {"period": "daily", "date": target_date.isoformat()},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["period"], "daily")
        self.assertEqual(response.data["start_date"], target_date)
        self.assertEqual(response.data["end_date"], target_date)

        # فقط تراکنش‌های روز هدف:
        # cost = 100000 (ADD)
        # revenue = 100000 (REMOVE)
        # profit = 0
        self.assertEqual(response.data["profit"], "-50000")
        self.assertEqual(response.data["revenue"], "50000")
        self.assertEqual(response.data["cost"], "100000")

    # --------- تست summary (monthly) ---------
    def test_summary_monthly(self):
        """
        period=monthly باید تراکنش‌های همان ماه و سال را جمع بزند.
        """

        year = 2026
        month = 4

        # درون ماه: 2 تراکنش
        dt1 = timezone.make_aware(timezone.datetime(year, month, 5, 10, 0, 0))
        dt2 = timezone.make_aware(timezone.datetime(year, month, 20, 15, 30, 0))

        # بیرون از ماه (ماه 5) که نباید شمرده شود
        dt_other_month = timezone.make_aware(
            timezone.datetime(year, 5, 1, 12, 0, 0)
        )

        # ADD درون ماه
        self.create_transaction_with_date(
            dt=dt1,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("5"),
            unit_price=Decimal("10000"),
            total_price=Decimal("50000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("0"),
        )

        # REMOVE درون ماه
        self.create_transaction_with_date(
            dt=dt2,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("3"),
            unit_price=Decimal("20000"),
            total_price=Decimal("60000"),
            paid_amount=Decimal("60000"),
            remaining_debt=Decimal("0"),
        )

        # ADD بیرون ماه
        self.create_transaction_with_date(
            dt=dt_other_month,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("3"),
            unit_price=Decimal("30000"),
            total_price=Decimal("90000"),
            paid_amount=Decimal("60000"),
            remaining_debt=Decimal("30000"),
        )

        response = self.client.get(
            self.summary_url,
            {"period": "monthly", "year": year, "month": month},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["period"], "monthly")
        start_date = date(year, month, 1)
        self.assertEqual(response.data["start_date"], start_date)
        self.assertIsInstance(response.data["end_date"], date)
        self.assertEqual(response.data["end_date"].month, month)
        self.assertEqual(response.data["end_date"].year, year)

        # فقط تراکنش‌های ماه 4:
        # cost = 50000
        # revenue = 60000
        # profit = 10000
        self.assertEqual(response.data["cost"], "50000")
        self.assertEqual(response.data["revenue"], "60000")
        self.assertEqual(response.data["profit"], "10000")

    # --------- تست summary (yearly) ---------
    def test_summary_yearly(self):
        """
        period=yearly باید تراکنش‌های همان سال را جمع بزند.
        """

        year = 2026

        # درون سال
        dt1 = timezone.make_aware(timezone.datetime(year, 1, 15, 10, 0, 0))
        dt2 = timezone.make_aware(timezone.datetime(year, 12, 31, 23, 59, 59))

        # بیرون سال
        dt_other_year = timezone.make_aware(timezone.datetime(2025, 6, 1, 12, 0, 0))

        self.create_transaction_with_date(
            dt=dt1,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("1"),
            unit_price=Decimal("100000"),
            total_price=Decimal("100000"),
            paid_amount=Decimal("100000"),
            remaining_debt=Decimal("0"),
        )

        self.create_transaction_with_date(
            dt=dt2,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("2"),
            unit_price=Decimal("150000"),
            total_price=Decimal("300000"),
            paid_amount=Decimal("300000"),
            remaining_debt=Decimal("0"),
        )

        # بیرون سال
        self.create_transaction_with_date(
            dt=dt_other_year,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("1"),
            unit_price=Decimal("50000"),
            total_price=Decimal("50000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("0"),
        )

        response = self.client.get(
            self.summary_url,
            {"period": "yearly", "year": year},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["period"], "yearly")
        self.assertEqual(response.data["start_date"], date(year, 1, 1))
        self.assertEqual(response.data["end_date"], date(year, 12, 31))

        # فقط سال 2026:
        # cost = 100000
        # revenue = 300000
        # profit = 200000
        self.assertEqual(response.data["cost"], "100000")
        self.assertEqual(response.data["revenue"], "300000")
        self.assertEqual(response.data["profit"], "200000")

    # --------- تست summary: period نامعتبر ---------
    def test_summary_invalid_period(self):
        response = self.client.get(
            self.summary_url,
            {"period": "weekly"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["detail"],
            "period نامعتبر است. (daily/monthly/yearly)",
        )

    # --------- تست monthly-income: بدون تراکنش، همه‌ی ماه‌ها صفر ---------
    def test_monthly_income_no_transactions(self):
        year = 2026
        response = self.client.get(
            self.monthly_income_url,
            {"year": year},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["year"], year)
        self.assertEqual(len(response.data["months"]), 12)

        for idx, month_data in enumerate(response.data["months"], start=1):
            self.assertEqual(month_data["month"], idx)
            self.assertEqual(month_data["revenue"], "0")
            self.assertEqual(month_data["cost"], "0")
            self.assertEqual(month_data["profit"], "0")

    # --------- تست monthly-income با داده‌های چند ماهه ---------
    def test_monthly_income_with_transactions(self):
        """
        باید به تفکیک هر ماه، revenue/cost/profit همان ماه را برگرداند.
        """

        year = 2026

        # ماه 1: cost=100000, revenue=0
        dt_jan = timezone.make_aware(timezone.datetime(year, 1, 10, 10, 0, 0))
        self.create_transaction_with_date(
            dt=dt_jan,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("10"),
            unit_price=Decimal("10000"),
            total_price=Decimal("100000"),
            paid_amount=Decimal("100000"),
            remaining_debt=Decimal("0"),
        )

        # ماه 2: cost=0, revenue=300000
        dt_feb = timezone.make_aware(timezone.datetime(year, 2, 5, 10, 0, 0))
        self.create_transaction_with_date(
            dt=dt_feb,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=Decimal("3"),
            unit_price=Decimal("100000"),
            total_price=Decimal("300000"),
            paid_amount=Decimal("300000"),
            remaining_debt=Decimal("0"),
        )

        # ماه 2: تراکنش ADD برای سال دیگر (بی‌اثر برای این سال)
        dt_other_year = timezone.make_aware(timezone.datetime(year - 1, 2, 10, 10, 0, 0))
        self.create_transaction_with_date(
            dt=dt_other_year,
            drug=self.drug,
            warehouse=self.warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=Decimal("1"),
            unit_price=Decimal("50000"),
            total_price=Decimal("50000"),
            paid_amount=Decimal("50000"),
            remaining_debt=Decimal("0"),
        )

        response = self.client.get(
            self.monthly_income_url,
            {"year": year},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["year"], year)
        self.assertEqual(len(response.data["months"]), 12)

        months = {m["month"]: m for m in response.data["months"]}

        # ماه 1: cost=100000, revenue=0, profit=-100000
        self.assertEqual(months[1]["cost"], "100000")
        self.assertEqual(months[1]["revenue"], "0")
        self.assertEqual(months[1]["profit"], "-100000")

        # ماه 2: cost=0, revenue=300000, profit=300000
        self.assertEqual(months[2]["cost"], "0")
        self.assertEqual(months[2]["revenue"], "300000")
        self.assertEqual(months[2]["profit"], "300000")

        # بقیه ماه‌ها باید صفر باشند
        for m in range(3, 13):
            self.assertEqual(months[m]["cost"], "0")
            self.assertEqual(months[m]["revenue"], "0")
            self.assertEqual(months[m]["profit"], "0")

    # --------- تست نیاز به احراز هویت ---------
    def test_finance_views_require_authentication(self):
        """
        بدون لاگین باید 401 برگردانده شود.
        """
        self.client.force_authenticate(user=None)

        response_summary = self.client.get(self.summary_url, {"period": "daily"})
        response_monthly = self.client.get(self.monthly_income_url)

        self.assertEqual(response_summary.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response_monthly.status_code, status.HTTP_401_UNAUTHORIZED)
