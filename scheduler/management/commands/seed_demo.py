from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from scheduler.models import Agent, Appointment, Property


class Command(BaseCommand):
    help = 'Create demo agents, properties, and appointments.'

    def handle(self, *args, **options):
        Appointment.objects.all().delete()
        Agent.objects.all().delete()
        Property.objects.all().delete()
        agents = [
            Agent.objects.create(name='Jamie Carter', initials='JC', color='teal', email='jamie@oakstone.example'),
            Agent.objects.create(name='Maya Singh', initials='MS', color='lime', email='maya@oakstone.example'),
            Agent.objects.create(name='Eli Brooks', initials='EB', color='peach', email='eli@oakstone.example'),
            Agent.objects.create(name='Sofia Rivera', initials='SR', color='lavender', email='sofia@oakstone.example'),
        ]
        properties = [
            Property.objects.create(name='The Glass House', address='14 Willow Lane, Portland', property_type='Modern home', bedrooms=4, price=895000),
            Property.objects.create(name='Juniper Row', address='82 Juniper Street, Portland', property_type='Townhouse', bedrooms=3, price=675000),
            Property.objects.create(name='Cedar & Stone', address='6 Cedar Avenue, Lake Oswego', property_type='Craftsman', bedrooms=5, price=1240000),
            Property.objects.create(name='The Hawthorne', address='211 Hawthorne Blvd, Portland', property_type='Condo', bedrooms=2, price=485000),
        ]
        today = timezone.localdate()
        records = [
            ('Showing at The Glass House', 'showing', 'Nora Patel', today, 9, 0, 10, 0, 'confirmed', 0, 0),
            ('Inspection · Juniper Row', 'inspection', 'Marcus Lee', today, 11, 0, 12, 0, 'pending', 1, 1),
            ('Buyer consultation', 'meeting', 'Alana Moss', today, 14, 0, 15, 0, 'confirmed', 2, None),
            ('Closing · Cedar & Stone', 'closing', 'The Rivera Family', today + timedelta(days=1), 10, 0, 11, 30, 'confirmed', 3, 2),
            ('Showing at The Hawthorne', 'showing', 'Theo James', today + timedelta(days=2), 13, 0, 14, 0, 'confirmed', 1, 3),
            ('Showing · Cedar & Stone', 'showing', 'Sasha Kim', today + timedelta(days=3), 15, 30, 16, 30, 'pending', 0, 2),
            ('Listing review', 'meeting', 'Ivy Chen', today + timedelta(days=4), 9, 30, 10, 30, 'confirmed', 2, None),
            ('Showing at Juniper Row', 'showing', 'Paul Grant', today + timedelta(days=5), 12, 0, 13, 0, 'confirmed', 3, 1),
        ]
        for title, kind, client, day, sh, sm, eh, em, status, agent_index, property_index in records:
            start = timezone.make_aware(datetime.combine(day, datetime.min.time()).replace(hour=sh, minute=sm))
            end = timezone.make_aware(datetime.combine(day, datetime.min.time()).replace(hour=eh, minute=em))
            Appointment.objects.create(title=title, kind=kind, client_name=client, starts_at=start, ends_at=end, status=status, agent=agents[agent_index], property=properties[property_index] if property_index is not None else None)
        self.stdout.write(self.style.SUCCESS('Demo schedule created.'))
