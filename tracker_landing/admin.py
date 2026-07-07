# My Django Imports
from django.contrib import admin

# My App Imports
from tracker_landing.models import *

# Register your models here.
admin.site.register(Delivery)
admin.site.register(Countries)
admin.site.register(Payment)
admin.site.register(Fee)