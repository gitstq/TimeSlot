"""
Conflict detection engine for schedule events.
"""

from datetime import datetime
from typing import List, Optional, Tuple

from .models import Event


class ConflictDetector:
    """Detects scheduling conflicts between events."""

    def detect(self, existing_events: List[Event], new_event: Event) -> List[Event]:
        """Detect conflicts between a new event and existing events.

        Args:
            existing_events: List of existing events to check against.
            new_event: The new event to check for conflicts.

        Returns:
            List of conflicting events.
        """
        conflicts = []
        for event in existing_events:
            if event.id == new_event.id:
                continue
            if self._events_conflict(event, new_event):
                conflicts.append(event)
        return conflicts

    def detect_all(self, events: List[Event]) -> List[Tuple[Event, List[Event]]]:
        """Detect all pairwise conflicts in a list of events.

        Args:
            events: List of events to check.

        Returns:
            List of (event, conflicting_events) tuples.
        """
        results = []
        checked = set()

        for event in events:
            conflicts = []
            for other in events:
                if event.id == other.id:
                    continue
                pair_key = tuple(sorted([event.id, other.id]))
                if pair_key in checked:
                    continue
                checked.add(pair_key)

                if self._events_conflict(event, other):
                    conflicts.append(other)

            if conflicts:
                results.append((event, conflicts))

        return results

    def find_free_slots(
        self,
        events: List[Event],
        date: datetime,
        hour_start: int = 8,
        hour_end: int = 18,
        min_duration_minutes: int = 30,
    ) -> List[Tuple[datetime, datetime]]:
        """Find free time slots on a given date.

        Args:
            events: List of events on the date.
            date: The date to search.
            hour_start: Start of working hours.
            hour_end: End of working hours.
            min_duration_minutes: Minimum slot duration in minutes.

        Returns:
            List of (start, end) tuples for free slots.
        """
        from datetime import timedelta

        day_start = datetime.combine(date.date() if hasattr(date, "date") else date,
                                     datetime.min.time().replace(hour=hour_start))
        day_end = datetime.combine(date.date() if hasattr(date, "date") else date,
                                   datetime.min.time().replace(hour=hour_end))

        # Sort events by start time
        sorted_events = sorted(events, key=lambda e: e.start_time)

        free_slots = []
        current = day_start

        for event in sorted_events:
            if event.start_time > current:
                gap = event.start_time - current
                if gap.total_seconds() / 60 >= min_duration_minutes:
                    free_slots.append((current, event.start_time))
            current = max(current, event.end_time)

        # Check remaining time after last event
        if current < day_end:
            gap = day_end - current
            if gap.total_seconds() / 60 >= min_duration_minutes:
                free_slots.append((current, day_end))

        return free_slots

    def suggest_time(
        self,
        events: List[Event],
        date: datetime,
        duration_minutes: int = 60,
        hour_start: int = 8,
        hour_end: int = 18,
        preferred_hour: Optional[int] = None,
    ) -> Optional[Tuple[datetime, datetime]]:
        """Suggest the best time slot for a new event.

        Args:
            events: Existing events on the date.
            date: The date to search.
            duration_minutes: Required duration in minutes.
            hour_start: Start of working hours.
            hour_end: End of working hours.
            preferred_hour: Preferred start hour (if available).

        Returns:
            Tuple of (suggested_start, suggested_end) or None if no slot available.
        """
        from datetime import timedelta

        free_slots = self.find_free_slots(events, date, hour_start, hour_end, duration_minutes)

        if not free_slots:
            return None

        required = timedelta(minutes=duration_minutes)

        # If preferred hour is specified, try to find a slot near it
        if preferred_hour is not None:
            preferred_start = datetime.combine(
                date.date() if hasattr(date, "date") else date,
                datetime.min.time().replace(hour=preferred_hour)
            )
            for slot_start, slot_end in free_slots:
                slot_duration = slot_end - slot_start
                if slot_duration >= required:
                    # Try to place at preferred time within the slot
                    if slot_start <= preferred_start and preferred_start + required <= slot_end:
                        return (preferred_start, preferred_start + required)

        # Return the first available slot
        for slot_start, slot_end in free_slots:
            slot_duration = slot_end - slot_start
            if slot_duration >= required:
                return (slot_start, slot_start + required)

        return None

    def _events_conflict(self, event1: Event, event2: Event) -> bool:
        """Check if two events conflict (overlap in time)."""
        return (event1.start_time < event2.end_time) and (event2.start_time < event1.end_time)
