# finance/views.py

from datetime import date
from decimal import Decimal
from django.db.models import Sum
from django.utils.dateparse import parse_date
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from inventory.models import InventoryTransaction


class FinanceReportViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        """
        گزارش درآمد/هزینه/سود برای یک بازه:
        GET /api/finance/summary/?period=daily&date=2026-04-09
        GET /api/finance/summary/?period=monthly&year=2026&month=4
        GET /api/finance/summary/?period=yearly&year=2026

        تعریف:
          - هزینه (cost): مجموع total_price تراکنش‌های ADD (خرید)
          - درآمد (revenue): مجموع total_price تراکنش‌های REMOVE (فروش/تحویل)
          - سود (profit): revenue - cost
        """

        period = request.query_params.get("period", "daily")
        today = date.today()

        if period == "daily":
            target_date_str = request.query_params.get("date")
            if target_date_str:
                target_date = parse_date(target_date_str)
            else:
                target_date = today
            start = target_date
            end = target_date

        elif period == "monthly":
            year = int(request.query_params.get("year", today.year))
            month = int(request.query_params.get("month", today.month))
            start = date(year, month, 1)
            if month == 12:
                end = date(year, 12, 31)
            else:
                end = date(year, month + 1, 1).replace(day=1)  # مرز بعدی
                # برای فیلتر، end را با __lte روی روز آخر لازم داریم
                # ساده‌تر: end همان آخر ماه:
                from calendar import monthrange
                end = date(year, month, monthrange(year, month)[1])

        elif period == "yearly":
            year = int(request.query_params.get("year", today.year))
            start = date(year, 1, 1)
            end = date(year, 12, 31)
        else:
            return Response({"detail": "period نامعتبر است. (daily/monthly/yearly)"},
                            status=400)

        qs = InventoryTransaction.objects.filter(created_at__date__gte=start,
                                                 created_at__date__lte=end)

        revenue = qs.filter(transaction_type="REMOVE")\
                    .aggregate(s=Sum("paid_amount"))["s"] or Decimal("0")

        cost = qs.filter(transaction_type="ADD")\
                 .aggregate(s=Sum("paid_amount"))["s"] or Decimal("0")

        profit = revenue - cost

        return Response({
            "period": period,
            "start_date": start,
            "end_date": end,
            "revenue": str(revenue),
            "cost": str(cost),
            "profit": str(profit),
        })

    @action(detail=False, methods=["get"], url_path="monthly-income")
    def monthly_income(self, request):
        """
        درآمد ماه به ماه در یک سال:
        GET /api/finance/monthly-income/?year=2026

        خروجی:
        {
          "year": 2026,
          "months": [
            {"month": 1, "revenue": "1000000", "cost": "500000", "profit": "500000"},
            ...
          ]
        }
        """
        from calendar import monthrange

        today = date.today()
        year = int(request.query_params.get("year", today.year))

        result = []
        for month in range(1, 13):
            start = date(year, month, 1)
            end = date(year, month, monthrange(year, month)[1])

            qs = InventoryTransaction.objects.filter(
                created_at__date__gte=start,
                created_at__date__lte=end,
            )

            revenue = qs.filter(transaction_type="REMOVE")\
                        .aggregate(s=Sum("paid_amount"))["s"] or Decimal("0")

            cost = qs.filter(transaction_type="ADD")\
                     .aggregate(s=Sum("paid_amount"))["s"] or Decimal("0")

            profit = revenue - cost

            result.append({
                "month": month,
                "revenue": str(revenue),
                "cost": str(cost),
                "profit": str(profit),
            })

        return Response({
            "year": year,
            "months": result,
        })
