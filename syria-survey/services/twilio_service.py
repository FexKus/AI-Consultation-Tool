from core.config import twilio_client, twilio_number

def send_message(to_number, message):
    """Send a message using Twilio."""
    try:
        twilio_client.messages.create(
            body=message,
            from_=f"whatsapp:{twilio_number}",
            to=f"whatsapp:{to_number}"
        )
        return True
    except Exception as e:
        print(f"Error sending message: {e}")
        return False
