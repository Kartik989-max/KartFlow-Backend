from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Payment, PaymentTransaction


class PaymentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order_id', 'user', 'amount', 'currency', 'payment_method',
            'status', 'transaction_id', 'gateway_response', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'transaction_id', 'gateway_response', 'created_at', 'updated_at']


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['order_id', 'amount', 'currency', 'payment_method']

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")
        return value


class PaymentTransactionSerializer(serializers.ModelSerializer):
    payment = PaymentSerializer(read_only=True)
    payment_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = PaymentTransaction
        fields = [
            'id', 'payment', 'payment_id', 'transaction_type', 'amount',
            'gateway_transaction_id', 'gateway_response', 'success',
            'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PaymentProcessSerializer(serializers.Serializer):
    """Serializer for processing payment"""
    payment_id = serializers.UUIDField()
    gateway_transaction_id = serializers.CharField(max_length=200, required=False)
    
    # Simulated payment gateway fields
    card_number = serializers.CharField(max_length=19, required=False)  # For testing only
    cvv = serializers.CharField(max_length=4, required=False)
    expiry_month = serializers.IntegerField(min_value=1, max_value=12, required=False)
    expiry_year = serializers.IntegerField(min_value=2024, max_value=2034, required=False)

    def validate_card_number(self, value):
        if value and len(value.replace(' ', '')) != 16:
            raise serializers.ValidationError("Card number must be 16 digits")
        return value


class RefundSerializer(serializers.Serializer):
    """Serializer for processing refunds"""
    payment_id = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    reason = serializers.CharField(max_length=200, required=False)

    def validate(self, data):
        try:
            payment = Payment.objects.get(id=data['payment_id'])
            if payment.status != 'completed':
                raise serializers.ValidationError("Can only refund completed payments")
            
            if 'amount' in data and data['amount'] > payment.amount:
                raise serializers.ValidationError("Refund amount cannot exceed payment amount")
                
        except Payment.DoesNotExist:
            raise serializers.ValidationError("Payment not found")
        
        return data
