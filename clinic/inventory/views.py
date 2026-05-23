# inventory/views.py

from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Warehouse, InventoryItem, InventoryTransaction
from .serializers import WarehouseSerializer, InventoryItemSerializer, InventoryTransactionSerializer
from drug.models import Drug
from patients.models import Patient


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    permission_classes = [IsAuthenticated]


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        warehouse_id = self.request.query_params.get("warehouse")
        drug_id = self.request.query_params.get("drug")
        if warehouse_id:
            qs = qs.filter(warehouse_id=warehouse_id)
        if drug_id:
            qs = qs.filter(drug_id=drug_id)
        return qs


class InventoryTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InventoryTransaction.objects.all().order_by("-created_at")
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated]


# inventory/views.py

from decimal import Decimal, InvalidOperation

class InventoryOperationsViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"], url_path="add-stock")
    def add_stock(self, request):
        """
        افزایش موجودی انبار (خرید از تامین‌کننده):
        body:
        {
          "warehouse": 1,
          "drug": 2,
          "quantity": 10,
          "unit_price": 50000,       # قیمت خرید هر واحد (الزامی)
          "paid_amount": 300000,     # مبلغی که فعلا پرداخت شده (الزامی)
          "reason": "خرید از تامین‌کننده X" (اختیاری)
        }
        """
        warehouse_id = request.data.get("warehouse")
        drug_id = request.data.get("drug")
        quantity_raw = request.data.get("quantity")
        unit_price_raw = request.data.get("unit_price")
        paid_amount_raw = request.data.get("paid_amount")
        reason = request.data.get("reason", "")

        # اعتبارسنجی وجود فیلدها
        if not (warehouse_id and drug_id and quantity_raw and unit_price_raw is not None and paid_amount_raw is not None):
            return Response(
                {"detail": "warehouse, drug, quantity, unit_price و paid_amount الزامی هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # تبدیل به Decimal
        try:
            quantity = Decimal(str(quantity_raw))
            unit_price = Decimal(str(unit_price_raw))
            paid_amount = Decimal(str(paid_amount_raw))
        except (InvalidOperation, TypeError):
            return Response({"detail": "quantity یا unit_price یا paid_amount نامعتبر است."},
                            status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0 or unit_price < 0 or paid_amount < 0:
            return Response({"detail": "مقادیر عددی باید مثبت باشند."},
                            status=status.HTTP_400_BAD_REQUEST)

        # دریافت آبجکت‌ها
        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            return Response({"detail": "انبار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            drug = Drug.objects.get(id=drug_id)
        except Drug.DoesNotExist:
            return Response({"detail": "دارو یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        # به‌روزرسانی موجودی
        item, _ = InventoryItem.objects.get_or_create(
            warehouse=warehouse,
            drug=drug,
            defaults={"quantity": 0},
        )
        item.quantity += quantity
        item.save()

        # محاسبه مبالغ
        total_price = quantity * unit_price
        if paid_amount > total_price:
            return Response({"detail": "paid_amount نمی‌تواند بیشتر از total_price باشد."},
                            status=status.HTTP_400_BAD_REQUEST)
        remaining_debt = total_price - paid_amount

        # ثبت تراکنش
        InventoryTransaction.objects.create(
            drug=drug,
            warehouse=warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_ADD,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            paid_amount=paid_amount,
            remaining_debt=remaining_debt,
            reason=reason or "خرید از تامین‌کننده",
            created_by=request.user,
        )

        return Response(
            {
                "detail": "موجودی با موفقیت افزایش یافت.",
                "total_price": str(total_price),
                "paid_amount": str(paid_amount),
                "remaining_debt": str(remaining_debt),
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="remove-stock")
    def remove_stock(self, request):
        """
        کاهش موجودی انبار (تحویل مستقیم):
        body:
        {
          "warehouse": 1,
          "drug": 2,
          "quantity": 5,
          "patient": 3,             # می‌تواند الزامی یا اختیاری باشد (با تصمیم تو)
          "unit_price": 70000,      # قیمت فروش هر واحد (الزامی)
          "paid_amount": 200000,    # مبلغی که بیمار فعلا پرداخت کرده (الزامی)
          "reason": "تحویل مستقیم"
        }
        """
        warehouse_id = request.data.get("warehouse")
        drug_id = request.data.get("drug")
        quantity_raw = request.data.get("quantity")
        patient_id = request.data.get("patient")
        unit_price_raw = request.data.get("unit_price")
        paid_amount_raw = request.data.get("paid_amount")
        reason = request.data.get("reason", "")

        if not (
                warehouse_id and drug_id and patient_id and quantity_raw and unit_price_raw is not None and paid_amount_raw is not None):
            return Response(
                {"detail": "warehouse, drug, quantity, unit_price و paid_amount الزامی هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            quantity = Decimal(str(quantity_raw))
            unit_price = Decimal(str(unit_price_raw))
            paid_amount = Decimal(str(paid_amount_raw))
        except (InvalidOperation, TypeError):
            return Response({"detail": "quantity یا unit_price یا paid_amount نامعتبر است."},
                            status=status.HTTP_400_BAD_REQUEST)

        if quantity <= 0 or unit_price < 0 or paid_amount < 0:
            return Response({"detail": "مقادیر عددی باید مثبت باشند."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            return Response({"detail": "انبار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            drug = Drug.objects.get(id=drug_id)
        except Drug.DoesNotExist:
            return Response({"detail": "دارو یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        try:
            item = InventoryItem.objects.get(warehouse=warehouse, drug=drug)
        except InventoryItem.DoesNotExist:
            return Response(
                {"detail": "موجودی‌ای برای این دارو در این انبار ثبت نشده است."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if item.quantity < quantity:
            return Response({"detail": "موجودی کافی نیست."},
                            status=status.HTTP_400_BAD_REQUEST)

        # کم کردن موجودی
        item.quantity -= quantity
        item.save()

        patient = None
        if patient_id:
            try:
                patient = Patient.objects.get(id=patient_id)
            except Patient.DoesNotExist:
                return Response({"detail": "بیمار یافت نشد."}, status=status.HTTP_404_NOT_FOUND)

        # محاسبات مالی
        total_price = quantity * unit_price
        if paid_amount > total_price:
            return Response({"detail": "paid_amount نمی‌تواند بیشتر از total_price باشد."},
                            status=status.HTTP_400_BAD_REQUEST)
        remaining_debt = total_price - paid_amount

        # تراکنش
        InventoryTransaction.objects.create(
            drug=drug,
            warehouse=warehouse,
            transaction_type=InventoryTransaction.TRANSACTION_REMOVE,
            quantity=quantity,
            unit_price=unit_price,
            total_price=total_price,
            paid_amount=paid_amount,
            remaining_debt=remaining_debt,
            reason=reason or "کاهش موجودی (تحویل مستقیم)",
            created_by=request.user,
            patient=patient,
        )

        # اگر patient داریم، بدهی کلی او را هم به‌روزرسانی کن
        if patient:
            patient.debt = (patient.debt or 0) + remaining_debt
            patient.save()

        return Response(
            {
                "detail": "موجودی با موفقیت کاهش یافت.",
                "total_price": str(total_price),
                "paid_amount": str(paid_amount),
                "remaining_debt": str(remaining_debt),
            },
            status=status.HTTP_200_OK,
        )
