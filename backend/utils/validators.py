from datetime import date


VALID_PRIORITIES = {"High", "Medium", "Low"}
VALID_STATUSES = {"Pending", "In Progress", "Completed"}


def validate_required(data, fields):
    missing = [field for field in fields if not data.get(field)]
    if missing:
        return f"Missing required field(s): {', '.join(missing)}"
    return None


def validate_password(password):
    if len(password or "") < 8:
        return "Password must be at least 8 characters long"
    if not any(char.isdigit() for char in password):
        return "Password must include a number"
    if not any(char.isupper() for char in password):
        return "Password must include an uppercase letter"
    return None


def parse_due_date(value):
    if not value:
        return None, None
    try:
        return date.fromisoformat(value), None
    except ValueError:
        return None, "due_date must use YYYY-MM-DD format"


def normalize_priority(value):
    if not value:
        return "Medium", None
    priority = value.title()
    if priority not in VALID_PRIORITIES:
        return None, "Priority must be High, Medium, or Low"
    return priority, None


def normalize_status(value):
    if not value:
        return "Pending", None
    status = " ".join(part.capitalize() for part in value.split())
    if status not in VALID_STATUSES:
        return None, "Status must be Pending, In Progress, or Completed"
    return status, None

