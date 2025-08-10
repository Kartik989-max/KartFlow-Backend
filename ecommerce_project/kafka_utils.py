import json
import logging
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
from django.conf import settings
from typing import Dict, Any, List
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)


class KafkaEventProducer:
    """Kafka producer for publishing events"""
    
    def __init__(self):
        self.producer = KafkaProducer(
            bootstrap_servers=settings.KAFKA_SETTINGS['BOOTSTRAP_SERVERS'],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: str(k).encode('utf-8') if k else None,
            acks='all',  # Wait for all replicas to acknowledge
            retries=3,
            retry_backoff_ms=100,
        )

    def publish_event(self, topic: str, event_data: Dict[str, Any], key: str = None):
        """Publish an event to a Kafka topic"""
        try:
            # Add metadata to event
            event_with_metadata = {
                'event_id': str(uuid.uuid4()),
                'timestamp': datetime.utcnow().isoformat(),
                'version': '1.0',
                'data': event_data
            }
            
            # Send the event
            future = self.producer.send(
                topic=topic,
                value=event_with_metadata,
                key=key
            )
            
            # Wait for the send to complete
            record_metadata = future.get(timeout=10)
            
            logger.info(f"Event published to {topic}: {record_metadata}")
            return True
            
        except KafkaError as e:
            logger.error(f"Failed to publish event to {topic}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error publishing event: {e}")
            return False

    def close(self):
        """Close the producer"""
        self.producer.close()


class KafkaEventConsumer:
    """Kafka consumer for processing events"""
    
    def __init__(self, topics: List[str], group_id: str = None):
        self.topics = topics
        self.group_id = group_id or settings.KAFKA_SETTINGS['GROUP_ID']
        self.consumer = None

    def start_consuming(self, message_handler):
        """Start consuming messages"""
        try:
            self.consumer = KafkaConsumer(
                *self.topics,
                bootstrap_servers=settings.KAFKA_SETTINGS['BOOTSTRAP_SERVERS'],
                group_id=self.group_id,
                auto_offset_reset=settings.KAFKA_SETTINGS['AUTO_OFFSET_RESET'],
                enable_auto_commit=settings.KAFKA_SETTINGS['ENABLE_AUTO_COMMIT'],
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                key_deserializer=lambda k: k.decode('utf-8') if k else None,
            )
            
            logger.info(f"Starting to consume from topics: {self.topics}")
            
            for message in self.consumer:
                try:
                    logger.info(f"Received message from {message.topic}: {message.value}")
                    message_handler(message.topic, message.value, message.key)
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
        except Exception as e:
            logger.error(f"Consumer error: {e}")
        finally:
            if self.consumer:
                self.consumer.close()

    def close(self):
        """Close the consumer"""
        if self.consumer:
            self.consumer.close()


# Event publishers for different services
class OrderEventPublisher:
    """Publisher for order-related events"""
    
    def __init__(self):
        self.producer = KafkaEventProducer()

    def order_created(self, order_data: Dict[str, Any]):
        """Publish order created event"""
        return self.producer.publish_event(
            topic='order.created',
            event_data=order_data,
            key=str(order_data.get('order_id'))
        )

    def order_updated(self, order_data: Dict[str, Any]):
        """Publish order updated event"""
        return self.producer.publish_event(
            topic='order.updated',
            event_data=order_data,
            key=str(order_data.get('order_id'))
        )

    def order_cancelled(self, order_data: Dict[str, Any]):
        """Publish order cancelled event"""
        return self.producer.publish_event(
            topic='order.cancelled',
            event_data=order_data,
            key=str(order_data.get('order_id'))
        )


class InventoryEventPublisher:
    """Publisher for inventory-related events"""
    
    def __init__(self):
        self.producer = KafkaEventProducer()

    def inventory_updated(self, inventory_data: Dict[str, Any]):
        """Publish inventory updated event"""
        return self.producer.publish_event(
            topic='inventory.updated',
            event_data=inventory_data,
            key=str(inventory_data.get('product_id'))
        )

    def stock_reserved(self, reservation_data: Dict[str, Any]):
        """Publish stock reserved event"""
        return self.producer.publish_event(
            topic='inventory.reserved',
            event_data=reservation_data,
            key=str(reservation_data.get('product_id'))
        )

    def low_stock_alert(self, alert_data: Dict[str, Any]):
        """Publish low stock alert event"""
        return self.producer.publish_event(
            topic='inventory.low_stock',
            event_data=alert_data,
            key=str(alert_data.get('product_id'))
        )


class PaymentEventPublisher:
    """Publisher for payment-related events"""
    
    def __init__(self):
        self.producer = KafkaEventProducer()

    def payment_initiated(self, payment_data: Dict[str, Any]):
        """Publish payment initiated event"""
        return self.producer.publish_event(
            topic='payment.initiated',
            event_data=payment_data,
            key=str(payment_data.get('payment_id'))
        )

    def payment_completed(self, payment_data: Dict[str, Any]):
        """Publish payment completed event"""
        return self.producer.publish_event(
            topic='payment.completed',
            event_data=payment_data,
            key=str(payment_data.get('payment_id'))
        )

    def payment_failed(self, payment_data: Dict[str, Any]):
        """Publish payment failed event"""
        return self.producer.publish_event(
            topic='payment.failed',
            event_data=payment_data,
            key=str(payment_data.get('payment_id'))
        )


class NotificationEventPublisher:
    """Publisher for notification-related events"""
    
    def __init__(self):
        self.producer = KafkaEventProducer()

    def notification_requested(self, notification_data: Dict[str, Any]):
        """Publish notification requested event"""
        return self.producer.publish_event(
            topic='notification.requested',
            event_data=notification_data,
            key=str(notification_data.get('user_id'))
        )

    def notification_sent(self, notification_data: Dict[str, Any]):
        """Publish notification sent event"""
        return self.producer.publish_event(
            topic='notification.sent',
            event_data=notification_data,
            key=str(notification_data.get('notification_id'))
        )
