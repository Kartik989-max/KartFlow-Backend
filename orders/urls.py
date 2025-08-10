from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, OrderViewSet
from .upload_views import ImageUploadView, BulkImageUploadView

router = DefaultRouter()
router.register(r'products', ProductViewSet)
router.register(r'orders', OrderViewSet)

app_name = 'orders'

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/upload-image/', ImageUploadView.as_view(), name='upload-image'),
    path('api/upload-images/', BulkImageUploadView.as_view(), name='upload-images'),
]
