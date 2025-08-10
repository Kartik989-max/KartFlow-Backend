from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Notification, NotificationTemplate


class NotificationSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'notification_type', 'channel', 'recipient',
            'subject', 'message', 'status', 'reference_id', 'metadata',
            'sent_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'sent_at', 'created_at', 'updated_at']


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'user', 'notification_type', 'channel', 'recipient',
            'subject', 'message', 'reference_id', 'metadata'
        ]

    def validate_recipient(self, value):
        """Validate recipient based on channel"""
        channel = self.initial_data.get('channel')
        
        if channel == 'email':
            from django.core.validators import validate_email
            try:
                validate_email(value)
            except:
                raise serializers.ValidationError("Invalid email address")
        elif channel == 'sms':
            # Basic phone number validation
            if not value.replace('+', '').replace('-', '').replace(' ', '').isdigit():
                raise serializers.ValidationError("Invalid phone number")
        
        return value


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'notification_type', 'channel', 'subject_template',
            'message_template', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BulkNotificationSerializer(serializers.Serializer):
    """Serializer for sending bulk notifications"""
    notification_type = serializers.ChoiceField(choices=Notification.TYPE_CHOICES)
    channel = serializers.ChoiceField(choices=Notification.CHANNEL_CHOICES)
    recipients = serializers.ListField(
        child=serializers.CharField(max_length=200),
        min_length=1
    )
    subject = serializers.CharField(max_length=200)
    message = serializers.CharField()
    reference_id = serializers.UUIDField(required=False)
    metadata = serializers.JSONField(required=False)

    def validate_recipients(self, value):
        """Validate all recipients"""
        channel = self.initial_data.get('channel')
        
        for recipient in value:
            if channel == 'email':
                from django.core.validators import validate_email
                try:
                    validate_email(recipient)
                except:
                    raise serializers.ValidationError(f"Invalid email address: {recipient}")
            elif channel == 'sms':
                if not recipient.replace('+', '').replace('-', '').replace(' ', '').isdigit():
                    raise serializers.ValidationError(f"Invalid phone number: {recipient}")
        
        return value


class NotificationStatsSerializer(serializers.Serializer):
    """Serializer for notification statistics"""
    total_notifications = serializers.IntegerField()
    sent_notifications = serializers.IntegerField()
    failed_notifications = serializers.IntegerField()
    pending_notifications = serializers.IntegerField()
    success_rate = serializers.FloatField()
    stats_by_type = serializers.DictField()
    stats_by_channel = serializers.DictField()
