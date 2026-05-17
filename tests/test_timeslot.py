"""Tests for TimeSlot models."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from datetime import datetime, timedelta
from src.models import Event, EventPriority, RecurrenceType


class TestEvent:
    """Test Event model."""

    def test_create_event(self):
        """Test basic event creation."""
        event = Event(
            title="Test Meeting",
            start_time=datetime(2025, 5, 17, 9, 0),
            end_time=datetime(2025, 5, 17, 10, 0),
        )
        assert event.title == "Test Meeting"
        assert event.duration_minutes == 60
        assert event.duration_str == "1h"
        assert event.priority == EventPriority.NORMAL
        assert event.recurrence == RecurrenceType.NONE
        assert len(event.id) == 8
        print("  ✅ test_create_event passed")

    def test_event_with_all_fields(self):
        """Test event with all fields populated."""
        event = Event(
            title="Important Meeting",
            start_time=datetime(2025, 5, 17, 14, 0),
            end_time=datetime(2025, 5, 17, 15, 30),
            description="Quarterly review",
            priority=EventPriority.HIGH,
            tag="work",
            location="Conference Room A",
            recurrence=RecurrenceType.WEEKLY,
            color="red",
        )
        assert event.duration_minutes == 90
        assert event.duration_str == "1h30m"
        assert event.priority == EventPriority.HIGH
        assert event.tag == "work"
        assert event.location == "Conference Room A"
        print("  ✅ test_event_with_all_fields passed")

    def test_event_serialization(self):
        """Test event to_dict and from_dict."""
        event = Event(
            title="Serialize Test",
            start_time=datetime(2025, 5, 17, 10, 0),
            end_time=datetime(2025, 5, 17, 11, 0),
            description="Test description",
            priority=EventPriority.URGENT,
            tag="test",
        )
        data = event.to_dict()
        assert data["title"] == "Serialize Test"
        assert data["priority"] == "urgent"
        assert data["tag"] == "test"

        restored = Event.from_dict(data)
        assert restored.title == event.title
        assert restored.start_time == event.start_time
        assert restored.end_time == event.end_time
        assert restored.priority == EventPriority.URGENT
        assert restored.tag == "test"
        print("  ✅ test_event_serialization passed")

    def test_event_overlap(self):
        """Test event overlap detection."""
        event1 = Event(
            title="Event 1",
            start_time=datetime(2025, 5, 17, 9, 0),
            end_time=datetime(2025, 5, 17, 10, 0),
        )
        event2 = Event(
            title="Event 2",
            start_time=datetime(2025, 5, 17, 9, 30),
            end_time=datetime(2025, 5, 17, 10, 30),
        )
        event3 = Event(
            title="Event 3",
            start_time=datetime(2025, 5, 17, 10, 0),
            end_time=datetime(2025, 5, 17, 11, 0),
        )

        assert event1.overlaps(event2) is True
        assert event2.overlaps(event1) is True
        assert event1.overlaps(event3) is False
        assert event3.overlaps(event1) is False
        print("  ✅ test_event_overlap passed")

    def test_invalid_event_end_before_start(self):
        """Test that end time before start time raises error."""
        try:
            Event(
                title="Invalid",
                start_time=datetime(2025, 5, 17, 10, 0),
                end_time=datetime(2025, 5, 17, 9, 0),
            )
            assert False, "Should have raised ValueError"
        except ValueError:
            print("  ✅ test_invalid_event_end_before_start passed")


class TestScheduler:
    """Test Scheduler engine."""

    def test_add_and_list(self):
        """Test adding and listing events."""
        from src.storage import Storage
        from src.scheduler import Scheduler
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            storage = Storage(data_dir=__import__("pathlib").Path(tmpdir))
            scheduler = Scheduler(storage)

            event1 = Event(
                title="Morning Standup",
                start_time=datetime(2025, 5, 17, 9, 0),
                end_time=datetime(2025, 5, 17, 9, 30),
            )
            event2 = Event(
                title="Code Review",
                start_time=datetime(2025, 5, 17, 14, 0),
                end_time=datetime(2025, 5, 17, 15, 0),
            )

            scheduler.add_event(event1)
            scheduler.add_event(event2)

            all_events = scheduler.get_all_events()
            assert len(all_events) == 2

            day_events = scheduler.get_events_for_date(datetime(2025, 5, 17))
            assert len(day_events) == 2
            print("  ✅ test_add_and_list passed")

    def test_remove_event(self):
        """Test removing events."""
        from src.storage import Storage
        from src.scheduler import Scheduler
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            storage = Storage(data_dir=__import__("pathlib").Path(tmpdir))
            scheduler = Scheduler(storage)

            event = Event(
                title="To Remove",
                start_time=datetime(2025, 5, 17, 9, 0),
                end_time=datetime(2025, 5, 17, 10, 0),
            )
            scheduler.add_event(event)
            assert len(scheduler.get_all_events()) == 1

            result = scheduler.remove_event(event.id)
            assert result is True
            assert len(scheduler.get_all_events()) == 0
            print("  ✅ test_remove_event passed")

    def test_search_events(self):
        """Test searching events."""
        from src.storage import Storage
        from src.scheduler import Scheduler
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            storage = Storage(data_dir=__import__("pathlib").Path(tmpdir))
            scheduler = Scheduler(storage)

            scheduler.add_event(Event(
                title="Team Meeting",
                start_time=datetime(2025, 5, 17, 9, 0),
                end_time=datetime(2025, 5, 17, 10, 0),
                tag="work",
            ))
            scheduler.add_event(Event(
                title="Gym Session",
                start_time=datetime(2025, 5, 17, 18, 0),
                end_time=datetime(2025, 5, 17, 19, 0),
                tag="health",
            ))

            results = scheduler.search_events("team")
            assert len(results) == 1
            assert results[0].title == "Team Meeting"

            results = scheduler.search_events("work")
            assert len(results) == 1

            results = scheduler.search_events("xyz")
            assert len(results) == 0
            print("  ✅ test_search_events passed")


class TestConflictDetector:
    """Test conflict detection."""

    def test_detect_conflicts(self):
        """Test basic conflict detection."""
        from src.conflict import ConflictDetector

        detector = ConflictDetector()
        event1 = Event(
            title="Event 1",
            start_time=datetime(2025, 5, 17, 9, 0),
            end_time=datetime(2025, 5, 17, 10, 0),
        )
        event2 = Event(
            title="Event 2",
            start_time=datetime(2025, 5, 17, 9, 30),
            end_time=datetime(2025, 5, 17, 10, 30),
        )
        event3 = Event(
            title="Event 3",
            start_time=datetime(2025, 5, 17, 11, 0),
            end_time=datetime(2025, 5, 17, 12, 0),
        )

        conflicts = detector.detect([event1], event2)
        assert len(conflicts) == 1

        conflicts = detector.detect([event1], event3)
        assert len(conflicts) == 0
        print("  ✅ test_detect_conflicts passed")

    def test_find_free_slots(self):
        """Test finding free time slots."""
        from src.conflict import ConflictDetector

        detector = ConflictDetector()
        events = [
            Event("Meeting", datetime(2025, 5, 17, 9, 0), datetime(2025, 5, 17, 10, 0)),
            Event("Lunch", datetime(2025, 5, 17, 12, 0), datetime(2025, 5, 17, 13, 0)),
        ]

        free_slots = detector.find_free_slots(events, datetime(2025, 5, 17), 8, 18)
        assert len(free_slots) == 3  # 8-9, 10-12, 13-18
        print("  ✅ test_find_free_slots passed")

    def test_suggest_time(self):
        """Test time suggestion."""
        from src.conflict import ConflictDetector

        detector = ConflictDetector()
        events = [
            Event("Busy", datetime(2025, 5, 17, 9, 0), datetime(2025, 5, 17, 12, 0)),
        ]

        suggestion = detector.suggest_time(events, datetime(2025, 5, 17), 60, 8, 18)
        assert suggestion is not None
        assert suggestion[0].hour == 8  # First available slot at 8:00
        print("  ✅ test_suggest_time passed")


class TestTimezoneManager:
    """Test timezone utilities."""

    def test_timezone_conversion(self):
        """Test timezone conversion."""
        from src.timezone_utils import TimezoneManager

        tz = TimezoneManager("Asia/Shanghai")
        result = tz.convert_time("09:00", "Asia/Shanghai", "America/New_York")
        assert "09:00" in result["from_time"]
        assert "Asia/Shanghai" in result["from_time"]
        assert "America/New_York" in result["to_time"]
        print("  ✅ test_timezone_conversion passed")

    def test_utc_offset(self):
        """Test UTC offset calculation."""
        from src.timezone_utils import TimezoneManager

        tz = TimezoneManager("Asia/Shanghai")
        offset = tz.get_utc_offset()
        assert offset == "+08:00"

        offset_ny = tz.get_utc_offset("America/New_York")
        assert offset_ny.startswith("-") or offset_ny.startswith("+")
        print("  ✅ test_utc_offset passed")


def run_all_tests():
    """Run all test classes."""
    print("\n🧪 Running TimeSlot Tests...\n")

    test_classes = [
        TestEvent,
        TestScheduler,
        TestConflictDetector,
        TestTimezoneManager,
    ]

    passed = 0
    failed = 0

    for test_class in test_classes:
        instance = test_class()
        for method_name in dir(instance):
            if method_name.startswith("test_"):
                try:
                    getattr(instance, method_name)()
                    passed += 1
                except Exception as e:
                    print(f"  ❌ {method_name} failed: {e}")
                    failed += 1

    print(f"\n{'='*40}")
    print(f"  ✅ Passed: {passed}")
    if failed:
        print(f"  ❌ Failed: {failed}")
    print(f"{'='*40}\n")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
