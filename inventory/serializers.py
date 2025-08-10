from rest_framework import serializers
from .models import InventoryItem, StockMovement


class InventoryItemSerializer(serializers.ModelSerializer):
    available_stock = serializers.ReadOnlyField()
    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = InventoryItem
        fields = [
            'id', 'product_id', 'product_name', 'sku', 'current_stock', 
            'reserved_stock', 'available_stock', 'minimum_stock', 
            'maximum_stock', 'location', 'is_low_stock',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StockMovementSerializer(serializers.ModelSerializer):
    inventory_item = InventoryItemSerializer(read_only=True)
    inventory_item_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = StockMovement
        fields = [
            'id', 'inventory_item', 'inventory_item_id', 'movement_type', 
            'quantity', 'reference_id', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class StockUpdateSerializer(serializers.Serializer):
    product_id = serializers.UUIDField()
    quantity = serializers.IntegerField()
    movement_type = serializers.ChoiceField(
        choices=StockMovement.MOVEMENT_TYPES,
        default='adjustment'
    )
    reference_id = serializers.UUIDField(required=False)
    notes = serializers.CharField(max_length=500, required=False)

    def validate_quantity(self, value):
        if value == 0:
            raise serializers.ValidationError("Quantity cannot be zero")
        return value


class StockReservationSerializer(serializers.Serializer):
    product_id = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1)
    order_id = serializers.UUIDField()

    def validate(self, data):
        try:
            inventory_item = InventoryItem.objects.get(product_id=data['product_id'])
            if inventory_item.available_stock < data['quantity']:
                raise serializers.ValidationError(
                    f"Insufficient stock. Available: {inventory_item.available_stock}, "
                    f"Requested: {data['quantity']}"
                )
        except InventoryItem.DoesNotExist:
            raise serializers.ValidationError("Product not found in inventory")
        
        return data
