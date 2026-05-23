# prescription/views.py

from decimal import Decimal, InvalidOperation
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Prescription
from .serializers import PrescriptionSerializer
from patients.models import Patient
from drug.models import Drug
from inventory.models import InventoryItem, InventoryTransaction, Warehouse


class PrescriptionViewSet(viewsets.ModelViewSet):
    queryset = Prescription.objects.all().order_by("-created_at")
    serializer_class = PrescriptionSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


    @action(detail=False, methods=["post"], url_path="create-and-deliver")
    def create_and_deliver(self, request, *args, **kwargs):
        """
        ایجاد نسخه + کم کردن موجودی + تراکنش مالی:
        body:
        {
          "patient": 1,
          "drug": 2,
          "amount": 3,
          "warehouse": 1,
          "unit_price": 70000,    # قیمت فروش هر واحد (الزامی)
          "paid_amount": 100000,  # مبلغ پرداخت‌شده در لحظه (الزامی)
          "next_visit_date": "2025-01-01" (اختیاری)
        }
        """
        patient_id = request.data.get("patient")
        drug_id = request.data.get("drug")
        amount_raw = request.data.get("amount")
        warehouse_id = request.data.get("warehouse")
        unit_price_raw = request.data.get("unit_price")
        paid_amount_raw = request.data.get("paid_amount")
        next_visit_date = request.data.get("next_visit_date")

        if not (
                patient_id and drug_id and amount_raw and warehouse_id and unit_price_raw is not None and paid_amount_raw is not None):
            return Response(
                {"detail": "patient, drug, amount, warehouse, unit_price و paid_amount الزامی هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            patient = Patient.objects.get(id=patient_id)
        except Patient.DoesNotExist:
            return Response({"detail": "بیمار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            drug = Drug.objects.get(id=drug_id)
        except Drug.DoesNotExist:
            return Response({"detail": "دارو یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            return Response({"detail": "انبار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            amount = Decimal(str(amount_raw))
            unit_price = Decimal(str(unit_price_raw))
            paid_amount = Decimal(str(paid_amount_raw))
        except (InvalidOperation, TypeError):
            return Response({"detail": "amount یا unit_price یا paid_amount نامعتبر است."},
                            status=status.HTTP_400_BAD_REQUEST)

        if amount <= 0 or unit_price < 0 or paid_amount < 0:
            return Response({"detail": "مقادیر عددی باید مثبت باشند."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            inventory_item = InventoryItem.objects.get(warehouse=warehouse, drug=drug)
        except InventoryItem.DoesNotExist:
            return Response(
                {"detail": "برای این دارو در این انبار موجودی ثبت نشده است."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if inventory_item.quantity < amount:
            return Response(
                {"detail": "موجودی انبار برای این دارو کافی نیست."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # محاسبه مبلغ و بدهی
        total_price = amount * unit_price
        if paid_amount > total_price:
            return Response({"detail": "paid_amount نمی‌تواند بیشتر از total_price باشد."},
                            status=status.HTTP_400_BAD_REQUEST)
        remaining_debt = total_price - paid_amount

        # ایجاد نسخه
        prescription = Prescription.objects.create(
            patient=patient,
            drug=drug,
            amount=amount,
            next_visit_date=next_visit_date,
            created_by=request.user,
        )

        # کم کردن موجودی
        inventory_item.quantity -= amount
        inventory_item.save()

        # تراکنش مالی
        InventoryTransaction.objects.create(
            drug=drug,
            warehouse=warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=amount,
            unit_price=unit_price,
            total_price=total_price,
            paid_amount=paid_amount,
            remaining_debt=remaining_debt,
            reason=f"تحویل به بیمار از طریق نسخه {prescription.id}",
            created_by=request.user,
            patient=patient,
        )

        # به‌روزرسانی بدهی کلی بیمار
        patient.debt = (patient.debt or 0) + remaining_debt
        patient.save()

        serializer = PrescriptionSerializer(prescription)
        return Response(
            {
                **serializer.data,
                "total_price": str(total_price),
                "paid_amount": str(paid_amount),
                "remaining_debt": str(remaining_debt),
            },
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["get"], url_path=r"by-patient/(?P<patient_id>[^/.]+)")
    def by_patient(self, request, patient_id=None):
        """
        لیست نسخه‌های یک بیمار خاص
        GET /api/prescriptions/by-patient/<patient_id>/
        """
        try:
            patient = Patient.objects.get(id=patient_id)
        except Patient.DoesNotExist:
            return Response({"detail": "بیمار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        qs = Prescription.objects.filter(patient=patient).order_by("-created_at")
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)
