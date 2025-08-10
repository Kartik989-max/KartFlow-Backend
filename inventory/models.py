from django.db import models
import uuid


class InventoryItem(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_id = models.UUIDField()  # Reference to Product from orders app
    product_name = models.CharField(max_length=200)
    sku = models.CharField(max_length=100, unique=True)
    current_stock = models.IntegerField(default=0)
    reserved_stock = models.IntegerField(default=0)  # Stock reserved for pending orders
    minimum_stock = models.IntegerField(default=10)
    maximum_stock = models.IntegerField(default=1000)
    location = models.CharField(max_length=100, default='Warehouse-A')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.product_name} - {self.current_stock} units"

    @property
    def available_stock(self):
        return self.current_stock - self.reserved_stock

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock

    class Meta:
        ordering = ['-created_at']


class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('reserved', 'Reserved'),
        ('released', 'Released'),
        ('adjustment', 'Adjustment'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name='movements')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()
    reference_id = models.UUIDField(null=True, blank=True)  # Order ID or other reference
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movement_type} - {self.quantity} units - {self.inventory_item.product_name}"

    class Meta:
        ordering = ['-created_at']
