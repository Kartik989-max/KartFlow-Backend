from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import InventoryItemViewSet, StockMovementViewSet

router = DefaultRouter()
router.register(r'inventory', InventoryItemViewSet)
router.register(r'stock-movements', StockMovementViewSet)

app_name = 'inventory'

urlpatterns = [
    path('api/', include(router.urls)),
]
