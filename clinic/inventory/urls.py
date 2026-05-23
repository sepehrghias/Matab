# inventory/urls.py
from rest_framework.routers import DefaultRouter
from .views import (
    WarehouseViewSet,
    InventoryItemViewSet,
    InventoryTransactionViewSet,
    InventoryOperationsViewSet,
)

router = DefaultRouter()
router.register(r"warehouses", WarehouseViewSet, basename="warehouse")
router.register(r"inventory-items", InventoryItemViewSet, basename="inventoryitem")
router.register(r"inventory-transactions", InventoryTransactionViewSet, basename="inventorytransaction")
router.register(r"inventory-operations", InventoryOperationsViewSet, basename="inventory-operations")

urlpatterns = router.urls
