import os
import logging
import firebase_admin
from firebase_admin import credentials, firestore, storage
from fastapi import FastAPI
import openai
from anthropic import Anthropic
from decouple import config
from twilio.rest import Client as TwilioClient

# Setup logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Environment variables
OPENAI_API_KEY = config("OPENAI_API_KEY", default=None)
ANTHROPIC_API_KEY = config("ANTHROPIC_API_KEY")
TWILIO_ACCOUNT_SID = config("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = config("TWILIO_AUTH_TOKEN")
TWILIO_NUMBER = config("TWILIO_NUMBER")
TWILIO_MESSAGING_SERVICE_SID = config("TWILIO_MESSAGING_SERVICE_SID")

# DEPRECATED: Single event ID no longer used (replaced by multi-tenant mapping)
# CURRENT_EVENT_ID = config("CURRENT_EVENT_ID")

FIREBASE_CREDENTIALS_PATH = config("FIREBASE_CREDENTIALS_PATH", default="yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json")
FIREBASE_STORAGE_BUCKET = config("FIREBASE_STORAGE_BUCKET", default="yemeni-youth-engagement.firebasestorage.app")

# Log the Messaging Service SID
logger.info(f"Loaded Messaging Service SID: {TWILIO_MESSAGING_SERVICE_SID}")

# Create lowercase versions for consistency
twilio_number = TWILIO_NUMBER
twilio_account_sid = TWILIO_ACCOUNT_SID
twilio_auth_token = TWILIO_AUTH_TOKEN

# Firebase initialization
cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
firebase_admin.initialize_app(cred, {
    'storageBucket': FIREBASE_STORAGE_BUCKET
})

# Initialize Firebase services
db = firestore.client()
bucket = storage.bucket()

# FastAPI app initialization
# app = FastAPI()

# AI Client Configuration
# Keep OpenAI for Whisper (speech-to-text) - it's still the best for that
openai_client = openai.Client(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# Anthropic/Claude for text completions and translations
anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)

# For backward compatibility, keep 'client' pointing to OpenAI for Whisper
client = openai_client

# Twilio Configuration
twilio_client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# OpenAI Assistant ID (deprecated, keeping for backward compatibility)
assistant_id = "asst_X5xy9McpwQ7p8F1UNOamObpd"

# ============================================================================
# MULTI-TENANT CONFIGURATION
# ============================================================================

# Phone Number to Event Mapping
# Maps incoming WhatsApp numbers to their corresponding survey events
PHONE_TO_EVENT_MAP = {
    "whatsapp:+358454903164": "syria_survey_2025",           # Syria (Arabic)
    "whatsapp:+358454901787": "armenia_survey_2025",         # Armenia (English)
    # "whatsapp:+358XXXXXXXX": "guinea_bissau_survey_2025", # Guinea-Bissau (Portuguese) - Add when number purchased
}

# Event to Collections Mapping
# Maps each event to its dedicated Firebase collections for complete data isolation
EVENT_TO_COLLECTIONS_MAP = {
    "syria_survey_2025": {
        "users": "syria_users",
        "responses": "syria_responses"
    },
    "armenia_survey_2025": {
        "users": "armenia_users",
        "responses": "armenia_responses"
    },
    "guinea_bissau_survey_2025": {
        "users": "guinea_bissau_users",
        "responses": "guinea_bissau_responses"
    }
}

def get_event_id_from_phone(phone_number: str) -> str:
    """
    Detect which survey event this message belongs to based on incoming phone number.

    Args:
        phone_number: The 'To' parameter from Twilio (which number received the message)
                     Format: "whatsapp:+358454903164"

    Returns:
        Event ID (e.g., 'syria_survey_2025')
        Defaults to 'syria_survey_2025' if phone number not recognized
    """
    event_id = PHONE_TO_EVENT_MAP.get(phone_number, "syria_survey_2025")
    logger.info(f"Phone {phone_number} mapped to event: {event_id}")
    return event_id

def get_collections_for_event(event_id: str) -> dict:
    """
    Get the correct Firebase collections for this survey event.

    Args:
        event_id: Event identifier (e.g., 'syria_survey_2025')

    Returns:
        Dictionary with collection names:
        {'users': 'syria_users', 'responses': 'syria_responses'}
    """
    collections = EVENT_TO_COLLECTIONS_MAP.get(
        event_id,
        EVENT_TO_COLLECTIONS_MAP["syria_survey_2025"]  # Default to Syria
    )
    logger.info(f"Event {event_id} uses collections: {collections}")
    return collections

# Add firestore to exports
__all__ = [
    'db',
    'logger',
    'twilio_client',
    'twilio_number',
    'client',
    'openai_client',
    'anthropic_client',
    'twilio_account_sid',
    'twilio_auth_token',
    'bucket',
    'firestore',
    'get_event_id_from_phone',
    'get_collections_for_event',
    'PHONE_TO_EVENT_MAP',
    'EVENT_TO_COLLECTIONS_MAP'
]
