# My Django Imports
import uuid
import random
import string
from django.db import models
from django.utils import timezone
from phonenumber_field.modelfields import PhoneNumberField

# My App Imports

# Create your models here.
class Fee(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    processing_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0.99)

    def __str__(self):
        return f"{self.processing_fee}"

    class Meta:
        verbose_name_plural = 'Fees'

class Countries(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, unique=True)
    country = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.country

    class Meta:
        verbose_name_plural = 'Countries'

class DeliveryStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    SUBMITTED = "submitted", "Submitted"
    UNDER_REVIEW = "under_review", "Under Review"
    WAITING_FOR_APPROVAL = "waiting_for_approval", "Waiting for Approval"
    APPROVED = "approved", "Approved"
    IN_TRANSIT = "in_transit", "In Transit"
    DELIVERED = "delivered", "Delivered"
    CANCELLED = "cancelled", "Cancelled"


class Delivery(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    reference = models.CharField(max_length=30, unique=True)
    receiver_name = models.CharField(max_length=150)
    receiver_phone = PhoneNumberField(help_text="Include country code (e.g. +1, +44)")
    receiver_email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.ForeignKey(Countries, on_delete=models.CASCADE, related_name="delivery_country")
    delivery_instructions = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=DeliveryStatus.choices, default=DeliveryStatus.DRAFT)
    estimated_delivery_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    processing_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0.99)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    @staticmethod
    def generate_reference():
        while True:
            reference = "DLV-" + "".join(
                random.choices(string.digits, k=8)
            )

            if not Delivery.objects.filter(reference=reference).exists():
                return reference

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d} - {self.receiver_name} - {self.receiver_email}"


class PaymentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    PAID = "paid", "Paid"
    FAILED = "failed", "Failed"
    REFUNDED = "refunded", "Refunded"

class Payment(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    delivery = models.OneToOneField(Delivery, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="CAD")
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)

    cardholder_name = models.CharField(max_length=150)
    card_number = models.CharField(max_length=19)
    cardholder_name = models.CharField(max_length=100)
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()
    cvv = models.CharField(max_length=4)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d} - {self.cardholder_name}"