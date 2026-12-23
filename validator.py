
import re


def validate_notification(data):

    required_fields = [
        "notificationId",
        "recipient",
        "message",
        "priority",
        "eventCategory"
    ]

    # Check required fields
    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"Missing required field: {field}")

        data[field] = data[field].strip()

    # Check email format
    email_pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

    if not re.match(email_pattern, data["recipient"]):
        raise ValueError("Please enter a valid email address")

    # Check priority
    allowed_priorities = ["HIGH", "MEDIUM", "LOW"]

    priority = data["priority"].upper()

    if priority not in allowed_priorities:
        raise ValueError("Priority must be HIGH, MEDIUM, or LOW")

    data["priority"] = priority

    # Standardize event category
    data["eventCategory"] = data["eventCategory"].upper()

    return data
