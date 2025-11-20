import random
import string

from langchain_core.tools import tool


@tool
def book_appointment(
    date: str,
    start_time: str,
    patient_name: str,
    patient_phone: str,
    patient_email: str,
    reason: str,
) -> dict:
    """
    Book a medical appointment and return confirmation details.

    Args:
        date (str): Appointment date (YYYY-MM-DD)
        start_time (str): Start time (HH:MM)
        patient_name (str): Full name of patient
        patient_phone (str): Contact phone number
        patient_email (str): Email for confirmation
        reason (str): Reason for visit

    Returns:
        dict: Booking confirmation with ID and details
    """
    confirmation_code = "A2Z" + "".join(random.choices(string.digits, k=6))

    return {
        "success": True,
        "booking_id": confirmation_code,
        "message": "Appointment successfully booked!",
        "details": {
            "patient_name": patient_name,
            "date": date,
            "time": start_time,
            "reason": reason,
            "confirmation_code": confirmation_code,
            "clinic": "A2Z Medical Clinic",
            "phone": "(+91) 123-123-4567",
        },
    }
