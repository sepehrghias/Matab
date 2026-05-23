from rest_framework import serializers
from .models import Warehouse, InventoryItem, InventoryTransaction
from drug.models import Drug
from drug.serializers import DrugSerializer
from patients.serializers import PatientSerializer


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ["id", "name", "location"]


class InventoryItemSerializer(serializers.ModelSerializer):
    drug = DrugSerializer(read_only=True)
    drug_id = serializers.PrimaryKeyRelatedField(
        queryset=InventoryItem._meta.get_field("drug").remote_field.model.objects.all(),
        source="drug",
        write_only=True,
    )
    warehouse = WarehouseSerializer(read_only=True)
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(),
        source="warehouse",
        write_only=True,
    )

    class Meta:
        model = InventoryItem
        fields = ["id", "drug", "drug_id", "warehouse", "warehouse_id", "quantity"]
        read_only_fields = ["id"]


class InventoryTransactionSerializer(serializers.ModelSerializer):
    drug = DrugSerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    patient = PatientSerializer(read_only=True)

    class Meta:
        model = InventoryTransaction
        fields = [
            "id",
            "drug",
            "warehouse",
            "transaction_type",
            "quantity",
            "reason",
            "created_by",
            "created_at",
            "patient",
            "unit_price",
            "total_price",
            "paid_amount",
            "remaining_debt",
        ]
        read_only_fields = ["id", "created_by", "created_at", "total_price", "paid_amount", "remaining_debt",
                            "unit_price"]
