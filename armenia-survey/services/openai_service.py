from anthropic import Anthropic
import logging
from decouple import config

# Initialize Anthropic client for Claude
client = Anthropic(api_key=config("ANTHROPIC_API_KEY"))

def generate_completion(system_message, user_input, max_tokens=150, temperature=0.5):
    """
    Generate a completion using Anthropic's Claude API.
    Using Claude Sonnet 4.5 for high-quality text processing.
    """
    try:
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_message,
            messages=[
                {"role": "user", "content": user_input}
            ]
        )
        return response.content[0].text.strip() if response.content else None
    except Exception as e:
        logging.error(f"Error generating Claude completion: {e}")
        return None
