from django.core.management.base import BaseCommand
from django.db import transaction
import logging

from ecommerce_project.kafka_utils import KafkaEventConsumer, InventoryEventPublisher
from inventory.models import InventoryItem, StockMovement

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Start Kafka consumer for inventory events'

    def handle(self, *args, **options):
        topics = [
            'order.created',
            'order.cancelled',
            'payment.completed'
        ]
        
        consumer = KafkaEventConsumer(topics, group_id='inventory-service-group')
        
        def message_handler(topic, message, key):
            """Handle incoming Kafka messages"""
            try:
                if topic == 'order.created':
                    self.handle_order_created(message)
                elif topic == 'order.cancelled':
                    self.handle_order_cancelled(message)
                elif topic == 'payment.completed':
                    self.handle_payment_completed(message)
                    
            except Exception as e:
                logger.error(f"Error handling message from {topic}: {e}")

        self.stdout.write(
            self.style.SUCCESS(f'Starting Kafka consumer for topics: {topics}')
        )
        
        try:
            consumer.start_consuming(message_handler)
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('Consumer stopped by user'))
        finally:
            consumer.close()

    def handle_order_created(self, message):
        """Handle order created event - reserve stock"""
        data = message.get('data', {})
        order_id = data.get('order_id')
        items = data.get('items', [])
        
        event_publisher = InventoryEventPublisher()
        
        with transaction.atomic():
            for item in items:
                product_id = item.get('product_id')
                quantity = item.get('quantity')
                
                try:
                    inventory_item = InventoryItem.objects.get(product_id=product_id)
                    
                    if inventory_item.available_stock >= quantity:
                        # Reserve stock
                        inventory_item.reserved_stock += quantity
                        inventory_item.save()
                        
                        # Create stock movement
                        StockMovement.objects.create(
                            inventory_item=inventory_item,
                            movement_type='reserved',
                            quantity=quantity,
                            reference_id=order_id,
                            notes=f'Reserved for order {order_id}'
                        )
                        
                        logger.info(f"Reserved {quantity} units of {product_id} for order {order_id}")
                        
                        # Publish inventory update event
                        inventory_data = {
                            'product_id': product_id,
                            'product_name': inventory_item.product_name,
                            'current_stock': inventory_item.current_stock,
                            'reserved_stock': inventory_item.reserved_stock,
                            'available_stock': inventory_item.available_stock,
                            'movement_type': 'reserved',
                            'quantity': quantity,
                            'order_id': order_id
                        }
                        event_publisher.stock_reserved(inventory_data)
                        
                    else:
                        logger.warning(f"Insufficient stock for product {product_id}")
                        
                except InventoryItem.DoesNotExist:
                    logger.error(f"Product {product_id} not found in inventory")

    def handle_order_cancelled(self, message):
        """Handle order cancelled event - release reserved stock"""
        data = message.get('data', {})
        order_id = data.get('order_id')
        
        # Find all stock movements for this order
        movements = StockMovement.objects.filter(
            reference_id=order_id,
            movement_type='reserved'
        )
        
        event_publisher = InventoryEventPublisher()
        
        with transaction.atomic():
            for movement in movements:
                inventory_item = movement.inventory_item
                quantity = movement.quantity
                
                # Release reserved stock
                inventory_item.reserved_stock = max(0, inventory_item.reserved_stock - quantity)
                inventory_item.save()
                
                # Create release movement
                StockMovement.objects.create(
                    inventory_item=inventory_item,
                    movement_type='released',
                    quantity=quantity,
                    reference_id=order_id,
                    notes=f'Released from cancelled order {order_id}'
                )
                
                logger.info(f"Released {quantity} units of {inventory_item.product_id} from order {order_id}")
                
                # Publish inventory update event
                inventory_data = {
                    'product_id': str(inventory_item.product_id),
                    'product_name': inventory_item.product_name,
                    'current_stock': inventory_item.current_stock,
                    'reserved_stock': inventory_item.reserved_stock,
                    'available_stock': inventory_item.available_stock,
                    'movement_type': 'released',
                    'quantity': quantity,
                    'order_id': order_id
                }
                event_publisher.inventory_updated(inventory_data)

    def handle_payment_completed(self, message):
        """Handle payment completed event - convert reserved stock to actual sale"""
        data = message.get('data', {})
        order_id = data.get('order_id')
        
        # Find all reserved stock movements for this order
        movements = StockMovement.objects.filter(
            reference_id=order_id,
            movement_type='reserved'
        )
        
        event_publisher = InventoryEventPublisher()
        
        with transaction.atomic():
            for movement in movements:
                inventory_item = movement.inventory_item
                quantity = movement.quantity
                
                # Convert reserved stock to actual stock reduction
                inventory_item.current_stock -= quantity
                inventory_item.reserved_stock -= quantity
                inventory_item.save()
                
                # Create outbound movement
                StockMovement.objects.create(
                    inventory_item=inventory_item,
                    movement_type='out',
                    quantity=quantity,
                    reference_id=order_id,
                    notes=f'Sold - order {order_id}'
                )
                
                logger.info(f"Processed sale of {quantity} units of {inventory_item.product_id} for order {order_id}")
                
                # Publish inventory update event
                inventory_data = {
                    'product_id': str(inventory_item.product_id),
                    'product_name': inventory_item.product_name,
                    'current_stock': inventory_item.current_stock,
                    'reserved_stock': inventory_item.reserved_stock,
                    'available_stock': inventory_item.available_stock,
                    'movement_type': 'out',
                    'quantity': quantity,
                    'order_id': order_id
                }
                event_publisher.inventory_updated(inventory_data)
                
                # Check for low stock alert
                if inventory_item.is_low_stock:
                    alert_data = {
                        'product_id': str(inventory_item.product_id),
                        'product_name': inventory_item.product_name,
                        'current_stock': inventory_item.current_stock,
                        'minimum_stock': inventory_item.minimum_stock,
                        'location': inventory_item.location
                    }
                    event_publisher.low_stock_alert(alert_data)
