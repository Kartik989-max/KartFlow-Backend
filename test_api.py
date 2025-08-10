#!/usr/bin/env python
"""
API Test Script for E-commerce Kafka System
Demonstrates the event-driven order processing flow
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
USERNAME = "customer1"
PASSWORD = "password123"

class EcommerceAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        
    def authenticate(self):
        """Authenticate and get session token"""
        login_url = f"{BASE_URL}/api-auth/login/"
        
        # Get login page to retrieve CSRF token
        response = self.session.get(login_url)
        
        # For simplicity, we'll use basic auth or create a token-based auth
        # In a real scenario, you'd implement proper token authentication
        print("Authentication setup (using session-based auth for now)")
        return True
    
    def get_products(self):
        """Get list of available products"""
        print("\n=== Getting Products ===")
        url = f"{BASE_URL}/api/products/"
        response = self.session.get(url)
        
        if response.status_code == 200:
            products = response.json()
            print(f"Found {len(products)} products:")
            for product in products:
                print(f"  - {product['name']} (${product['price']}) - Stock: {product['stock_quantity']}")
            return products
        else:
            print(f"Error getting products: {response.status_code}")
            return []
    
    def get_inventory(self):
        """Get inventory status"""
        print("\n=== Getting Inventory Status ===")
        url = f"{BASE_URL}/api/inventory/"
        response = self.session.get(url)
        
        if response.status_code == 200:
            inventory = response.json()
            print(f"Found {len(inventory)} inventory items:")
            for item in inventory:
                print(f"  - {item['product_name']}: {item['current_stock']} available, {item['reserved_stock']} reserved")
            return inventory
        else:
            print(f"Error getting inventory: {response.status_code}")
            return []
    
    def create_order(self, products):
        """Create a new order"""
        if not products:
            print("No products available to order")
            return None
            
        print("\n=== Creating Order ===")
        
        # Select first product for the order
        product = products[0]
        order_data = {
            "user": 1,  # Assuming user ID 1 exists
            "shipping_address": "123 Main Street, Anytown, ST 12345",
            "items": [
                {
                    "product_id": product['id'],
                    "quantity": 2
                }
            ]
        }
        
        url = f"{BASE_URL}/api/orders/"
        response = self.session.post(
            url, 
            data=json.dumps(order_data),
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 201:
            order = response.json()
            print(f"Order created successfully!")
            print(f"  Order ID: {order['id']}")
            print(f"  Status: {order['status']}")
            print(f"  Total: ${order['total_amount']}")
            print(f"  Items: {len(order['items'])}")
            return order
        else:
            print(f"Error creating order: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    
    def update_inventory(self, inventory_items):
        """Update inventory stock"""
        if not inventory_items:
            print("No inventory items to update")
            return
            
        print("\n=== Updating Inventory ===")
        
        # Update stock for first item
        item = inventory_items[0]
        update_data = {
            "quantity": 25,
            "movement_type": "in",
            "notes": "Restocking from supplier"
        }
        
        url = f"{BASE_URL}/api/inventory/{item['id']}/update_stock/"
        response = self.session.post(
            url,
            data=json.dumps(update_data),
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            updated_item = response.json()
            print(f"Inventory updated successfully!")
            print(f"  Product: {updated_item['product_name']}")
            print(f"  New Stock: {updated_item['current_stock']}")
        else:
            print(f"Error updating inventory: {response.status_code}")
            print(f"Response: {response.text}")
    
    def get_stock_movements(self):
        """Get stock movement history"""
        print("\n=== Getting Stock Movements ===")
        url = f"{BASE_URL}/api/stock-movements/"
        response = self.session.get(url)
        
        if response.status_code == 200:
            movements = response.json()
            print(f"Found {len(movements)} stock movements:")
            for movement in movements[:5]:  # Show last 5
                print(f"  - {movement['movement_type']}: {movement['quantity']} units")
        else:
            print(f"Error getting stock movements: {response.status_code}")
    
    def run_demo(self):
        """Run the complete demo"""
        print("🚀 E-commerce Kafka System API Demo")
        print("=" * 50)
        
        # Authenticate
        if not self.authenticate():
            return
        
        # Get products
        products = self.get_products()
        
        # Get inventory
        inventory = self.get_inventory()
        
        # Create an order (this would trigger Kafka events in full implementation)
        order = self.create_order(products)
        
        # Update inventory
        self.update_inventory(inventory)
        
        # Get stock movements
        self.get_stock_movements()
        
        # Get updated inventory after changes
        print("\n=== Final Inventory Status ===")
        self.get_inventory()
        
        print("\n✅ Demo completed successfully!")
        print("\nNote: This demo shows the REST API functionality.")
        print("In the full implementation with Kafka:")
        print("- Order creation would trigger inventory reservation events")
        print("- Payment processing would trigger order confirmation events")
        print("- Stock updates would trigger low-stock alert events")
        print("- All events would be processed asynchronously via Kafka consumers")


if __name__ == "__main__":
    tester = EcommerceAPITester()
    tester.run_demo()
