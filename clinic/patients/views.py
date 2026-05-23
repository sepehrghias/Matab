# patients/views.py

from decimal import Decimal
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Patient
from .serializers import PatientSerializer
from inventory.models import InventoryTransaction


class PatientPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.select_related("drug").all().order_by("-id")
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PatientPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        search_term = (self.request.query_params.get("search") or "").strip()

        if search_term:
            queryset = queryset.filter(
                Q(first_name__icontains=search_term)
                | Q(last_name__icontains=search_term)
                | Q(file_number__icontains=search_term)
                | Q(drug__name__icontains=search_term)
            )

        active = self.request.query_params.get("active")
        if active in {"true", "false"}:
            queryset = queryset.filter(active=(active == "true"))

        return queryset

    @action(detail=True, methods=["post"], url_path="pay-debt")
    def pay_debt(self, request, pk=None):
        """
        پرداخت بدهی بیمار:
        body:
        {
          "amount": 100000
        }
        """
        try:
            patient = Patient.objects.get(pk=pk)
        except Patient.DoesNotExist:
            return Response({"detail": "بیمار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        amount = request.data.get("amount")
        if amount is None:
            return Response({"detail": "amount الزامی است."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            pay_amount = Decimal(str(amount))
        except Exception:
            return Response({"detail": "amount نامعتبر است."}, status=status.HTTP_400_BAD_REQUEST)

        if pay_amount <= 0:
            return Response({"detail": "amount باید بزرگتر از صفر باشد."}, status=status.HTTP_400_BAD_REQUEST)

        current_debt = patient.debt or Decimal("0")
        if current_debt <= 0:
            return Response({"detail": "این بیمار بدهی ثبت‌شده ندارد."}, status=status.HTTP_400_BAD_REQUEST)

        amount_to_allocate = min(pay_amount, current_debt)

        txs = InventoryTransaction.objects.filter(
            patient=patient,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            remaining_debt__gt=0,
        ).order_by("created_at")

        remaining = amount_to_allocate

        for tx in txs:
            if remaining <= 0:
                break

            if tx.remaining_debt <= remaining:
                used = tx.remaining_debt
                tx.paid_amount += used
                tx.remaining_debt = 0
                tx.save()
                remaining -= used
            else:
                used = remaining
                tx.paid_amount += used
                tx.remaining_debt -= used
                tx.save()
                remaining = 0

        patient.debt = current_debt - amount_to_allocate
        patient.save()

        return Response(
            {
                "detail": "پرداخت ثبت شد.",
                "paid_amount": str(amount_to_allocate),
                "remaining_patient_debt": str(patient.debt),
            },
            status=status.HTTP_200_OK,
        )
