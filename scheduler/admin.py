from django.contrib import admin

from .models import Agent, Appointment, Property

admin.site.register([Agent, Appointment, Property])
