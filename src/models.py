"""
Data models for TimeSlot schedule events.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from uuid import uuid4


class EventPriority(Enum):
    """Event priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class RecurrenceType(Enum):
    """Event recurrence patterns."""
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"


@dataclass
class Event:
    """Represents a scheduled event."""
    title: str
    start_time: datetime
    end_time: datetime
    description: str = ""
    priority: EventPriority = EventPriority.NORMAL
    tag: str = ""
    location: str = ""
    recurrence: RecurrenceType = RecurrenceType.NONE
    color: str = ""
    id: str = field(default_factory=lambda: str(uuid4())[:8])
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validate event data after initialization."""
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

    @property
    def duration_minutes(self) -> int:
        """Get event duration in minutes."""
        delta = self.end_time - self.start_time
        return int(delta.total_seconds() / 60)

    @property
    def duration_str(self) -> str:
        """Get human-readable duration string."""
        minutes = self.duration_minutes
        if minutes < 60:
            return f"{minutes}m"
        hours = minutes // 60
        remaining = minutes % 60
        if remaining == 0:
            return f"{hours}h"
        return f"{hours}h{remaining}m"

    def overlaps(self, other: "Event") -> bool:
        """Check if this event overlaps with another event."""
        return (self.start_time < other.end_time) and (other.start_time < self.end_time)

    def to_dict(self) -> dict:
        """Serialize event to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "description": self.description,
            "priority": self.priority.value,
            "tag": self.tag,
            "location": self.location,
            "recurrence": self.recurrence.value,
            "color": self.color,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Event":
        """Deserialize event from dictionary."""
        priority_map = {p.value: p for p in EventPriority}
        recurrence_map = {r.value: r for r in RecurrenceType}

        return cls(
            id=data.get("id", str(uuid4())[:8]),
            title=data["title"],
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]),
            description=data.get("description", ""),
            priority=priority_map.get(data.get("priority", "normal"), EventPriority.NORMAL),
            tag=data.get("tag", ""),
            location=data.get("location", ""),
            recurrence=recurrence_map.get(data.get("recurrence", "none"), RecurrenceType.NONE),
            color=data.get("color", ""),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else datetime.now(),
        )
