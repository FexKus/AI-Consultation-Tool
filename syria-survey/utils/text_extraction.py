def extract_event_id_with_llm(text):
    """Extract event ID from text."""
    # For testing, always return test123
    return "test123"

def extract_name_with_llm(text, event_id):
    """Extract name from text."""
    return text.strip()

def event_id_valid(event_id):
    """Check if event ID is valid."""
    # For testing, only allow test123
    return event_id == "test123"
