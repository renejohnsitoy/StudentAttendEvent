from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from .models import Student, Event, Attends


def register_for_event(request, event_id):
    event = get_object_or_404(Event, event_id=event_id)

    if request.method == 'GET':
        print(f"GET request for event: {event.event_title}")
        return render(request, 'register_event.html', {'event': event})

    if request.method == 'POST':
        username = request.POST.get('username')
        print(f"POST request - Username: {username}, Event: {event.event_title}")

        try:
            student = Student.objects.select_related('user').get(user__username=username)

            if Attends.objects.filter(student=student, event=event).exists():
                messages.error(request, 'You are already registered for this event.')
                return redirect('event_list')

            with transaction.atomic():
                event = Event.objects.select_for_update().get(event_id=event_id)

                current_participants = event.get_current_participants()

                if current_participants >= event.max_participants:
                    messages.error(
                        request,
                        f'Registration failed. Event "{event.event_title}" is full. '
                        f'(Max: {event.max_participants})'
                    )
                    return redirect('event_list')

                # Create attendance record
                Attends.objects.create(
                    student=student,
                    event=event,
                    status='registered'
                )

                messages.success(
                    request,
                    f'Successfully registered for "{event.event_title}". '
                    f'Participants: {current_participants + 1}/{event.max_participants}'
                )
                return redirect('event_list')

        except Student.DoesNotExist:
            messages.error(request, 'Student not found.')
            return redirect('event_list')
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return redirect('event_list')

    return render(request, 'register_event.html', {'event': event})


def event_list(request):
    events = Event.objects.select_related('room', 'creator').all()

    event_data = []
    for event in events:
        current = event.get_current_participants()
        event_data.append({
            'event': event,
            'current_participants': current,
            'available_slots': event.max_participants - current,
            'is_full': current >= event.max_participants
        })

    # Debug: print to console
    print(f"Found {len(events)} events")
    for data in event_data:
        print(
            f"Event: {data['event'].event_title}, Participants: {data['current_participants']}/{data['event'].max_participants}")

    return render(request, 'event_list.html', {'event_data': event_data})


def my_registrations(request):
    if request.method == 'GET':
        username = request.GET.get('username')

        if username:
            try:
                student = Student.objects.get(user__username=username)
                registrations = Attends.objects.filter(student=student).select_related('event')

                return render(request, 'my_registrations.html', {
                    'registrations': registrations,
                    'student': student
                })
            except Student.DoesNotExist:
                messages.error(request, 'Student not found.')

    return render(request, 'my_registrations.html', {'registrations': []})
