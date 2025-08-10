from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from orders.models import Product
from inventory.models import InventoryItem
from notifications.models import NotificationTemplate
import uuid


class Command(BaseCommand):
    help = 'Populate the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write("Creating sample data...")

        # Create sample users
        if not User.objects.filter(username='customer1').exists():
            user1 = User.objects.create_user(
                username='customer1',
                email='customer1@example.com',
                password='password123',
                first_name='John',
                last_name='Doe'
            )
            self.stdout.write("Created user: customer1")

        if not User.objects.filter(username='customer2').exists():
            user2 = User.objects.create_user(
                username='customer2',
                email='customer2@example.com',
                password='password123',
                first_name='Jane',
                last_name='Smith'
            )
            self.stdout.write("Created user: customer2")

        # Create sample products
        products_data = [
            {
                'name': 'iPhone 15 Pro',
                'description': 'Latest iPhone with advanced features',
                'price': 999.99,
                'stock_quantity': 50,
                'sku': 'IPHONE15PRO'
            },
            {
                'name': 'Samsung Galaxy S24',
                'description': 'Premium Android smartphone',
                'price': 899.99,
                'stock_quantity': 30,
                'sku': 'GALAXY_S24'
            },
            {
                'name': 'MacBook Pro 16"',
                'description': 'Professional laptop for developers',
                'price': 2499.99,
                'stock_quantity': 20,
                'sku': 'MACBOOK_PRO_16'
            },
            {
                'name': 'Dell XPS 13',
                'description': 'Compact and powerful laptop',
                'price': 1299.99,
                'stock_quantity': 25,
                'sku': 'DELL_XPS_13'
            },
            {
                'name': 'AirPods Pro 2',
                'description': 'Wireless earbuds with noise cancellation',
                'price': 249.99,
                'stock_quantity': 100,
                'sku': 'AIRPODS_PRO_2'
            }
        ]

        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                sku=product_data['sku'],
                defaults=product_data
            )
            if created:
                self.stdout.write(f"Created product: {product.name}")

                # Create corresponding inventory item
                InventoryItem.objects.get_or_create(
                    product_id=product.id,
                    defaults={
                        'product_name': product.name,
                        'sku': product.sku,
                        'current_stock': product.stock_quantity,
                        'minimum_stock': 10,
                        'maximum_stock': 200,
                        'location': 'Warehouse-A'
                    }
                )
                self.stdout.write(f"Created inventory item for: {product.name}")

        # Create notification templates
        templates_data = [
            {
                'notification_type': 'order_created',
                'channel': 'email',
                'subject_template': 'Order Confirmation - #{order_id}',
                'message_template': 'Thank you for your order! Your order #{order_id} has been created and is being processed.'
            },
            {
                'notification_type': 'payment_processed',
                'channel': 'email',
                'subject_template': 'Payment Confirmed - Order #{order_id}',
                'message_template': 'Your payment of ${amount} has been processed successfully for order #{order_id}.'
            },
            {
                'notification_type': 'order_shipped',
                'channel': 'email',
                'subject_template': 'Order Shipped - #{order_id}',
                'message_template': 'Great news! Your order #{order_id} has been shipped and is on its way to you.'
            },
            {
                'notification_type': 'inventory_low',
                'channel': 'email',
                'subject_template': 'Low Stock Alert - {product_name}',
                'message_template': 'Warning: Stock for {product_name} (SKU: {sku}) is running low. Current stock: {current_stock}'
            }
        ]

        for template_data in templates_data:
            template, created = NotificationTemplate.objects.get_or_create(
                notification_type=template_data['notification_type'],
                channel=template_data['channel'],
                defaults=template_data
            )
            if created:
                self.stdout.write(f"Created notification template: {template.notification_type} - {template.channel}")

        self.stdout.write(self.style.SUCCESS("Sample data created successfully!"))
