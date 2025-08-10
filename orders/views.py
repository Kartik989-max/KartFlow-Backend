from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db import transaction
from django.shortcuts import get_object_or_404
import logging

from .models import Product, Order, OrderItem
from .serializers import (
    ProductSerializer, OrderSerializer, OrderCreateSerializer, 
    OrderStatusUpdateSerializer
)
# from ecommerce_project.kafka_utils import OrderEventPublisher

logger = logging.getLogger(__name__)


class ProductViewSet(viewsets.ModelViewSet):
    """ViewSet for managing products"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Product.objects.all()
        
        # Filter by stock availability
        in_stock = self.request.query_params.get('in_stock', None)
        if in_stock is not None:
            if in_stock.lower() == 'true':
                queryset = queryset.filter(stock_quantity__gt=0)
            elif in_stock.lower() == 'false':
                queryset = queryset.filter(stock_quantity=0)
        
        # Search by name or SKU
        search = self.request.query_params.get('search', None)
        if search is not None:
            queryset = queryset.filter(
                name__icontains=search
            ) | queryset.filter(
                sku__icontains=search
            )
        
        return queryset

    @action(detail=True, methods=['get'])
    def check_availability(self, request, pk=None):
        """Check product availability"""
        product = get_object_or_404(Product, pk=pk)
        quantity = int(request.query_params.get('quantity', 1))
        
        available = product.stock_quantity >= quantity
        
        return Response({
            'product_id': product.id,
            'available': available,
            'requested_quantity': quantity,
            'available_quantity': product.stock_quantity
        })


class OrderViewSet(viewsets.ModelViewSet):
    """ViewSet for managing orders"""
    queryset = Order.objects.all()
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        elif self.action == 'update_status':
            return OrderStatusUpdateSerializer
        return OrderSerializer

    def get_queryset(self):
        queryset = Order.objects.all()
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset.select_related().prefetch_related('items__product')

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Create a new order and publish Kafka event"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create the order (user will be None for now in development mode)
        order = serializer.save()
        
        # Prepare event data
        order_data = {
            'order_id': str(order.id),
            'customer_name': order.customer_name,
            'customer_email': order.customer_email,
            'total_amount': float(order.total_amount),
            'status': order.status,
            'shipping_address': order.shipping_address,
            'items': [
                {
                    'product_id': str(item.product.id),
                    'product_name': item.product.name,
                    'quantity': item.quantity,
                    'unit_price': float(item.unit_price),
                    'total_price': float(item.total_price)
                }
                for item in order.items.all()
            ],
            'created_at': order.created_at.isoformat()
        }
        
        # Publish Kafka event
        # event_publisher = OrderEventPublisher()
        # success = event_publisher.order_created(order_data)
        
        # if not success:
        #     logger.warning(f"Failed to publish order created event for order {order.id}")
        
        # Return response
        response_serializer = OrderSerializer(order)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Update order status and publish Kafka event"""
        order = get_object_or_404(Order, pk=pk, user=request.user)
        
        serializer = self.get_serializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        old_status = order.status
        serializer.save()
        new_status = order.status
        
        # Prepare event data
        order_data = {
            'order_id': str(order.id),
            'user_id': str(order.user.id),
            'old_status': old_status,
            'new_status': new_status,
            'updated_at': order.updated_at.isoformat()
        }
        
        # Publish Kafka event
        # event_publisher = OrderEventPublisher()
        
        # if new_status == 'cancelled':
        #     success = event_publisher.order_cancelled(order_data)
        # else:
        #     success = event_publisher.order_updated(order_data)
        
        # if not success:
        #     logger.warning(f"Failed to publish order status update event for order {order.id}")
        
        response_serializer = OrderSerializer(order)
        return Response(response_serializer.data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an order"""
        order = get_object_or_404(Order, pk=pk, user=request.user)
        
        if order.status not in ['pending', 'confirmed']:
            return Response(
                {'error': 'Order cannot be cancelled in current status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = 'cancelled'
        order.save()
        
        # Prepare event data
        order_data = {
            'order_id': str(order.id),
            'user_id': str(order.user.id),
            'reason': 'customer_request',
            'cancelled_at': order.updated_at.isoformat()
        }
        
        # Publish Kafka event
        # event_publisher = OrderEventPublisher()
        # success = event_publisher.order_cancelled(order_data)
        
        # if not success:
        #     logger.warning(f"Failed to publish order cancelled event for order {order.id}")
        
        response_serializer = OrderSerializer(order)
        return Response(response_serializer.data)

    @action(detail=False, methods=['get'])
    def my_orders(self, request):
        """Get current user's orders"""
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def order_stats(self, request):
        """Get order statistics for the current user"""
        queryset = self.get_queryset()
        
        stats = {
            'total_orders': queryset.count(),
            'pending_orders': queryset.filter(status='pending').count(),
            'completed_orders': queryset.filter(status='delivered').count(),
            'cancelled_orders': queryset.filter(status='cancelled').count(),
            'total_spent': sum(order.total_amount for order in queryset),
        }
        
        return Response(stats)
