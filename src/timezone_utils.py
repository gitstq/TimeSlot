"""
Timezone utilities for TimeSlot.
"""

from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo


class TimezoneManager:
    """Manage timezone conversions and display."""

    COMMON_TIMEZONES = {
        "Asia": [
            "Asia/Shanghai", "Asia/Tokyo", "Asia/Seoul", "Asia/Singapore",
            "Asia/Hong_Kong", "Asia/Taipei", "Asia/Kolkata", "Asia/Bangkok",
            "Asia/Dubai", "Asia/Jakarta",
        ],
        "Europe": [
            "Europe/London", "Europe/Paris", "Europe/Berlin", "Europe/Madrid",
            "Europe/Rome", "Europe/Amsterdam", "Europe/Moscow", "Europe/Istanbul",
        ],
        "Americas": [
            "America/New_York", "America/Chicago", "America/Denver",
            "America/Los_Angeles", "America/Toronto", "America/Vancouver",
            "America/Sao_Paulo", "America/Mexico_City", "America/Buenos_Aires",
        ],
        "Oceania": [
            "Australia/Sydney", "Australia/Melbourne", "Pacific/Auckland",
            "Pacific/Honolulu",
        ],
    }

    def __init__(self, timezone_name: Optional[str] = None):
        """Initialize timezone manager.

        Args:
            timezone_name: Initial timezone name. Defaults to local system timezone.
        """
        if timezone_name:
            self.current_timezone = timezone_name
        else:
            # Try to detect system timezone
            try:
                local_tz = datetime.now().astimezone().tzinfo
                self.current_timezone = str(local_tz)
            except Exception:
                self.current_timezone = "UTC"

    def get_timezone(self) -> ZoneInfo:
        """Get the current timezone as ZoneInfo object."""
        try:
            return ZoneInfo(self.current_timezone)
        except (KeyError, Exception):
            return ZoneInfo("UTC")

    def set_timezone(self, name: str) -> bool:
        """Set the current timezone.

        Args:
            name: Timezone name (e.g., 'Asia/Shanghai').

        Returns:
            True if successful, False if timezone not found.
        """
        try:
            ZoneInfo(name)
            self.current_timezone = name
            return True
        except (KeyError, Exception):
            return False

    def now(self) -> datetime:
        """Get current time in the configured timezone."""
        return datetime.now(self.get_timezone())

    def convert_time(
        self, time_str: str, from_tz: str, to_tz: str
    ) -> Dict[str, str]:
        """Convert a time between timezones.

        Args:
            time_str: Time string in 'HH:MM' format.
            from_tz: Source timezone name.
            to_tz: Target timezone name.

        Returns:
            Dict with 'from_time' and 'to_time' formatted strings.
        """
        try:
            from_zone = ZoneInfo(from_tz)
            to_zone = ZoneInfo(to_tz)
        except (KeyError, Exception) as e:
            raise ValueError(f"Invalid timezone: {e}")

        # Parse time
        try:
            parts = time_str.split(":")
            hour, minute = int(parts[0]), int(parts[1])
        except (ValueError, IndexError):
            raise ValueError(f"Invalid time format: '{time_str}'. Use 'HH:MM'.")

        today = datetime.now().date()
        naive_dt = datetime(today.year, today.month, today.day, hour, minute)
        from_dt = naive_dt.replace(tzinfo=from_zone)
        to_dt = from_dt.astimezone(to_zone)

        return {
            "from_time": f"{from_dt.strftime('%Y-%m-%d %H:%M')} ({from_tz})",
            "to_time": f"{to_dt.strftime('%Y-%m-%d %H:%M')} ({to_tz})",
        }

    def list_common_timezones(self) -> Dict[str, List[str]]:
        """List commonly used timezones grouped by region.

        Returns:
            Dict mapping region names to lists of timezone names.
        """
        return self.COMMON_TIMEZONES

    def get_utc_offset(self, tz_name: Optional[str] = None) -> str:
        """Get UTC offset for a timezone.

        Args:
            tz_name: Timezone name. Defaults to current timezone.

        Returns:
            UTC offset string (e.g., '+08:00', '-05:00').
        """
        name = tz_name or self.current_timezone
        try:
            tz = ZoneInfo(name)
            now = datetime.now(tz)
            offset = now.utcoffset()
            if offset is None:
                return "+00:00"
            total_seconds = int(offset.total_seconds())
            hours = total_seconds // 3600
            minutes = abs(total_seconds % 3600) // 60
            sign = "+" if hours >= 0 else "-"
            return f"{sign}{abs(hours):02d}:{minutes:02d}"
        except (KeyError, Exception):
            return "+00:00"
