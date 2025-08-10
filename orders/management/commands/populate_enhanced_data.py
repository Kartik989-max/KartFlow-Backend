from django.core.management.base import BaseCommand
from orders.models import Product, Order, OrderItem
from inventory.models import InventoryItem, StockMovement
from payments.models import Payment, PaymentTransaction
from notifications.models import Notification, NotificationTemplate
import uuid
from decimal import Decimal


class Command(BaseCommand):
    help = 'Populate database with enhanced sample data including images'

    def handle(self, *args, **options):
        self.stdout.write('Creating enhanced sample data...')

        # Sample products with Cloudinary-style image URLs
        products_data = [
            {
                'name': 'iPhone 15 Pro',
                'description': 'Latest iPhone with titanium design and A17 Pro chip',
                'price': Decimal('999.99'),
                'stock_quantity': 50,
                'sku': 'IPHONE15PRO',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/sample.jpg',
                'category': 'Electronics'
            },
            {
                'name': 'MacBook Air M3',
                'description': '13-inch MacBook Air with M3 chip, 8GB RAM, 256GB SSD',
                'price': Decimal('1099.99'),
                'stock_quantity': 30,
                'sku': 'MACBOOK-AIR-M3',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/laptop.jpg',
                'category': 'Electronics'
            },
            {
                'name': 'Nike Air Jordan 1',
                'description': 'Classic basketball shoes with premium leather construction',
                'price': Decimal('170.00'),
                'stock_quantity': 75,
                'sku': 'JORDAN-1-RED',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/shoes.jpg',
                'category': 'Footwear'
            },
            {
                'name': 'Sony WH-1000XM5',
                'description': 'Premium noise-canceling wireless headphones',
                'price': Decimal('399.99'),
                'stock_quantity': 40,
                'sku': 'SONY-WH1000XM5',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/headphones.jpg',
                'category': 'Electronics'
            },
            {
                'name': 'Levi\'s 501 Jeans',
                'description': 'Original fit straight leg jeans in classic blue',
                'price': Decimal('69.99'),
                'stock_quantity': 120,
                'sku': 'LEVIS-501-BLUE',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/jeans.jpg',
                'category': 'Clothing'
            },
            {
                'name': 'Nintendo Switch OLED',
                'description': 'Gaming console with 7-inch OLED screen',
                'price': Decimal('349.99'),
                'stock_quantity': 25,
                'sku': 'SWITCH-OLED',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/gaming.jpg',
                'category': 'Gaming'
            },
            {
                'name': 'Instant Pot Duo 7-in-1',
                'description': 'Multi-use programmable pressure cooker, 6 quart',
                'price': Decimal('79.99'),
                'stock_quantity': 60,
                'sku': 'INSTANT-POT-DUO',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/kitchen.jpg',
                'category': 'Home & Kitchen'
            },
            {
                'name': 'Adidas Ultraboost 23',
                'description': 'Premium running shoes with Boost midsole technology',
                'price': Decimal('190.00'),
                'stock_quantity': 85,
                'sku': 'ADIDAS-UB23',
                'image_url': 'https://res.cloudinary.com/demo/image/upload/w_400,h_400,c_fill/running_shoes.jpg',
                'category': 'Footwear'
            }
        ]

        # Clear existing data
        Product.objects.all().delete()
        InventoryItem.objects.all().delete()
        NotificationTemplate.objects.all().delete()
        
        # Create products
        created_products = []
        for product_data in products_data:
            product = Product.objects.create(**product_data)
            created_products.append(product)
            
            # Create corresponding inventory item
            InventoryItem.objects.create(
                product_id=product.id,
                product_name=product.name,
                sku=product.sku,
                current_stock=product.stock_quantity,
                reserved_stock=0,
                minimum_stock=10,
                maximum_stock=500,
                location='Main Warehouse'
            )
            
            # Create initial stock movement
            inventory_item = InventoryItem.objects.get(product_id=product.id)
            StockMovement.objects.create(
                inventory_item=inventory_item,
                movement_type='in',
                quantity=product.stock_quantity,
                notes=f'Initial stock for {product.sku}'
            )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(created_products)} enhanced products with images')
        )

        # Create sample orders with customer information
        sample_customers = [
            {
                'customer_name': 'John Doe',
                'customer_email': 'john.doe@example.com',
                'customer_phone': '+1-555-0123',
                'shipping_address': '123 Main St, Anytown, ST 12345'
            },
            {
                'customer_name': 'Jane Smith',
                'customer_email': 'jane.smith@example.com',
                'customer_phone': '+1-555-0456',
                'shipping_address': '456 Oak Ave, Another City, ST 67890'
            },
            {
                'customer_name': 'Mike Johnson',
                'customer_email': 'mike.johnson@example.com',
                'customer_phone': '+1-555-0789',
                'shipping_address': '789 Pine Rd, Some Town, ST 11111'
            }
        ]

        for i, customer in enumerate(sample_customers):
            # Create order
            total_amount = 0
            selected_products = created_products[i*2:(i*2)+2]  # Select 2 products per order
            
            for product in selected_products:
                total_amount += product.price * 2  # 2 items each
            
            order = Order.objects.create(
                customer_name=customer['customer_name'],
                customer_email=customer['customer_email'],
                customer_phone=customer['customer_phone'],
                shipping_address=customer['shipping_address'],
                total_amount=total_amount,
                status=['pending', 'confirmed', 'processing'][i % 3]
            )
            
            # Create order items
            for product in selected_products:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=2,
                    unit_price=product.price
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(sample_customers)} sample orders')
        )

        # Create notification templates
        templates_data = [
            {
                'notification_type': 'order_created',
                'channel': 'email',
                'subject_template': 'Order Confirmation - #{order_id}',
                'message_template': 'Thank you for your order! Your order #{order_id} has been confirmed.'
            },
            {
                'notification_type': 'order_shipped',
                'channel': 'email',
                'subject_template': 'Your order has shipped - #{order_id}',
                'message_template': 'Great news! Your order #{order_id} has been shipped and is on its way.'
            },
            {
                'notification_type': 'inventory_low',
                'channel': 'email',
                'subject_template': 'Low Stock Alert - {product_name}',
                'message_template': 'Warning: {product_name} is running low on stock. Current quantity: {quantity}'
            }
        ]

        for template_data in templates_data:
            NotificationTemplate.objects.create(**template_data)

        self.stdout.write(
            self.style.SUCCESS('Successfully created notification templates')
        )

        self.stdout.write(
            self.style.SUCCESS('Database populated with enhanced sample data!')
        )
