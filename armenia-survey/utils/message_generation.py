def generate_prompt_with_llm(event_name, event_location, participant_name=None):
    base_prompt = f"You are a friendly assistant at {event_name} in {event_location}."
    if participant_name:
        base_prompt += f" You have the participant's name: {participant_name}."
    return base_prompt

def generate_bot_instructions(context=None):
    instructions = """You are a professional survey bot. Keep responses brief and focused."""
    if context:
        instructions += f" Context: {context}"
    return instructions

def generate_initial_message1():
    return "Welcome! Please provide your event ID to begin the survey."

def generate_age_prompt_with_llm():
    return "Could you please share your age? This helps us understand our audience better."

def generate_gender_prompt_with_llm():
    return "What gender do you identify as? This information helps us ensure diverse representation."

def generate_region_prompt_with_llm():
    return "Which region are you from? This helps us understand the geographical distribution of participants."

def create_welcome_message(event_name=None, participant_name=None):
    message = "Welcome to our survey!"
    if event_name:
        message += f" Thank you for participating in {event_name}."
    if participant_name and participant_name.lower() != "anonymous":
        message += f" Nice to meet you, {participant_name}!"
    return message
