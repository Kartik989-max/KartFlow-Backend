from django.core.management.base import BaseCommand
from django.utils import timezone
import logging

from ecommerce_project.kafka_utils import KafkaEventConsumer
from inventory.models import InventoryItem, StockMovement
from payments.models import Payment
from notifications.models import Notification

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Start Kafka consumer for order events'

    def handle(self, *args, **options):
        topics = [
            'payment.completed',
            'payment.failed',
            'inventory.updated',
            'notification.sent'
        ]
        
        consumer = KafkaEventConsumer(topics, group_id='order-service-group')
        
        def message_handler(topic, message, key):
            """Handle incoming Kafka messages"""
            try:
                if topic == 'payment.completed':
                    self.handle_payment_completed(message)
                elif topic == 'payment.failed':
                    self.handle_payment_failed(message)
                elif topic == 'inventory.updated':
                    self.handle_inventory_updated(message)
                elif topic == 'notification.sent':
                    self.handle_notification_sent(message)
                    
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

    def handle_payment_completed(self, message):
        """Handle payment completed event"""
        data = message.get('data', {})
        order_id = data.get('order_id')
        
        if order_id:
            from orders.models import Order
            try:
                order = Order.objects.get(id=order_id)
                order.status = 'confirmed'
                order.save()
                logger.info(f"Order {order_id} confirmed after payment completion")
            except Order.DoesNotExist:
                logger.error(f"Order {order_id} not found")

    def handle_payment_failed(self, message):
        """Handle payment failed event"""
        data = message.get('data', {})
        order_id = data.get('order_id')
        
        if order_id:
            from orders.models import Order
            try:
                order = Order.objects.get(id=order_id)
                order.status = 'cancelled'
                order.save()
                logger.info(f"Order {order_id} cancelled after payment failure")
            except Order.DoesNotExist:
                logger.error(f"Order {order_id} not found")

    def handle_inventory_updated(self, message):
        """Handle inventory updated event"""
        data = message.get('data', {})
        logger.info(f"Inventory updated for product {data.get('product_id')}")

    def handle_notification_sent(self, message):
        """Handle notification sent event"""
        data = message.get('data', {})
        logger.info(f"Notification sent: {data.get('notification_id')}")
