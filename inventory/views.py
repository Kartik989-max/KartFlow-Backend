from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.db import models
from django.shortcuts import get_object_or_404
import logging

from .models import InventoryItem, StockMovement
from .serializers import (
    InventoryItemSerializer, StockMovementSerializer,
    StockUpdateSerializer, StockReservationSerializer
)
# from ecommerce_project.kafka_utils import InventoryEventPublisher

logger = logging.getLogger(__name__)


class InventoryItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing inventory items"""
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = InventoryItem.objects.all()
        
        # Filter by low stock
        low_stock = self.request.query_params.get('low_stock', None)
        if low_stock is not None and low_stock.lower() == 'true':
            queryset = queryset.filter(current_stock__lte=models.F('minimum_stock'))
        
        # Filter by location
        location = self.request.query_params.get('location', None)
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        # Search by product name or SKU
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                product_name__icontains=search
            ) | queryset.filter(
                sku__icontains=search
            )
        
        return queryset.order_by('-updated_at')

    @action(detail=True, methods=['post'])
    def update_stock(self, request, pk=None):
        """Update stock levels"""
        inventory_item = get_object_or_404(InventoryItem, pk=pk)
        serializer = StockUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        movement_type = serializer.validated_data['movement_type']
        reference_id = serializer.validated_data.get('reference_id')
        notes = serializer.validated_data.get('notes', '')
        
        with transaction.atomic():
            # Update stock based on movement type
            if movement_type == 'in':
                inventory_item.current_stock += quantity
            elif movement_type == 'out':
                if inventory_item.current_stock < quantity:
                    return Response(
                        {'error': 'Insufficient stock'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                inventory_item.current_stock -= quantity
            elif movement_type == 'reserved':
                if inventory_item.available_stock < quantity:
                    return Response(
                        {'error': 'Insufficient available stock'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                inventory_item.reserved_stock += quantity
            elif movement_type == 'released':
                inventory_item.reserved_stock = max(0, inventory_item.reserved_stock - quantity)
            elif movement_type == 'adjustment':
                inventory_item.current_stock = quantity
            
            inventory_item.save()
            
            # Create stock movement record
            StockMovement.objects.create(
                inventory_item=inventory_item,
                movement_type=movement_type,
                quantity=quantity,
                reference_id=reference_id,
                notes=notes
            )
            
            # Prepare event data
            inventory_data = {
                'product_id': str(inventory_item.product_id),
                'product_name': inventory_item.product_name,
                'sku': inventory_item.sku,
                'current_stock': inventory_item.current_stock,
                'reserved_stock': inventory_item.reserved_stock,
                'available_stock': inventory_item.available_stock,
                'movement_type': movement_type,
                'quantity': quantity,
                'updated_at': inventory_item.updated_at.isoformat()
            }
            
            # Publish Kafka event
            # event_publisher = InventoryEventPublisher()
            # success = event_publisher.inventory_updated(inventory_data)
            
            # if not success:
            #     logger.warning(f"Failed to publish inventory update event for product {inventory_item.product_id}")
            
            # Check for low stock alert
            # if inventory_item.is_low_stock:
            #     alert_data = {
            #         'product_id': str(inventory_item.product_id),
            #         'product_name': inventory_item.product_name,
            #         'current_stock': inventory_item.current_stock,
            #         'minimum_stock': inventory_item.minimum_stock,
            #         'location': inventory_item.location
            #     }
            #     event_publisher.low_stock_alert(alert_data)
        
        serializer = InventoryItemSerializer(inventory_item)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def reserve_stock(self, request, pk=None):
        """Reserve stock for an order"""
        inventory_item = get_object_or_404(InventoryItem, pk=pk)
        serializer = StockReservationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        order_id = serializer.validated_data['order_id']
        
        with transaction.atomic():
            if inventory_item.available_stock < quantity:
                return Response(
                    {'error': 'Insufficient available stock'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            inventory_item.reserved_stock += quantity
            inventory_item.save()
            
            # Create stock movement record
            StockMovement.objects.create(
                inventory_item=inventory_item,
                movement_type='reserved',
                quantity=quantity,
                reference_id=order_id,
                notes=f'Reserved for order {order_id}'
            )
            
            # Prepare event data
            reservation_data = {
                'product_id': str(inventory_item.product_id),
                'product_name': inventory_item.product_name,
                'quantity': quantity,
                'order_id': str(order_id),
                'remaining_stock': inventory_item.available_stock,
                'reserved_at': inventory_item.updated_at.isoformat()
            }
            
            # Publish Kafka event
            # event_publisher = InventoryEventPublisher()
            # success = event_publisher.stock_reserved(reservation_data)
            
            # if not success:
            #     logger.warning(f"Failed to publish stock reservation event for product {inventory_item.product_id}")
        
        return Response({
            'message': 'Stock reserved successfully',
            'reserved_quantity': quantity,
            'remaining_available': inventory_item.available_stock
        })

    @action(detail=True, methods=['post'])
    def release_reservation(self, request, pk=None):
        """Release reserved stock"""
        inventory_item = get_object_or_404(InventoryItem, pk=pk)
        quantity = request.data.get('quantity')
        order_id = request.data.get('order_id')
        
        if not quantity:
            return Response(
                {'error': 'Quantity is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        with transaction.atomic():
            inventory_item.reserved_stock = max(0, inventory_item.reserved_stock - quantity)
            inventory_item.save()
            
            # Create stock movement record
            StockMovement.objects.create(
                inventory_item=inventory_item,
                movement_type='released',
                quantity=quantity,
                reference_id=order_id,
                notes=f'Released from order {order_id}'
            )
        
        return Response({
            'message': 'Reservation released successfully',
            'released_quantity': quantity,
            'available_stock': inventory_item.available_stock
        })

    @action(detail=False, methods=['get'])
    def low_stock_items(self, request):
        """Get items with low stock"""
        low_stock_items = InventoryItem.objects.filter(
            current_stock__lte=models.F('minimum_stock')
        )
        
        serializer = self.get_serializer(low_stock_items, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def inventory_stats(self, request):
        """Get inventory statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total_items': queryset.count(),
            'low_stock_items': queryset.filter(current_stock__lte=models.F('minimum_stock')).count(),
            'out_of_stock_items': queryset.filter(current_stock=0).count(),
            'total_stock_value': sum(
                item.current_stock * 10 for item in queryset  # Assuming average cost of $10
            ),
            'total_reserved_stock': sum(item.reserved_stock for item in queryset),
        }
        
        return Response(stats)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing stock movements"""
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = StockMovement.objects.all()
        
        # Filter by inventory item
        inventory_item_id = self.request.query_params.get('inventory_item_id', None)
        if inventory_item_id:
            queryset = queryset.filter(inventory_item_id=inventory_item_id)
        
        # Filter by movement type
        movement_type = self.request.query_params.get('movement_type', None)
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)
        
        # Filter by reference ID (order ID)
        reference_id = self.request.query_params.get('reference_id', None)
        if reference_id:
            queryset = queryset.filter(reference_id=reference_id)
        
        return queryset.select_related('inventory_item').order_by('-created_at')
