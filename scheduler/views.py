from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import Agent, Appointment, Property


def _week_start(day):
	return day - timedelta(days=day.weekday())


def login_view(request):
	if request.user.is_authenticated:
		return redirect('dashboard')
	if request.method == 'POST':
		username = request.POST.get('username', '').strip()
		password = request.POST.get('password', '')
		user = authenticate(request, username=username, password=password)
		if user is not None:
			login(request, user)
			return redirect(request.GET.get('next') or 'dashboard')
		messages.error(request, 'That username or password was not recognised.')
	return render(request, 'scheduler/login.html', {'mode': 'login'})


def register_view(request):
	if request.user.is_authenticated:
		return redirect('dashboard')
	if request.method == 'POST':
		first_name = request.POST.get('first_name', '').strip()
		last_name = request.POST.get('last_name', '').strip()
		username = request.POST.get('username', '').strip()
		email = request.POST.get('email', '').strip()
		password = request.POST.get('password', '')
		confirmation = request.POST.get('confirmation', '')
		if not all([first_name, username, email, password]):
			messages.error(request, 'Complete all required fields to create your account.')
		elif password != confirmation:
			messages.error(request, 'Passwords do not match.')
		elif User.objects.filter(username=username).exists():
			messages.error(request, 'That username is already in use.')
		else:
			user = User.objects.create_user(username=username, email=email, password=password, first_name=first_name, last_name=last_name)
			login(request, user)
			return redirect('dashboard')
	return render(request, 'scheduler/login.html', {'mode': 'register'})


def logout_view(request):
	logout(request)
	return redirect('login')


@login_required(login_url='login')
def dashboard(request):
	today = timezone.localdate()
	week_start = _week_start(today)
	week_end = week_start + timedelta(days=7)
	upcoming = Appointment.objects.select_related('agent', 'property').filter(
		starts_at__date__gte=today, status__in=['confirmed', 'pending']
	)
	week_appointments = Appointment.objects.select_related('agent', 'property').filter(
		starts_at__date__gte=week_start, starts_at__date__lt=week_end
	)
	return render(request, 'scheduler/dashboard.html', {
		'active_page': 'overview', 'today': today, 'week_start': week_start,
		'week_days': [week_start + timedelta(days=index) for index in range(7)],
		'upcoming': upcoming[:6], 'week_appointments': week_appointments,
		'appointments_today': week_appointments.filter(starts_at__date=today).count(),
		'pending_count': Appointment.objects.filter(status='pending').count(),
		'property_count': Property.objects.count(), 'agents': Agent.objects.all(),
		'properties': Property.objects.all(),
	})


def appointments(request):
	selected_date = request.GET.get('date')
	queryset = Appointment.objects.select_related('agent', 'property')
	if selected_date:
		try:
			queryset = queryset.filter(starts_at__date=datetime.strptime(selected_date, '%Y-%m-%d').date())
		except ValueError:
			selected_date = None
	return render(request, 'scheduler/appointments.html', {'active_page': 'appointments', 'appointments': queryset, 'selected_date': selected_date, 'today': timezone.localdate()})


@login_required(login_url='login')
def create_appointment(request):
	if request.method != 'POST':
		return redirect('dashboard')
	try:
		starts_at = datetime.fromisoformat(request.POST['starts_at'])
		ends_at = datetime.fromisoformat(request.POST['ends_at'])
		if timezone.is_naive(starts_at):
			starts_at, ends_at = timezone.make_aware(starts_at), timezone.make_aware(ends_at)
		appointment = Appointment.objects.create(
			title=request.POST['title'], kind=request.POST.get('kind', 'showing'),
			client_name=request.user.get_full_name() or request.user.username,
			client_email=request.user.email,
			starts_at=starts_at, ends_at=ends_at, status=request.POST.get('status', 'confirmed'),
			agent_id=request.POST['agent'], property_id=request.POST.get('property') or None,
			notes=request.POST.get('notes', ''), booked_by=request.user,
		)
		messages.success(request, f'{appointment.title} was added to the schedule.')
	except (KeyError, ValueError, Agent.DoesNotExist):
		messages.error(request, 'Please complete the required appointment details.')
	return redirect('dashboard')


def calendar_data(request):
	appointments = Appointment.objects.select_related('agent', 'property').all()
	return JsonResponse({'appointments': [
		{'id': item.id, 'title': item.title, 'client': item.client_name,
		 'start': item.starts_at.isoformat(), 'end': item.ends_at.isoformat(),
		 'status': item.status, 'agent': item.agent.name,
		 'property': item.property.name if item.property else ''}
		for item in appointments
	]})
