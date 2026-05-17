"""
Terminal display utilities for TimeSlot.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import List, Optional

from .models import Event, EventPriority


class Display:
    """Terminal display formatter with colors and layouts."""

    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "gray": "\033[90m",
        "bg_blue": "\033[44m",
        "bg_green": "\033[42m",
        "bg_yellow": "\033[43m",
        "bg_red": "\033[41m",
        "bg_magenta": "\033[45m",
        "bg_cyan": "\033[46m",
    }

    PRIORITY_COLORS = {
        EventPriority.LOW: "green",
        EventPriority.NORMAL: "blue",
        EventPriority.HIGH: "yellow",
        EventPriority.URGENT: "red",
    }

    PRIORITY_EMOJIS = {
        EventPriority.LOW: "🟢",
        EventPriority.NORMAL: "🔵",
        EventPriority.HIGH: "🟡",
        EventPriority.URGENT: "🔴",
    }

    def __init__(self):
        """Initialize display, detect color support."""
        self._color_enabled = self._detect_color_support()

    def _detect_color_support(self) -> bool:
        """Detect if terminal supports colors."""
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("TERM") in ("dumb", ""):
            return False
        if sys.platform == "win32":
            return os.environ.get("ANSICON") is not None or "256color" in os.environ.get("TERM", "")
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    def _colorize(self, text: str, color: str) -> str:
        """Apply color to text if supported."""
        if not self._color_enabled:
            return text
        code = self.COLORS.get(color, "")
        reset = self.COLORS["reset"]
        return f"{code}{text}{reset}"

    def _bold(self, text: str) -> str:
        """Make text bold."""
        return self._colorize(text, "bold")

    def _dim(self, text: str) -> str:
        """Make text dim."""
        return self._colorize(text, "dim")

    def print_success(self, msg: str):
        """Print success message."""
        print(self._colorize(msg, "green"))

    def print_error(self, msg: str):
        """Print error message."""
        print(self._colorize(msg, "red"), file=sys.stderr)

    def print_warning(self, msg: str):
        """Print warning message."""
        print(self._colorize(msg, "yellow"))

    def print_info(self, msg: str):
        """Print info message."""
        print(self._colorize(msg, "cyan"))

    def print_header(self, title: str):
        """Print section header."""
        width = max(50, len(title) + 4)
        line = "─" * width
        print()
        print(self._colorize(f"  {title}", "bold"))
        print(self._colorize(line, "dim"))

    def print_events_table(self, events: List[Event]):
        """Print events in a formatted table."""
        if not events:
            return

        # Calculate column widths
        id_width = max(len(e.id) for e in events)
        title_width = max(len(e.title) for e in events)
        title_width = min(title_width, 40)

        # Header
        header = (
            f"  {'ID':<{id_width}}  "
            f"{'Time':<12}  "
            f"{'Duration':<8}  "
            f"{'Priority':<8}  "
            f"{'Title':<{title_width}}  "
            f"{'Tag':<10}  "
            f"{'Location'}"
        )
        print(self._bold(header))
        print(self._dim("  " + "─" * len(header)))

        for event in events:
            time_str = f"{event.start_time.strftime('%H:%M')}-{event.end_time.strftime('%H:%M')}"
            priority_color = self.PRIORITY_COLORS.get(event.priority, "white")
            priority_str = self._colorize(event.priority.value, priority_color)

            title_display = event.title[:title_width]
            tag_display = event.tag[:10] if event.tag else self._dim("-")
            location_display = event.location[:20] if event.location else self._dim("-")

            row = (
                f"  {event.id:<{id_width}}  "
                f"{time_str:<12}  "
                f"{event.duration_str:<8}  "
                f"{priority_str:<8}  "
                f"{title_display:<{title_width}}  "
                f"{tag_display:<10}  "
                f"{location_display}"
            )
            print(row)

        print()

    def print_timeline(self, events: List[Event], hour_start: int = 6, hour_end: int = 23):
        """Print visual timeline of events."""
        if not events:
            print(self._dim("  No events to display."))
            return

        # Build timeline grid
        total_hours = hour_end - hour_start
        width = min(total_hours * 4, 80)  # 4 chars per hour, max 80

        print()
        # Hour labels
        hour_labels = ""
        for h in range(hour_start, hour_end):
            label = f"{h:02d}"
            hour_labels += label + "   "
        print(self._bold(f"  {hour_labels}"))
        print(self._dim("  " + "─" * len(hour_labels)))

        # Event bars
        for event in events:
            start_hour = event.start_time.hour + event.start_time.minute / 60
            end_hour = event.end_time.hour + event.end_time.minute / 60

            # Clamp to display range
            start_hour = max(start_hour, hour_start)
            end_hour = min(end_hour, hour_end)

            if start_hour >= hour_end or end_hour <= hour_start:
                continue

            start_pos = int((start_hour - hour_start) / total_hours * width)
            end_pos = int((end_hour - hour_start) / total_hours * width)
            bar_length = max(end_pos - start_pos, 2)

            priority_color = self.PRIORITY_COLORS.get(event.priority, "blue")
            bar = self._colorize("█" * bar_length, priority_color)

            label = f"{event.start_time.strftime('%H:%M')} {event.title}"
            if len(label) > 30:
                label = label[:27] + "..."

            indent = " " * start_pos
            print(f"  {indent}{bar} {label}")

        print()

    def print_stats(self, events: List[Event], start: datetime, end: datetime):
        """Print schedule statistics."""
        if not events:
            print(self._dim("  No events in this period."))
            return

        total_events = len(events)
        total_minutes = sum(e.duration_minutes for e in events)
        total_hours = total_minutes / 60

        # Count by priority
        priority_counts = {}
        for p in EventPriority:
            priority_counts[p] = len([e for e in events if e.priority == p])

        # Count by tag
        tag_counts = {}
        for e in events:
            if e.tag:
                tag_counts[e.tag] = tag_counts.get(e.tag, 0) + 1

        # Busiest day
        day_counts = {}
        for e in events:
            day = e.start_time.strftime("%Y-%m-%d")
            day_counts[day] = day_counts.get(day, 0) + 1
        busiest_day = max(day_counts, key=day_counts.get) if day_counts else "N/A"

        # Average events per day
        days_in_range = max((end - start).days, 1)
        avg_per_day = total_events / days_in_range

        print(f"  📊 Total Events:    {self._bold(str(total_events))}")
        print(f"  ⏱️  Total Duration:  {self._bold(f'{total_hours:.1f}h')} ({total_minutes}m)")
        print(f"  📅 Period:          {start.strftime('%Y-%m-%d')} → {end.strftime('%Y-%m-%d')} ({days_in_range} days)")
        print(f"  📈 Avg/Day:         {self._bold(f'{avg_per_day:.1f}')} events")
        print(f"  🔥 Busiest Day:     {self._bold(busiest_day)} ({day_counts.get(busiest_day, 0)} events)")
        print()

        # Priority breakdown
        print(f"  {'Priority Breakdown:':<20}")
        for priority, count in priority_counts.items():
            if count > 0:
                emoji = self.PRIORITY_EMOJIS.get(priority, "⚪")
                bar = self._colorize("█" * count, self.PRIORITY_COLORS.get(priority, "white"))
                print(f"    {emoji} {priority.value:<10} {bar} {count}")
        print()

        # Tag breakdown
        if tag_counts:
            print(f"  {'Tag Breakdown:':<20}")
            for tag, count in sorted(tag_counts.items(), key=lambda x: -x[1]):
                bar = self._colorize("█" * count, "cyan")
                print(f"    🏷️  {tag:<15} {bar} {count}")
            print()

    def print_banner(self):
        """Print the TimeSlot banner."""
        banner = r"""
  ╔══════════════════════════════════════════════════╗
  ║                                                  ║
  ║   📅  TimeSlot                                   ║
  ║   Lightweight Terminal Intelligent Schedule      ║
  ║   Engine                                         ║
  ║                                                  ║
  ╚══════════════════════════════════════════════════╝
"""
        print(self._colorize(banner, "cyan"))
