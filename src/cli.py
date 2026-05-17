"""
TimeSlot - Lightweight Terminal Intelligent Schedule Engine

A zero-dependency CLI tool for smart schedule management with conflict detection,
multi-timezone support, recurring events, and beautiful terminal visualization.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .models import Event, EventPriority, RecurrenceType
from .scheduler import Scheduler
from .display import Display
from .storage import Storage
from .timezone_utils import TimezoneManager
from .conflict import ConflictDetector


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="timeslot",
        description="📅 TimeSlot - Lightweight Terminal Intelligent Schedule Engine",
        epilog="Examples:\n"
               "  timeslot add \"Team Meeting\" --start \"2025-05-17 09:00\" --duration 60m\n"
               "  timeslot list --date 2025-05-17\n"
               "  timeslot conflicts --date 2025-05-17\n"
               "  timeslot timeline --date 2025-05-17",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {_get_version()}")
    parser.add_argument("--data-dir", type=str, default=None,
                        help="Custom data directory for schedule storage")
    parser.add_argument("--timezone", type=str, default=None,
                        help="Set timezone (e.g., Asia/Shanghai, US/Eastern)")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new event")
    add_parser.add_argument("title", type=str, help="Event title")
    add_parser.add_argument("--start", "-s", type=str, required=True,
                            help="Start time (YYYY-MM-DD HH:MM or HH:MM for today)")
    add_parser.add_argument("--duration", "-d", type=str, default="60m",
                            help="Duration (e.g., 30m, 2h, 1h30m)")
    add_parser.add_argument("--desc", type=str, default="", help="Event description")
    add_parser.add_argument("--priority", "-p", type=str, default="normal",
                            choices=["low", "normal", "high", "urgent"],
                            help="Event priority")
    add_parser.add_argument("--tag", "-t", type=str, default="", help="Event tag/category")
    add_parser.add_argument("--location", "-l", type=str, default="", help="Event location")
    add_parser.add_argument("--recurrence", "-r", type=str, default="none",
                            choices=["none", "daily", "weekly", "biweekly", "monthly"],
                            help="Recurrence pattern")
    add_parser.add_argument("--color", "-c", type=str, default="",
                            help="Display color (blue, green, yellow, red, magenta, cyan)")

    # List command
    list_parser = subparsers.add_parser("list", help="List events")
    list_parser.add_argument("--date", type=str, default=None,
                             help="Date to list (YYYY-MM-DD or 'today', 'tomorrow', 'week')")
    list_parser.add_argument("--tag", type=str, default=None, help="Filter by tag")
    list_parser.add_argument("--priority", type=str, default=None,
                             choices=["low", "normal", "high", "urgent"],
                             help="Filter by priority")
    list_parser.add_argument("--limit", type=int, default=20, help="Max events to display")

    # Remove command
    rm_parser = subparsers.add_parser("remove", help="Remove an event")
    rm_parser.add_argument("id", type=str, help="Event ID to remove")
    rm_parser.add_argument("--force", "-f", action="store_true", help="Skip confirmation")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update an event")
    update_parser.add_argument("id", type=str, help="Event ID to update")
    update_parser.add_argument("--title", type=str, default=None, help="New title")
    update_parser.add_argument("--start", type=str, default=None, help="New start time")
    update_parser.add_argument("--duration", type=str, default=None, help="New duration")
    update_parser.add_argument("--desc", type=str, default=None, help="New description")
    update_parser.add_argument("--priority", type=str, default=None,
                               choices=["low", "normal", "high", "urgent"])
    update_parser.add_argument("--tag", type=str, default=None, help="New tag")
    update_parser.add_argument("--location", type=str, default=None, help="New location")

    # Conflicts command
    conflict_parser = subparsers.add_parser("conflicts", help="Detect schedule conflicts")
    conflict_parser.add_argument("--date", type=str, default=None,
                                 help="Date to check (default: today)")

    # Timeline command
    timeline_parser = subparsers.add_parser("timeline", help="Show visual timeline")
    timeline_parser.add_argument("--date", type=str, default=None,
                                 help="Date to visualize (default: today)")
    timeline_parser.add_argument("--hour-start", type=int, default=6,
                                 help="Timeline start hour (default: 6)")
    timeline_parser.add_argument("--hour-end", type=int, default=23,
                                 help="Timeline end hour (default: 23)")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show schedule statistics")
    stats_parser.add_argument("--period", type=str, default="week",
                              choices=["day", "week", "month"],
                              help="Statistics period")

    # Export command
    export_parser = subparsers.add_parser("export", help="Export schedule")
    export_parser.add_argument("--format", "-f", type=str, default="json",
                               choices=["json", "ics", "markdown"],
                               help="Export format")
    export_parser.add_argument("--output", "-o", type=str, default=None,
                               help="Output file path")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search events")
    search_parser.add_argument("query", type=str, help="Search query")
    search_parser.add_argument("--limit", type=int, default=20, help="Max results")

    # Clear command
    clear_parser = subparsers.add_parser("clear", help="Clear all events")
    clear_parser.add_argument("--force", "-f", action="store_true", help="Skip confirmation")

    # Timezone command
    tz_parser = subparsers.add_parser("tz", help="Timezone utilities")
    tz_parser.add_argument("action", type=str, default="list",
                           choices=["list", "set", "now", "convert"],
                           help="Timezone action")
    tz_parser.add_argument("--name", type=str, default=None, help="Timezone name")
    tz_parser.add_argument("--from", dest="tz_from", type=str, default=None,
                           help="Source timezone")
    tz_parser.add_argument("--to", dest="tz_to", type=str, default=None,
                           help="Target timezone")
    tz_parser.add_argument("--time", type=str, default=None, help="Time to convert")

    return parser


def _get_version() -> str:
    """Get version string."""
    return "1.0.0"


def _parse_duration(duration_str: str) -> timedelta:
    """Parse duration string like '30m', '2h', '1h30m' into timedelta."""
    duration_str = duration_str.lower().strip()
    total_minutes = 0

    # Parse hours
    if "h" in duration_str:
        parts = duration_str.split("h")
        try:
            hours = int(parts[0])
            total_minutes += hours * 60
            duration_str = parts[1] if len(parts) > 1 else ""
        except ValueError:
            pass

    # Parse minutes
    if "m" in duration_str:
        parts = duration_str.split("m")
        try:
            minutes = int(parts[0])
            total_minutes += minutes
        except ValueError:
            pass

    if total_minutes <= 0:
        total_minutes = 60  # Default 1 hour

    return timedelta(minutes=total_minutes)


def _parse_datetime(time_str: str) -> datetime:
    """Parse datetime string, supporting multiple formats."""
    time_str = time_str.strip()

    # Handle relative dates
    now = datetime.now()
    if time_str.lower() == "now":
        return now.replace(second=0, microsecond=0)
    elif time_str.lower() == "today":
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif time_str.lower() == "tomorrow":
        return (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)

    # Try full datetime format: YYYY-MM-DD HH:MM
    for fmt in ["%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M"]:
        try:
            return datetime.strptime(time_str, fmt)
        except ValueError:
            continue

    # Try time-only format: HH:MM (assume today)
    for fmt in ["%H:%M", "%H:%M:%S"]:
        try:
            parsed_time = datetime.strptime(time_str, fmt).time()
            return datetime.combine(now.date(), parsed_time)
        except ValueError:
            continue

    # Try date-only format: YYYY-MM-DD
    for fmt in ["%Y-%m-%d", "%Y/%m/%d"]:
        try:
            parsed_date = datetime.strptime(time_str, fmt).date()
            return datetime.combine(parsed_date, datetime.min.time().replace(hour=9))
        except ValueError:
            continue

    raise ValueError(f"Cannot parse datetime: '{time_str}'. "
                     "Expected formats: 'YYYY-MM-DD HH:MM', 'HH:MM', 'today', 'tomorrow'")


def _resolve_date(date_str: str) -> datetime:
    """Resolve a date string to a datetime."""
    if date_str is None:
        return datetime.now()

    date_str = date_str.strip().lower()
    now = datetime.now()

    if date_str == "today":
        return now
    elif date_str == "tomorrow":
        return now + timedelta(days=1)
    elif date_str == "yesterday":
        return now - timedelta(days=1)
    elif date_str == "week":
        return now
    elif date_str.startswith("+"):
        try:
            days = int(date_str[1:])
            return now + timedelta(days=days)
        except ValueError:
            pass

    # Try parsing as date
    for fmt in ["%Y-%m-%d", "%Y/%m/%d", "%m-%d", "%m/%d"]:
        try:
            parsed = datetime.strptime(date_str, fmt)
            if parsed.year == 1900:
                parsed = parsed.replace(year=now.year)
            return parsed
        except ValueError:
            continue

    raise ValueError(f"Cannot parse date: '{date_str}'")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # Initialize components
    data_dir = Path(args.data_dir) if args.data_dir else None
    tz_name = args.timezone
    storage = Storage(data_dir=data_dir)
    scheduler = Scheduler(storage)
    display = Display()
    conflict_detector = ConflictDetector()
    tz_manager = TimezoneManager(tz_name)

    try:
        if args.command == "add":
            _cmd_add(args, scheduler, display, conflict_detector, tz_manager)

        elif args.command == "list":
            _cmd_list(args, scheduler, display, tz_manager)

        elif args.command == "remove":
            _cmd_remove(args, scheduler, display)

        elif args.command == "update":
            _cmd_update(args, scheduler, display, conflict_detector, tz_manager)

        elif args.command == "conflicts":
            _cmd_conflicts(args, scheduler, display, conflict_detector, tz_manager)

        elif args.command == "timeline":
            _cmd_timeline(args, scheduler, display, tz_manager)

        elif args.command == "stats":
            _cmd_stats(args, scheduler, display, tz_manager)

        elif args.command == "export":
            _cmd_export(args, scheduler, display, tz_manager)

        elif args.command == "search":
            _cmd_search(args, scheduler, display)

        elif args.command == "clear":
            _cmd_clear(args, scheduler, display)

        elif args.command == "tz":
            _cmd_timezone(args, tz_manager, display)

    except KeyboardInterrupt:
        display.print_warning("\nOperation cancelled.")
        sys.exit(1)
    except Exception as e:
        display.print_error(f"Error: {e}")
        sys.exit(1)


def _cmd_add(args, scheduler, display, conflict_detector, tz_manager):
    """Handle 'add' command."""
    start_time = _parse_datetime(args.start)
    duration = _parse_duration(args.duration)
    end_time = start_time + duration

    priority_map = {
        "low": EventPriority.LOW,
        "normal": EventPriority.NORMAL,
        "high": EventPriority.HIGH,
        "urgent": EventPriority.URGENT,
    }

    recurrence_map = {
        "none": RecurrenceType.NONE,
        "daily": RecurrenceType.DAILY,
        "weekly": RecurrenceType.WEEKLY,
        "biweekly": RecurrenceType.BIWEEKLY,
        "monthly": RecurrenceType.MONTHLY,
    }

    event = Event(
        title=args.title,
        start_time=start_time,
        end_time=end_time,
        description=args.desc,
        priority=priority_map.get(args.priority, EventPriority.NORMAL),
        tag=args.tag,
        location=args.location,
        recurrence=recurrence_map.get(args.recurrence, RecurrenceType.NONE),
        color=args.color,
    )

    # Check for conflicts
    conflicts = conflict_detector.detect(scheduler.get_all_events(), event)
    if conflicts:
        display.print_warning(f"⚠️  Found {len(conflicts)} scheduling conflict(s):")
        for conflict in conflicts:
            display.print_warning(f"   ↳ Conflicts with: {conflict.title} "
                                  f"({conflict.start_time.strftime('%H:%M')} - "
                                  f"{conflict.end_time.strftime('%H:%M')})")
        display.print_info("Event added anyway. Use 'timeslot conflicts' to review.")

    scheduler.add_event(event)
    display.print_success(f"✅ Event added: {event.title}")
    display.print_info(f"   📅 {event.start_time.strftime('%Y-%m-%d %H:%M')} - "
                       f"{event.end_time.strftime('%H:%M')} "
                       f"({args.duration})")
    if event.tag:
        display.print_info(f"   🏷️  Tag: {event.tag}")
    if event.location:
        display.print_info(f"   📍 Location: {event.location}")
    if event.recurrence != RecurrenceType.NONE:
        display.print_info(f"   🔁 Recurrence: {event.recurrence.value}")


def _cmd_list(args, scheduler, display, tz_manager):
    """Handle 'list' command."""
    target_date = _resolve_date(args.date)
    events = scheduler.get_events_for_date(target_date)

    # Apply filters
    if args.tag:
        events = [e for e in events if e.tag and args.tag.lower() in e.tag.lower()]
    if args.priority:
        priority_map = {"low": EventPriority.LOW, "normal": EventPriority.NORMAL,
                        "high": EventPriority.HIGH, "urgent": EventPriority.URGENT}
        target_priority = priority_map.get(args.priority)
        if target_priority:
            events = [e for e in events if e.priority == target_priority]

    events = events[:args.limit]

    if not events:
        display.print_info(f"📭 No events found for "
                           f"{target_date.strftime('%Y-%m-%d')}.")
        return

    display.print_header(f"📅 Events for {target_date.strftime('%A, %Y-%m-%d')}")
    display.print_events_table(events)


def _cmd_remove(args, scheduler, display):
    """Handle 'remove' command."""
    event = scheduler.get_event(args.id)
    if not event:
        display.print_error(f"Event not found: {args.id}")
        sys.exit(1)

    if not args.force:
        confirm = input(f"Remove event '{event.title}'? [y/N] ").strip().lower()
        if confirm != "y":
            display.print_info("Cancelled.")
            return

    scheduler.remove_event(args.id)
    display.print_success(f"🗑️  Removed: {event.title}")


def _cmd_update(args, scheduler, display, conflict_detector, tz_manager):
    """Handle 'update' command."""
    event = scheduler.get_event(args.id)
    if not event:
        display.print_error(f"Event not found: {args.id}")
        sys.exit(1)

    updates = {}
    if args.title:
        updates["title"] = args.title
    if args.start:
        new_start = _parse_datetime(args.start)
        updates["start_time"] = new_start
        updates["end_time"] = new_start + (event.end_time - event.start_time)
    if args.duration:
        duration = _parse_duration(args.duration)
        updates["end_time"] = event.start_time + duration
    if args.desc is not None:
        updates["description"] = args.desc
    if args.priority:
        priority_map = {"low": EventPriority.LOW, "normal": EventPriority.NORMAL,
                        "high": EventPriority.HIGH, "urgent": EventPriority.URGENT}
        updates["priority"] = priority_map.get(args.priority, EventPriority.NORMAL)
    if args.tag is not None:
        updates["tag"] = args.tag
    if args.location is not None:
        updates["location"] = args.location

    if not updates:
        display.print_info("No updates specified.")
        return

    scheduler.update_event(args.id, **updates)
    updated_event = scheduler.get_event(args.id)
    display.print_success(f"✏️  Updated: {updated_event.title}")
    for key, value in updates.items():
        display.print_info(f"   ↳ {key}: {value}")


def _cmd_conflicts(args, scheduler, display, conflict_detector, tz_manager):
    """Handle 'conflicts' command."""
    target_date = _resolve_date(args.date)
    events = scheduler.get_events_for_date(target_date)

    all_conflicts = conflict_detector.detect_all(events)

    if not all_conflicts:
        display.print_success(f"✅ No conflicts found for "
                              f"{target_date.strftime('%Y-%m-%d')}.")
        return

    display.print_header(f"⚠️  Conflicts for {target_date.strftime('%Y-%m-%d')}")
    for i, (event, conflicts) in enumerate(all_conflicts, 1):
        display.print_warning(f"{i}. {event.title} "
                              f"({event.start_time.strftime('%H:%M')} - "
                              f"{event.end_time.strftime('%H:%M')})")
        for conflict in conflicts:
            display.print_warning(f"   ↳ Overlaps with: {conflict.title} "
                                  f"({conflict.start_time.strftime('%H:%M')} - "
                                  f"{conflict.end_time.strftime('%H:%M')})")


def _cmd_timeline(args, scheduler, display, tz_manager):
    """Handle 'timeline' command."""
    target_date = _resolve_date(args.date)
    events = scheduler.get_events_for_date(target_date)

    display.print_header(f"📊 Timeline for {target_date.strftime('%A, %Y-%m-%d')}")
    display.print_timeline(events, args.hour_start, args.hour_end)


def _cmd_stats(args, scheduler, display, tz_manager):
    """Handle 'stats' command."""
    now = datetime.now()
    if args.period == "day":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        period_str = "today"
    elif args.period == "week":
        start = now - timedelta(days=now.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=7)
        period_str = "this week"
    else:  # month
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            end = now.replace(year=now.year + 1, month=1, day=1)
        else:
            end = now.replace(month=now.month + 1, day=1)
        period_str = "this month"

    events = scheduler.get_events_in_range(start, end)
    display.print_header(f"📈 Schedule Statistics — {period_str}")
    display.print_stats(events, start, end)


def _cmd_export(args, scheduler, display, tz_manager):
    """Handle 'export' command."""
    events = scheduler.get_all_events()

    if not events:
        display.print_info("📭 No events to export.")
        return

    if args.format == "json":
        content = _export_json(events)
    elif args.format == "ics":
        content = _export_ics(events)
    elif args.format == "markdown":
        content = _export_markdown(events)
    else:
        display.print_error(f"Unsupported format: {args.format}")
        sys.exit(1)

    output_path = args.output
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
        display.print_success(f"📁 Exported {len(events)} events to {output_path}")
    else:
        print(content)


def _export_json(events) -> str:
    """Export events as JSON."""
    data = []
    for event in events:
        data.append({
            "id": event.id,
            "title": event.title,
            "start_time": event.start_time.isoformat(),
            "end_time": event.end_time.isoformat(),
            "description": event.description,
            "priority": event.priority.value,
            "tag": event.tag,
            "location": event.location,
            "recurrence": event.recurrence.value,
            "created_at": event.created_at.isoformat() if event.created_at else None,
        })
    return json.dumps(data, indent=2, ensure_ascii=False)


def _export_ics(events) -> str:
    """Export events as iCalendar format."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//TimeSlot//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
    ]
    for event in events:
        dt_start = event.start_time.strftime("%Y%m%dT%H%M%S")
        dt_end = event.end_time.strftime("%Y%m%dT%H%M%S")
        dt_stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
        lines.extend([
            "BEGIN:VEVENT",
            f"DTSTART:{dt_start}",
            f"DTEND:{dt_end}",
            f"DTSTAMP:{dt_stamp}",
            f"UID:{event.id}@timeslot",
            f"SUMMARY:{event.title}",
            f"DESCRIPTION:{event.description}",
            f"LOCATION:{event.location}" if event.location else "",
            f"CATEGORY:{event.tag}" if event.tag else "",
            f"PRIORITY:{_priority_to_ics(event.priority)}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)


def _priority_to_ics(priority: EventPriority) -> str:
    """Convert EventPriority to iCalendar priority (0-9)."""
    mapping = {
        EventPriority.LOW: "7",
        EventPriority.NORMAL: "5",
        EventPriority.HIGH: "3",
        EventPriority.URGENT: "1",
    }
    return mapping.get(priority, "5")


def _export_markdown(events) -> str:
    """Export events as Markdown."""
    lines = ["# 📅 Schedule Export", ""]
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Total events: {len(events)}")
    lines.append("")

    # Group by date
    from collections import defaultdict
    by_date = defaultdict(list)
    for event in sorted(events, key=lambda e: e.start_time):
        by_date[event.start_time.strftime("%Y-%m-%d")].append(event)

    for date, date_events in sorted(by_date.items()):
        lines.append(f"## {date}")
        lines.append("")
        for event in date_events:
            priority_emoji = {
                EventPriority.LOW: "🟢",
                EventPriority.NORMAL: "🔵",
                EventPriority.HIGH: "🟡",
                EventPriority.URGENT: "🔴",
            }.get(event.priority, "⚪")
            lines.append(f"- {priority_emoji} **{event.start_time.strftime('%H:%M')} - "
                         f"{event.end_time.strftime('%H:%M')}** | {event.title}")
            if event.description:
                lines.append(f"  - {event.description}")
            if event.location:
                lines.append(f"  - 📍 {event.location}")
            if event.tag:
                lines.append(f"  - 🏷️ {event.tag}")
        lines.append("")

    return "\n".join(lines)


def _cmd_search(args, scheduler, display):
    """Handle 'search' command."""
    results = scheduler.search_events(args.query, args.limit)
    if not results:
        display.print_info(f"🔍 No events matching '{args.query}'.")
        return

    display.print_header(f"🔍 Search results for '{args.query}' ({len(results)} found)")
    display.print_events_table(results)


def _cmd_clear(args, scheduler, display):
    """Handle 'clear' command."""
    events = scheduler.get_all_events()
    if not events:
        display.print_info("📭 No events to clear.")
        return

    if not args.force:
        confirm = input(f"Clear all {len(events)} events? [y/N] ").strip().lower()
        if confirm != "y":
            display.print_info("Cancelled.")
            return

    scheduler.clear_all()
    display.print_success(f"🗑️  Cleared {len(events)} events.")


def _cmd_timezone(args, tz_manager, display):
    """Handle 'tz' command."""
    if args.action == "list":
        display.print_header("🌐 Available Timezones")
        regions = tz_manager.list_common_timezones()
        for region, zones in regions.items():
            display.print_info(f"\n  📂 {region}")
            for zone in zones:
                marker = " ← current" if zone == tz_manager.current_timezone else ""
                display.print_info(f"     • {zone}{marker}")

    elif args.action == "set":
        if not args.name:
            display.print_error("Please specify timezone with --name")
            sys.exit(1)
        tz_manager.set_timezone(args.name)
        display.print_success(f"🌐 Timezone set to: {args.name}")

    elif args.action == "now":
        now = datetime.now(tz_manager.get_timezone())
        display.print_header("🕐 Current Time")
        display.print_info(f"  {tz_manager.current_timezone}: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        utc_now = datetime.now(timezone.utc)
        display.print_info(f"  UTC: {utc_now.strftime('%Y-%m-%d %H:%M:%S UTC')}")

    elif args.action == "convert":
        if not args.tz_from or not args.tz_to:
            display.print_error("Please specify --from and --to timezones")
            sys.exit(1)
        time_str = args.time or datetime.now().strftime("%H:%M")
        result = tz_manager.convert_time(time_str, args.tz_from, args.tz_to)
        display.print_header("🌐 Time Conversion")
        display.print_info(f"  {args.tz_from}: {result['from_time']}")
        display.print_info(f"  {args.tz_to}: {result['to_time']}")


if __name__ == "__main__":
    main()
