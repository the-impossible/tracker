# My Django imports
from django.urls import path, include

app_name = 'landing'

# My App imports
from tracker_landing.views import *

urlpatterns = [
    # General information paths

    path('', HomeView.as_view(), name="home"),
    path('about', AboutView.as_view(), name="about"),
    path('careers', CareerView.as_view(), name="careers"),
    path('contact', ContactUsView.as_view(), name="contact"),
    path('location', LocationView.as_view(), name="location"),

    path('track', TrackView.as_view(), name="track"),

    path('approve_delivery', DeliveryView.as_view(), name="approve_delivery"),
    path('delivery_checkout', CheckoutView.as_view(), name="delivery_checkout"),
    path('delivery_confirmation/<uuid:pk>', DeliveryConfirmationView.as_view(), name="delivery_confirmation"),

]
