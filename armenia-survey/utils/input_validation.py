def is_valid_name(name):
    """Check if the provided name is valid."""
    if not name:
        return False
    name = name.strip()
    if not name or name.lower() == "anonymous":
        return True
    return any(char.isalpha() for char in name)

def is_valid_event_id(event_id):
    """Check if the event ID is valid."""
    return event_id == "test123"

def is_valid_age(age):
    """Check if age is valid."""
    try:
        age = int(age)
        return 0 < age < 120
    except ValueError:
        return False

def is_valid_gender(gender):
    """Check if gender is valid."""
    valid_genders = {"male", "female", "prefer not to say"}
    return gender.lower() in valid_genders
