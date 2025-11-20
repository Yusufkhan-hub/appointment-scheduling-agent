import random
from datetime import datetime, timedelta

from langchain_core.tools import tool


@tool
def check_availability(date: str, appointment_type: str = "consultation") -> dict:
    """
    Check available time slots for a specific date and appointment type.

    Args:
        date (str): Date in YYYY-MM-DD format (e.g., 2025-01-20)
        appointment_type (str): One of: consultation (30min), followup (15min), physical (45min), specialist (60min)

    Returns:
        dict: Available slots with start_time, end_time, and availability
    """
    durations = {"consultation": 30, "followup": 15, "physical": 45, "specialist": 60}
    duration = durations.get(appointment_type.lower(), 30)

    start = datetime.strptime(f"{date} 08:00", "%Y-%m-%d %H:%M")
    slots = []
    booked = ["10:00", "14:30", "16:00"]  # random booked rtiming
    current = start
    while current.hour < 18:
        time_str = current.strftime("%H:%M")
        if time_str not in booked and current.hour != 12:  # Lunch break ----
            slots.append(
                {
                    "start_time": time_str,
                    "end_time": (current + timedelta(minutes=duration)).strftime(
                        "%H:%M"
                    ),
                    "duration_minutes": duration,
                }
            )
        current += timedelta(minutes=30)

    available = random.sample(slots, min(7, len(slots))) if slots else []
    return {
        "date": date,
        "appointment_type": appointment_type,
        "available_slots": available,
        "total_available": len(available),
    }
