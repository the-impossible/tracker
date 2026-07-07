# My Django imports
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import *
from django.contrib import messages
from django.urls import reverse_lazy
from django.db import transaction
from decimal import Decimal

# My App imports
from tracker_landing.forms import DeliveryForm, PaymentForm
from tracker_landing.models import Delivery, DeliveryStatus, PaymentStatus, Fee

# Create your views here.
class HomeView(TemplateView):
    template_name = "frontend/home.html"

class AboutView(TemplateView):
    template_name = "frontend/about.html"

class CareerView(TemplateView):
    template_name = "frontend/careers.html"

class ContactUsView(TemplateView):
    template_name = "frontend/contact.html"

class LocationView(TemplateView):
    template_name = "frontend/location.html"

class DeliveryView(FormView):
    template_name = "frontend/delivery.html"
    form_class = DeliveryForm
    success_url = reverse_lazy("landing:delivery_checkout")

    def get_delivery(self):
        """
        Returns the current delivery being resumed, if any.
        """
        delivery_id = self.request.session.get("delivery_id")

        if not delivery_id:
            return None

        try:
            return Delivery.objects.get(
                pk=delivery_id,
                status=DeliveryStatus.DRAFT
            )
        except Delivery.DoesNotExist:
            self.request.session.pop("delivery_id", None)
            return None

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        delivery = self.get_delivery()

        if delivery:
            kwargs["instance"] = delivery

        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["processing_fee"] = Fee.objects.first().processing_fee
        context["delivery"] = self.get_delivery()
        return context

    def form_valid(self, form):
        delivery = form.save(commit=False)

        fee = Fee.objects.first()

        if not delivery.reference:
            delivery.reference = Delivery.generate_reference()

        if fee:
            delivery.processing_fee = fee.processing_fee

        delivery.save()

        self.request.session["delivery_id"] = str(delivery.pk)

        messages.success(
            self.request,
            "Delivery information saved successfully. Please continue to payment."
        )

        return redirect(self.get_success_url())

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Please correct the highlighted errors and try again."
        )

        return self.render_to_response(
            self.get_context_data(form=form)
        )

class CheckoutView(FormView):
    template_name = "frontend/checkout.html"
    form_class = PaymentForm
    success_url = reverse_lazy("landing:delivery_confirmation")

    def dispatch(self, request, *args, **kwargs):
        delivery_id = request.session.get("delivery_id")

        if not delivery_id:
            messages.error(
                request,
                "Your delivery session has expired. Please complete the delivery information again."
            )
            return redirect("landing:delivery")

        self.delivery = get_object_or_404(Delivery, pk=delivery_id)

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["delivery"] = self.delivery
        context["processing_fee"] = self.delivery.processing_fee
        return context

    def form_valid(self, form):
        with transaction.atomic():

            payment = form.save(commit=False)
            # Update payment details
            payment.delivery = self.delivery
            payment.amount = self.delivery.processing_fee or Decimal("0.99")
            payment.status = PaymentStatus.PAID

            # Update card details
            expiry = form.cleaned_data["expiry"]
            month, year = expiry.split("/")

            payment.expiry_month = int(month)
            payment.expiry_year = 2000 + int(year)

            payment.save()

            self.delivery.status = DeliveryStatus.SUBMITTED
            self.delivery.save(update_fields=["status"])

        self.request.session.pop("delivery_id", None)

        messages.success(
            self.request,
            "Payment completed successfully."
        )

        return redirect(
            "landing:delivery_confirmation",
            pk=self.delivery.pk
        )

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Please correct the highlighted payment errors."
        )
        return super().form_invalid(form)

class DeliveryConfirmationView(DetailView):
    template_name = "frontend/delivery-success.html"
    model = Delivery
    context_object_name = "delivery"
    pk_url_kwarg = "pk"

class TrackView(TemplateView):
    template_name = "frontend/track.html"

    def post(self, request, *args, **kwargs):
        reference = request.POST.get("reference", "").strip()

        if not reference:
            messages.error(request, "Please enter your delivery reference.")
            return self.get(request, *args, **kwargs)

        try:
            delivery = Delivery.objects.select_related("payments").get(
                reference__iexact=reference
            )
        except Delivery.DoesNotExist:
            messages.error(
                request,
                "We couldn't find a shipment with that reference number. Please verify the reference and try again."
            )
            return self.get(request, *args, **kwargs)

        # Delivery exists but has never been paid
        if not hasattr(delivery, "payments"):
            request.session["delivery_id"] = str(delivery.id)
            messages.info(
                request,
                "This delivery has not yet been approved. Please complete processing payment to continue."
            )
            return redirect("landing:approve_delivery")

        return redirect(
            "landing:delivery_confirmation",
            pk=delivery.pk
        )