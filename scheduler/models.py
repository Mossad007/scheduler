from django.db import models
from django.contrib.auth.models import User


class Agent(models.Model):
	name = models.CharField(max_length=120)
	initials = models.CharField(max_length=4)
	color = models.CharField(max_length=20, default='teal')
	email = models.EmailField(blank=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return self.name


class Property(models.Model):
	name = models.CharField(max_length=160)
	address = models.CharField(max_length=220)
	property_type = models.CharField(max_length=80, default='Residential')
	bedrooms = models.PositiveSmallIntegerField(default=3)
	price = models.DecimalField(max_digits=12, decimal_places=2)
	image_url = models.URLField(blank=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return self.name


class Appointment(models.Model):
	STATUS_CHOICES = [
		('confirmed', 'Confirmed'),
		('pending', 'Pending'),
		('cancelled', 'Cancelled'),
	]
	KIND_CHOICES = [
		('showing', 'Property showing'),
		('inspection', 'Inspection'),
		('closing', 'Closing'),
		('meeting', 'Client meeting'),
	]

	title = models.CharField(max_length=180)
	kind = models.CharField(max_length=30, choices=KIND_CHOICES, default='showing')
	client_name = models.CharField(max_length=120)
	client_email = models.EmailField(blank=True)
	starts_at = models.DateTimeField()
	ends_at = models.DateTimeField()
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
	agent = models.ForeignKey(Agent, on_delete=models.CASCADE, related_name='appointments')
	property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='appointments', null=True, blank=True)
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	booked_by = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='scheduled_appointments', null=True, blank=True)

	class Meta:
		ordering = ['starts_at']

	def __str__(self):
		return self.title

# Create your models here.
