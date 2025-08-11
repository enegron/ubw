from django.shortcuts import render
from django.utils.timezone import now
from datetime import timedelta, datetime, time
from .models import Event

def upcoming_events(request):
    today = now().date()
    max_date = today + timedelta(days=30)

    events = Event.objects.select_related('shop').all()

    occurrences = []

    for event in events:
        if event.is_recurring:
            # Generate all occurrences within the date range
            # recurrence.between returns datetime objects (with time)
            start_dt = datetime.combine(event.event_date, event.event_time)
            # Use recurrence_end as the end date/time boundary for generation
            recurrence_end_dt = datetime.combine(event.recurrence_end, time.max)
            # Limit max occurrence generation to min of recurrence_end or max_date
            end_limit = min(recurrence_end_dt.date(), max_date)

            # Get occurrences between today and end_limit
            occ_datetimes = event.recurrence.between(
                datetime.combine(today, time.min),
                datetime.combine(end_limit, time.max),
                dtstart=start_dt,
                inc=True
            )

            for occ_dt in occ_datetimes:
                occurrences.append({
                    'event': event,
                    'datetime': occ_dt,
                })
        else:
            # One-off event: only add if event_date within next 30 days
            if today <= event.event_date <= max_date:
                event_dt = datetime.combine(event.event_date, event.event_time)
                occurrences.append({
                    'event': event,
                    'datetime': event_dt,
                })

    # Sort occurrences by date/time ascending, then shop name ascending
    occurrences.sort(key=lambda x: (x['datetime'], x['event'].shop.name))

    # Group by date for display
    grouped_occurrences = {}
    for occ in occurrences:
        date_key = occ['datetime'].date()
        grouped_occurrences.setdefault(date_key, []).append(occ)

    return render(request, 'tastings/upcoming_events.html', {
        'grouped_events': grouped_occurrences,
    })
