"""
Scheduler engine - core business logic for event management.
"""

from datetime import datetime, timedelta
from typing import List, Optional

from .models import Event, RecurrenceType
from .storage import Storage


class Scheduler:
    """Core scheduler for managing events."""

    def __init__(self, storage: Storage):
        """Initialize scheduler with storage backend."""
        self._storage = storage
        self._events: List[Event] = storage.load_events()

    def add_event(self, event: Event) -> Event:
        """Add a new event to the schedule."""
        self._events.append(event)
        self._save()
        return event

    def remove_event(self, event_id: str) -> bool:
        """Remove an event by ID."""
        original_count = len(self._events)
        self._events = [e for e in self._events if e.id != event_id]
        if len(self._events) < original_count:
            self._save()
            return True
        return False

    def get_event(self, event_id: str) -> Optional[Event]:
        """Get an event by ID."""
        for event in self._events:
            if event.id == event_id:
                return event
        return None

    def update_event(self, event_id: str, **kwargs) -> Optional[Event]:
        """Update an event by ID with given fields."""
        event = self.get_event(event_id)
        if not event:
            return None

        for key, value in kwargs.items():
            if hasattr(event, key):
                setattr(event, key, value)

        self._save()
        return event

    def get_all_events(self) -> List[Event]:
        """Get all events sorted by start time."""
        return sorted(self._events, key=lambda e: e.start_time)

    def get_events_for_date(self, date: datetime) -> List[Event]:
        """Get all events for a specific date."""
        target_date = date.date() if hasattr(date, "date") else date
        events = []
        for event in self._events:
            event_date = event.start_time.date() if hasattr(event.start_time, "date") else event.start_time
            if event_date == target_date:
                events.append(event)
            elif event.recurrence != RecurrenceType.NONE:
                # Check if recurring event falls on this date
                if self._recurs_on_date(event, target_date):
                    events.append(self._create_recurrence_instance(event, target_date))

        return sorted(events, key=lambda e: e.start_time)

    def get_events_in_range(self, start: datetime, end: datetime) -> List[Event]:
        """Get all events within a time range."""
        events = []
        for event in self._events:
            if event.start_time < end and event.end_time > start:
                events.append(event)
        return sorted(events, key=lambda e: e.start_time)

    def get_upcoming_events(self, limit: int = 10) -> List[Event]:
        """Get upcoming events from now."""
        now = datetime.now()
        upcoming = [e for e in self._events if e.start_time >= now]
        return sorted(upcoming, key=lambda e: e.start_time)[:limit]

    def search_events(self, query: str, limit: int = 20) -> List[Event]:
        """Search events by title, description, tag, or location."""
        query = query.lower()
        results = []
        for event in self._events:
            searchable = f"{event.title} {event.description} {event.tag} {event.location}".lower()
            if query in searchable:
                results.append(event)
        return sorted(results, key=lambda e: e.start_time)[:limit]

    def get_events_by_tag(self, tag: str) -> List[Event]:
        """Get all events with a specific tag."""
        return [e for e in self._events if e.tag and tag.lower() in e.tag.lower()]

    def clear_all(self) -> int:
        """Clear all events and return count of removed events."""
        count = len(self._events)
        self._events.clear()
        self._save()
        return count

    def _recurs_on_date(self, event: Event, target_date) -> bool:
        """Check if a recurring event occurs on the target date."""
        if event.recurrence == RecurrenceType.NONE:
            return False

        event_date = event.start_time.date() if hasattr(event.start_time, "date") else event.start_time
        if target_date < event_date:
            return False

        if event.recurrence == RecurrenceType.DAILY:
            return True
        elif event.recurrence == RecurrenceType.WEEKLY:
            return target_date.weekday() == event_date.weekday()
        elif event.recurrence == RecurrenceType.BIWEEKLY:
            weeks_diff = (target_date - event_date).days // 7
            return weeks_diff >= 0 and weeks_diff % 2 == 0 and target_date.weekday() == event_date.weekday()
        elif event.recurrence == RecurrenceType.MONTHLY:
            return target_date.day == event_date.day

        return False

    def _create_recurrence_instance(self, event: Event, target_date) -> Event:
        """Create a recurrence instance of an event for a specific date."""
        duration = event.end_time - event.start_time
        new_start = datetime.combine(target_date, event.start_time.time())
        new_end = new_start + duration

        return Event(
            id=event.id,
            title=event.title,
            start_time=new_start,
            end_time=new_end,
            description=event.description,
            priority=event.priority,
            tag=event.tag,
            location=event.location,
            recurrence=RecurrenceType.NONE,
            color=event.color,
            created_at=event.created_at,
        )

    def _save(self):
        """Persist events to storage."""
        self._storage.save_events(self._events)
