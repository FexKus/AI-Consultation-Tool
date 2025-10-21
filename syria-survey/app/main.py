# Standard Library Imports
import os
import io
import json
import time
import asyncio
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime, timedelta
from functools import wraps

# FastAPI imports
from fastapi import FastAPI, Form, Response, HTTPException, BackgroundTasks, Query
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse

# Twilio imports
from twilio.twiml.messaging_response import MessagingResponse
from twilio.base.exceptions import TwilioRestException

# OpenAI imports - For Whisper speech-to-text only
from openai import OpenAI
from openai import APIError, OpenAIError, APIConnectionError, RateLimitError, AuthenticationError

# Anthropic imports - For Claude text completions and translations
from anthropic import Anthropic, APIError as AnthropicAPIError

# Firebase imports
from firebase_admin import firestore
from firebase_admin import exceptions as firebase_exceptions

# Import local modules
from core.config import (
    db,
    logger,
    twilio_client,
    twilio_number,
    client as openai_client,
    anthropic_client,
    twilio_account_sid,
    twilio_auth_token,
    bucket,
    TWILIO_MESSAGING_SERVICE_SID,
    get_event_id_from_phone,
    get_collections_for_event
)
from core.error_handling import (
    handle_api_error,
    DatabaseOperationError,
    MessageDeliveryError
)
from services.survey_manager import SurveyManager
from services.data_export_service import DataExportService, RESPONSE_FIELDS

# Initialize FastAPI app
app = FastAPI()

# Initialize services
survey_manager = SurveyManager(db)
data_export_service = DataExportService(db=db)

# Updated retry_with_backoff decorator for Python 3.12 compatibility
def retry_with_backoff(
    retries=3,
    backoff_in_seconds=1,
    exceptions_to_check=(TwilioRestException,
                         OpenAIError,
                         APIError,
                         firebase_exceptions.FirebaseError,
                         requests.exceptions.RequestException,
                         DatabaseOperationError,
                         MessageDeliveryError)
):
    """
    Retry a function with exponential backoff when specific exceptions occur.

    Args:
        retries: Number of times to retry
        backoff_in_seconds: Initial backoff time in seconds, doubled after each retry
        exceptions_to_check: Tuple of exception classes that should trigger a retry
    """
    # Verify all exceptions inherit from BaseException
    for exc in exceptions_to_check:
        if not issubclass(exc, BaseException):
            raise TypeError(f"Exception {exc} is not a subclass of BaseException")

    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            delay = backoff_in_seconds
            last_exception = None

            for attempt in range(retries + 1):
                try:
                    result = func(*args, **kwargs)
                    if asyncio.iscoroutine(result):
                        return await result
                    return result
                except exceptions_to_check as e:
                    last_exception = e
                    if attempt == retries:
                        logger.error(f"Final retry failed for {func.__name__}: {str(e)}")
                        raise
                    logger.warning(
                        f"Retry {attempt + 1}/{retries} for {func.__name__} "
                        f"after {delay} seconds. Error: {str(e)}"
                    )
                    await asyncio.sleep(delay)
                    delay *= 2

            # We should never reach here, but just in case
            if last_exception:
                raise last_exception
            return None

        return wrapper
    return decorator

# --------------------------------------------------------------------
# Quick helper: does the inbound Body match one of our button captions?
# --------------------------------------------------------------------
def is_button_response(user_input: str) -> bool:
    """
    Return True when Body matches one of the quick‑reply button captions that
    exist in the current UN‑GIM flow.  The check is *case‑insensitive* for Latin
    chars and *case‑sensitive* for Arabic so we don't mis‑match punctuation.
    """
    text = user_input.strip()

    # DEBUG: Log the exact input received
    logger.info(f"🔍 Button detection - Input: '{text}' | Length: {len(text)} | Bytes: {text.encode('utf-8')}")

    # 1️⃣  Universal yes / no used during welcome
    universal_yes = [
        "yes", "yes please", "yes, please",                 # English
        "نعم",                                              # Arabic - simple
        "نعم، من فضلك",                                    # Arabic - Syria button (no period)
        "نعم، من فضلك."                                    # Arabic - Syria button (with period)
    ]
    universal_no  = [
        "no", "no thank you", "no, thank you",              # English
        "لا",                                               # Arabic - simple
        "لا، شكراً",                                       # Arabic - Syria button (no period)
        "لا، شكراً."                                       # Arabic - Syria button (with period)
    ]

    # 2️⃣  Demographic quick‑reply buttons
    gender_btns = [
        "Female", "Male", "Prefer not to say"
    ]
    org_btns    = [
        "Member State", "United Nations",
        "Regional Organization", "Civil Society"
    ]
    region_btns = [
        "Europe", "Africa", "Americas",
        "Asia‑Pacific", "Middle East"
    ]

    known_buttons = universal_yes + universal_no + gender_btns + org_btns + region_btns

    # latin‑only entries  → case‑insensitive match
    # Check if *any* character is within the basic Latin range (more robust than just A-z)
    is_latin_predominant = any('a' <= ch.lower() <= 'z' for ch in text)

    # DEBUG: Log detection path
    logger.info(f"🔍 Button detection - Latin predominant: {is_latin_predominant}")

    if is_latin_predominant:
         # Filter known_buttons to only those containing Latin chars for case-insensitive comparison
         latin_known_buttons = {b.lower() for b in known_buttons if any('a' <= c.lower() <= 'z' for c in b)}
         matched = text.lower() in latin_known_buttons
         logger.info(f"🔍 Button detection - Latin match result: {matched}")
         return matched


    # arabic (or other RTL) entries → exact match (includes punctuation sensitivity)
    # Filter known_buttons for exact match comparison
    exact_match_buttons = {b for b in known_buttons if not any('a' <= c.lower() <= 'z' for c in b)}
    logger.info(f"🔍 Button detection - Arabic exact match buttons: {exact_match_buttons}")
    logger.info(f"🔍 Button detection - Checking if '{text}' in {exact_match_buttons}")
    matched = text in exact_match_buttons
    logger.info(f"🔍 Button detection - Arabic match result: {matched}")
    return matched


@retry_with_backoff(retries=3, exceptions_to_check=(TwilioRestException,))
async def send_interactive_message(phone_number: str, content_sid: str, user_ref=None):
    """Send an interactive message using Twilio's Content API."""
    try:
        logger.info(f"Starting to send interactive message to {phone_number}")
        logger.info(f"Using content_sid: {content_sid}")
        logger.info(f"Using messaging_service_sid: {TWILIO_MESSAGING_SERVICE_SID}")

        if user_ref:
            user_ref.update({"last_template_sent": content_sid})
            logger.info("Updated user_ref with last_template_sent")

        message = twilio_client.messages.create(
            to=phone_number,
            messaging_service_sid=TWILIO_MESSAGING_SERVICE_SID,
            content_sid=content_sid,
            content_variables={}
        )
        logger.info(f"Successfully sent interactive message. Message SID: {message.sid}")
        return True
    except TwilioRestException as e:
        logger.error(f"Twilio Error sending interactive message: {str(e)}")
        logger.error(f"Error Code: {e.code}")
        logger.error(f"Error Message: {e.msg}")
        return False
    except Exception as e:
        logger.error(f"General error sending interactive message: {str(e)}")
        return False

async def send_farewell_message(phone_number: str):
    """Send goodbye message if user opts out."""
    try:
        twilio_client.messages.create(
            body="No problem, thank you for your time!",
            from_=f"whatsapp:{twilio_number}",
            to=phone_number
        )
        return True
    except Exception as e:
        logger.error(f"Error sending farewell: {e}")
        return False

@retry_with_backoff(retries=3, exceptions_to_check=(TwilioRestException,))
async def handle_button_response(phone_number: str, button_text: str, event_id: str = "syria_survey_2025", collections: dict = None):
    """
    Handle interactive button replies:
      1. Quick‑reply 'Begin demographics?'
      2. Gender / Org / Region buttons
      3. Legacy Yes/No fallbacks

    Args:
        phone_number: User's WhatsApp number
        button_text: The button text they clicked
        event_id: Survey event ID (QUICK FIX: from webhook context)
        collections: Event-specific collections (QUICK FIX: from webhook context)
    """
    # QUICK FIX: If collections not provided, get from event_id
    if collections is None:
        from core.config import get_collections_for_event
        collections = get_collections_for_event(event_id)

    clean_phone = phone_number.replace('whatsapp:', '')
    user_ref    = db.collection(collections['users']).document(clean_phone)  # FIXED: Use event-specific collection
    user_doc    = user_ref.get()
    user_data   = user_doc.to_dict() if user_doc.exists else {}

    last_template = user_data.get("last_template_sent", "")
    current_step  = user_data.get('welcome_step', 0)

    logger.info(f"🔘 handle_button_response - Button: '{button_text}' | Phone: {phone_number}")
    logger.info(f"🔘 handle_button_response - last_template: {last_template} | step: {current_step}")
    logger.info(f"🔘 handle_button_response - event_id: {event_id} | collections: {collections}")

    # Always clear template marker
    user_ref.update({"last_template_sent": None})
    logger.info(f"🔘 handle_button_response - Cleared last_template_sent")

    # ---- template ID groups ----
    # SYRIA templates (Arabic)
    demographics_start_templates = [
        "HXa11296373ef7770959dacfc9f98a92fb",  # Old template
        "HXac00077a606167d6cf69a6f973b311b9"   # Syria consent button - ADDED
    ]
    gender_templates   = [
        "HX829802f8ebc4c868e82b5d2d0edae28b",  # Old template
        "HXa536197467d8336d3302bc4de460390d"   # Syria gender - ADDED
    ]
    org_templates      = [
        "HXdeef0105e3449e35b1a95d36809cf396",  # Old template
        "HX670774fba7f7a5409c74df3ad6fee562"   # Syria org affiliation - ADDED
    ]
    region_templates   = [
        "HX8243fdc7ef0a2f0d3d2a549a86f143b3",  # Old template
        "HX007ec9c1d8114cee48d3321b5d6fea08"   # Syria region/work - ADDED
    ]

    # 1. Begin‑demographics quick‑reply
    if last_template in demographics_start_templates:
        logger.info(f"🎯 Matched demographics_start_templates - last_template: {last_template}")
        yes_set = {"yes", "yes please", "yes, please", "نعم", "نعم، من فضلك", "نعم، من فضلك."}  # Added Syria variations
        no_set  = {"no", "no thank you", "no, thank you", "لا", "لا، شكراً", "لا، شكراً."}  # Added Syria variations
        txt = button_text.strip().lower()

        logger.info(f"🎯 Checking button text - txt: '{txt}' | yes_set: {yes_set}")

        if txt in yes_set:
            logger.info(f"✅ YES button detected! Starting demographic collection")
            user_ref.update({
                "collecting_demographics": True,
                "current_demographic_field": "gender",
                "welcome_step": 4,
                "last_interaction": datetime.utcnow()
            })
            logger.info(f"✅ Updated user state - collecting_demographics=True, field=gender")
            await start_demographic_collection(phone_number, user_ref, event_id)  # FIXED: Pass event_id
            logger.info(f"✅ Demographic collection started successfully")
            return False
        else:
            logger.info(f"❌ Button text '{txt}' NOT in yes_set")

        if txt in no_set:
            await send_farewell_message(phone_number)
            user_ref.update({
                "survey_state": {
                    "ended": True,
                    "completed": False,
                    "opted_out_at": datetime.utcnow()
                },
                "last_interaction": datetime.utcnow()
            })
            return True

    # 2. Demographic selector buttons
    if last_template in gender_templates + org_templates + region_templates:
        if user_data.get('collecting_demographics'):
            resp = await handle_demographic_response(phone_number, button_text, user_ref, event_id)  # FIXED: Pass event_id
            if resp and resp.get('message'): # Check if resp is not None
                twilio_client.messages.create(
                    body=resp['message'],
                    from_=f"whatsapp:{twilio_number}",
                    to=phone_number
                )
            return False

    # 3. Generic Yes / No fallback for older templates
    # Use startswith with a tuple for cleaner check
    if button_text.strip().lower().startswith(("yes", "نعم")):
        if isinstance(current_step, int):
            user_ref.update({
                "welcome_step": current_step + 1,
                "last_interaction": datetime.utcnow()
            })
        await send_welcome_sequence(phone_number, user_ref)
        return False

    # Use startswith with a tuple for cleaner check
    if button_text.strip().lower().startswith(("no", "لا")):
        await send_farewell_message(phone_number)
        user_ref.update({
            "survey_state": {
                "ended": True,
                "completed": False,
                "opted_out_at": datetime.utcnow()
            },
            "last_interaction": datetime.utcnow()
        })
        return True

    logger.warning(f"Unhandled button '{button_text}' for template '{last_template}'.")
    return False

@retry_with_backoff(
    retries=3,
    exceptions_to_check=(TwilioRestException, OpenAIError, firebase_exceptions.FirebaseError, requests.exceptions.RequestException)
)
async def handle_audio_message(audio_url, phone_number, question_number):
    try:
        # Download from Twilio
        r = requests.get(audio_url, auth=HTTPBasicAuth(twilio_account_sid, twilio_auth_token))
        r.raise_for_status()

        # Upload to Firebase
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"Voice Message Storage/{phone_number}/{timestamp}.ogg"
        blob = bucket.blob(filename)
        blob.upload_from_string(r.content, content_type="audio/ogg")

        firebase_audio_url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(days=6),
            method="GET"
        )

        # Transcribe and translate
        temp_path = "temp_audio.ogg"
        try:
            with open(temp_path, "wb") as f:
                f.write(r.content)

            # First pass: Get original transcription
            with open(temp_path, "rb") as audio_file:
                transcript_obj = openai_client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    response_format="json"
                )
            original_text = transcript_obj.text

            # Second pass: Get English translation
            with open(temp_path, "rb") as audio_file2:
                translation_obj = openai_client.audio.translations.create(
                    model="whisper-1",
                    file=audio_file2,
                    response_format="text"
                )
                english_text = translation_obj.strip()

            logger.info(f"Audio processed: Original={original_text}, Translation={english_text}")
            logger.info(f"Processed audio response: url={firebase_audio_url}, transcription={original_text}, translation={english_text}")

            return firebase_audio_url, {
                'original_text': original_text,
                'english_translation': english_text
            }

        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    except Exception as e:
        logger.error(f"Error in handle_audio_message: {e}")
        return None, None

@app.get("/list-audio-files", response_class=HTMLResponse)
async def list_audio_files():
    """
    Lists audio file metadata with playback/download links.
    """
    try:
        audio_files = db.collection('audio_files') \
                        .order_by('timestamp', direction=firestore.Query.DESCENDING) \
                        .stream()

        html_content = """
        <html>
        <head>
            <title>Audio Files</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                table { border-collapse: collapse; width: 100%; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f4f4f4; }
                .download-btn {
                    background-color: #4CAF50;
                    color: white;
                    padding: 6px 12px;
                    text-decoration: none;
                    border-radius: 4px;
                    display: inline-block;
                }
                .audio-player {
                    margin: 10px 0;
                }
            </style>
        </head>
        <body>
            <h1>Audio Files</h1>
            <table>
                <tr>
                    <th>Phone Number</th>
                    <th>Timestamp</th>
                    <th>Question #</th>
                    <th>Actions</th>
                </tr>
        """

        for doc in audio_files:
            data = doc.to_dict()
            ts = data.get('timestamp')
            if isinstance(ts, datetime):
                ts = ts.strftime('%Y-%m-%d %H:%M:%S')

            html_content += f"""
                <tr>
                    <td>{data.get('phone_number','N/A')}</td>
                    <td>{ts}</td>
                    <td>{data.get('question_number','N/A')}</td>
                    <td>
                        <audio class="audio-player" controls>
                            <source src="{data.get('firebase_url','')}" type="audio/ogg">
                            Your browser does not support the audio element.
                        </audio>
                        <br>
                        <a href="{data.get('firebase_url','')}"
                           class="download-btn" target="_blank">Download</a>
                    </td>
                </tr>
            """

        html_content += """
            </table>
        </body>
        </html>
        """
        return html_content

    except Exception as e:
        logger.error(f"Error listing audio files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download-audio/{phone_number}/{filename}")
async def download_audio(phone_number: str, filename: str):
    """
    Generate a signed download URL for a specific .ogg file in Firebase storage.
    """
    try:
        audio_query = db.collection('audio_files') \
                        .where('phone_number','==',phone_number) \
                        .where('firebase_path','==',f"Voice Message Storage/{phone_number}/{filename}") \
                        .limit(1).stream()

        audio_doc = next(audio_query, None)
        if audio_doc:
            audio_data = audio_doc.to_dict()
            if 'firebase_url' in audio_data:
                return RedirectResponse(audio_data['firebase_url'])

        blob = bucket.blob(f"Voice Message Storage/{phone_number}/{filename}")
        if not blob.exists():
            raise HTTPException(status_code=404, detail="Audio file not found")

        url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(days=6),
            method="GET",
            response_disposition=f'attachment; filename=\"{filename}\"',
            response_type='audio/ogg'
        )

        if audio_doc:
            audio_doc.reference.update({'firebase_url': url})

        return RedirectResponse(url)

    except Exception as e:
        logger.error(f"Error generating download URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/message")
async def handle_message(
    From: str = Form(...),
    To: str = Form(...),  # NEW: Which number received the message
    Body: str = Form(""),
    NumMedia: str = Form("0"),
    MediaContentType0: str = Form(""),
    MediaUrl0: str = Form("")
):
    """
    Main Twilio webhook - Multi-tenant routing.

    MULTI-TENANT FLOW:
    0) Detect which survey based on 'To' parameter (which number received message)
    1) Check for button responses
    2) If new user, start welcome
    3) If collecting demographics, handle it
    4) If in survey, handle text or audio
    5) Otherwise, continue welcome or fallback
    """
    resp = MessagingResponse()
    try:
        # ========================================================================
        # STEP 0: MULTI-TENANT ROUTING - Detect which survey this belongs to
        # ========================================================================
        event_id = get_event_id_from_phone(To)
        collections = get_collections_for_event(event_id)

        logger.info(f"📞 Message from {From} to {To} → Event: {event_id}")
        logger.info(f"📦 Using collections: {collections}")

        clean_phone = From.replace('whatsapp:', '')

        # Use event-specific user collection
        user_ref = db.collection(collections['users']).document(clean_phone)
        user_doc = user_ref.get()

        # DEBUG: Log incoming message details
        logger.info(f"📥 Incoming message - Body: '{Body}' | From: {From} | To: {To}")

        # 1. Check button responses
        if Body.strip() and is_button_response(Body):
            logger.info(f"✅ Detected button response: '{Body}' - Calling handle_button_response()")
            ended = await handle_button_response(From, Body, event_id, collections)  # FIXED: Pass event_id and collections
            if ended:
                # Means user said no => we ended the flow
                logger.info(f"🛑 Button handler returned ended=True, stopping flow")
                return Response(content=str(resp), media_type="application/xml")
            logger.info(f"✅ Button handler completed, ended=False")
            return Response(content=str(resp), media_type="application/xml")
        else:
            logger.info(f"❌ NOT a button response - Falling through to other handlers")

        # 2. If user doc doesn't exist => new user, start welcome at step=0
        if not user_doc.exists:
            logger.info(f"New user {clean_phone}, creating doc and sending welcome")
            user_ref.set({
                'phone': clean_phone,
                'created_at': datetime.utcnow(),
                'has_received_welcome': False,
                'welcome_step': 0,
                'last_interaction': datetime.utcnow(),
                'collecting_demographics': False,
                'demographics_completed': False,
                'current_demographic_field': None,
                'demographics': {
                    'gender': '',
                    'org_affiliation': '',
                    'region_work': ''
                }
            })
            success = await send_welcome_sequence(From, user_ref, event_id)  # QUICK FIX: Pass event_id
            if not success:
                resp.message("Sorry, there was an error. Please try again.")
            return Response(content=str(resp), media_type="application/xml")

        # 3. Existing user
        user_data = user_doc.to_dict()
        logger.info(
            f"User state => step={user_data.get('welcome_step')}, "
            f"collecting_demographics={user_data.get('collecting_demographics')}, "
            f"demographics_done={user_data.get('demographics_completed')}, "
            f"survey_state={user_data.get('survey_state')}"
        )

        # If collecting demographics => always handle that first
        if user_data.get('collecting_demographics'):
            logger.info(f"User in demographic flow, field={user_data.get('current_demographic_field')}")
            response = await handle_demographic_response(From, Body, user_ref, event_id)  # FIXED: Pass event_id
            if response.get('message'):
                resp.message(response['message'])
            return Response(content=str(resp), media_type="application/xml")

        # 4. If user in the survey => handle text or audio
        if user_data.get('survey_state'):
            # Check if audio
            if NumMedia != "0" and "audio" in MediaContentType0.lower():
                # Insert your audio-handling logic here
                current_q = user_data['survey_state'].get('current_question', 0)
                audio_url, transcript_data = await handle_audio_message(MediaUrl0, clean_phone, current_q)
                if transcript_data:
                    original_text = transcript_data["original_text"]
                    english_text  = transcript_data["english_translation"]
                    s_resp = await survey_manager.handle_survey_response(
                        phone_number=From,
                        event_id=event_id,  # QUICK FIX: Use dynamic event_id from webhook routing
                        user_input=original_text,
                        is_audio=True,
                        audio_url=audio_url,
                        english_translation=english_text
                    )
                    # Only send message if not None (survey completion returns None)
                    if s_resp.get('message'):
                        resp.message(s_resp['message'])
                else:
                    resp.message("Audio transcription failed. Please try again.")
                return Response(content=str(resp), media_type="application/xml")
            else:
                # Text input => possibly auto-translate using Claude
                english_translation = Body  # Default: use original text if translation fails
                if Body.strip():
                    try:
                        translation_response = anthropic_client.messages.create(
                            model="claude-sonnet-4-5-20250929",
                            max_tokens=1000,
                            temperature=0.3,
                            system=(
                                "You are a professional translator. "
                                "Detect the language of the user's message and translate it into fluent English. "
                                "If the message is already in English, return it as-is. "
                                "Return *only* the English translation, no extra commentary."
                            ),
                            messages=[
                                {"role": "user", "content": Body}
                            ]
                        )
                        english_translation = translation_response.content[0].text.strip()
                        logger.info(f"Translation successful: '{Body[:50]}...' -> '{english_translation[:50]}...'")
                    except Exception as e:
                        logger.error(f"Translation error: {e} - Using original text as fallback")
                        english_translation = Body  # FIXED: Use original text instead of "Translation failed"

                s_resp = await survey_manager.handle_survey_response(
                    phone_number=From,
                    event_id=event_id,  # QUICK FIX: Use dynamic event_id from webhook routing
                    user_input=Body,
                    is_audio=False,
                    english_translation=english_translation
                )
                # Only send message if not None (survey completion returns None)
                if s_resp.get('message'):
                    resp.message(s_resp['message'])
            return Response(content=str(resp), media_type="application/xml")

        # 5. If user is not in demographics or survey, we might still be in welcome
        welcome_step = user_data.get('welcome_step')
        if welcome_step != "completed":
            # Possibly they typed something in response to a text step
            # We'll just call send_welcome_sequence again
            logger.info(f"Continuing welcome sequence for step={welcome_step} after user typed: {Body}")
            # If user typed "ok" after a text message, you can auto-advance step here if you want
            if Body.strip().lower() in ["ok","okay"] and isinstance(welcome_step, int):
                user_ref.update({"welcome_step": welcome_step + 1})
            await send_welcome_sequence(From, user_ref)
            return Response(content=str(resp), media_type="application/xml")

        # 6. If we get here, user is done with welcome and not in survey
        # Possibly we start the survey if demographics are done
        # Removed old logic that started survey based on demographics here

        # Else fallback
        resp.message("I'm not sure what to do next. Type 'restart' if you'd like to start over.")
        return Response(content=str(resp), media_type="application/xml")

    except Exception as exc:
        logger.error(f"Error in handle_message: {exc}")
        resp.message("Sorry, something went wrong.")
        return Response(content=str(resp), media_type="application/xml")

@retry_with_backoff(retries=3, exceptions_to_check=(TwilioRestException,))
async def send_welcome_sequence(phone_number: str, user_ref, event_id: str = "syria_survey_2025"):
    """Deliver welcome_sequence messages; stop at step 4 for demographics.

    Args:
        phone_number: User's phone number
        user_ref: Firestore user document reference
        event_id: Survey event ID (QUICK FIX: uses closure from webhook if not provided)
    """
    try:
        event_doc = db.collection('events').document(event_id).get() # QUICK FIX: Use event_id parameter
        if not event_doc.exists: # Check existence
            logger.error(f"Event {event_id} not found in send_welcome_sequence.")
            return False
        event = event_doc.to_dict() # Convert to dict
        seq   = sorted(event.get('welcome_sequence', []), key=lambda m: m.get('order', 0))

        state_doc = user_ref.get() # Fetch doc
        if not state_doc.exists: # Check existence
             logger.error(f"User {phone_number} not found in send_welcome_sequence.")
             return False
        state = state_doc.to_dict() # Convert to dict
        step  = state.get('welcome_step', 0)

        # Safety check: if step is not an int, maybe something went wrong
        if not isinstance(step, int):
            logger.warning(f"Welcome step for {phone_number} is not an integer ({step}). Setting to 'completed'.")
            user_ref.update({'welcome_step': 'completed', 'last_interaction': datetime.utcnow()})
            return True # Avoid infinite loops

        # Finished?
        if step >= len(seq):
            logger.info(f"Welcome sequence finished for {phone_number} at step {step}.")
            user_ref.update({'welcome_step': 'completed',
                             'has_received_welcome': True,
                             'last_interaction': datetime.utcnow()})
            # Decide if survey should start here or after demographics are confirmed complete
            # For now, just mark welcome complete. Survey start handled elsewhere.
            return True

        # Skip if collecting demographics
        if state.get('collecting_demographics'):
             logger.info(f"Skipping welcome step {step} for {phone_number} - collecting demographics.")
             return True # Don't send welcome messages during demo collection

        # If step 4 and demographics not done → send 'Begin demographics?' template
        if step == 4 and not state.get('demographics_completed'):
            logger.info(f"Reached step 4 for {phone_number}, sending 'Begin demographics?' prompt.")
            if step < len(seq): # Ensure step index is valid
                msg = seq[step] # Use step directly since it's 4
            else:
                logger.error(f"Welcome step {step} out of bounds (len={len(seq)}). Cannot send demo prompt.")
                return False

            if msg.get('type') == 'interactive' and msg.get('content_sid'):
                await send_interactive_message(phone_number, msg['content_sid'], user_ref)
                # DO NOT advance step here - wait for button response
                return True
            else: # fallback text (should not happen if configured correctly)
                logger.warning(f"Welcome message at step {step} is not interactive or missing SID. Sending fallback text.")
                twilio_client.messages.create(
                    body=msg.get('content', "Would you like to answer a few short questions first? (Yes/No)"), # Provide default fallback
                    from_=f"whatsapp:{twilio_number}",
                    to=phone_number
                )
                # Still don't advance step automatically for fallback text here
                return True

        # Normal delivery (Steps 0, 1, 2, 3, or >=5 if demo complete)
        # Ensure step index is valid
        if step >= len(seq):
             logger.error(f"Welcome step {step} out of bounds (len={len(seq)}) after demo check. Should have been caught earlier.")
             return False
        msg = seq[step]

        # Skip if already sent
        if msg.get('type') == 'interactive' and state.get('last_template_sent') == msg.get('content_sid'):
            logger.info(f"Skipping already sent interactive message at step {step} for {phone_number}.")
            return True

        if msg.get('type') == 'interactive':
            logger.info(f"Sending interactive welcome message at step {step} ({msg.get('content_sid')}) to {phone_number}.")
            await send_interactive_message(phone_number, msg['content_sid'], user_ref)
            # DO NOT advance step here - wait for button response
            return True
        else: # Text message
            logger.info(f"Sending text welcome message at step {step} to {phone_number}.")
            twilio_client.messages.create(
                body=msg.get('content', ''),
                from_=f"whatsapp:{twilio_number}",
                to=phone_number
            )
            user_ref.update({'welcome_step': step + 1,
                             'last_interaction': datetime.utcnow()})
            await asyncio.sleep(1.2) # Pause slightly before sending next
            return await send_welcome_sequence(phone_number, user_ref) # Recurse for next step

    except Exception as e:
        logger.error(f"send_welcome_sequence error for {phone_number}: {e}")
        return False

@retry_with_backoff(retries=3, exceptions_to_check=(TwilioRestException,))
async def start_demographic_collection(phone_number: str, user_ref, event_id: str = "syria_survey_2025"):
    """Kick off (or resume) the 3‑step demographic flow.

    Args:
        phone_number: User's phone number
        user_ref: Firestore user document reference
        event_id: Survey event ID (QUICK FIX: from webhook context)
    """
    try:
        user_state_doc = user_ref.get() # Fetch doc first
        if not user_state_doc.exists:
             logger.error(f"User {phone_number} not found in start_demographic_collection.")
             return False
        user_data = user_state_doc.to_dict() # Convert to dict

        # If demographics are finished, nothing to do
        if user_data.get('demographics_completed'):
            logger.info(f"Demographics already completed for {phone_number}.")
            return True

        # --------------------------------------------------------
        # Load event‑level templates
        # --------------------------------------------------------
        event_doc = db.collection('events').document(event_id).get()  # FIXED: Use event_id parameter
        if not event_doc.exists:
            logger.error("Event document not found for demographics start.")
            return False
        event = event_doc.to_dict() # Convert after checking existence

        demo_flow = event.get('demographic_flow', {})
        if not demo_flow:
            logger.error("No demographic_flow found in event data.")
            return False

        # --------------------------------------------------------
        # Decide which field to ask right now
        # --------------------------------------------------------
        # If already collecting, use the current field, otherwise default to gender
        field = user_data.get('current_demographic_field')
        if not field:
             field = "gender" # Default to start
             # If not already collecting, set the flags now
             if not user_data.get('collecting_demographics'):
                  logger.info(f"Starting demographics for {phone_number}, setting field to gender.")
                  user_ref.update({
                      "collecting_demographics": True,
                      "current_demographic_field": field,
                      "last_interaction": datetime.utcnow()
                  })
             else:
                  # Edge case: collecting=True but field is missing? Log and set.
                  logger.warning(f"User {phone_number} collecting demographics but field missing. Setting to {field}.")
                  user_ref.update({
                     "current_demographic_field": field,
                     "last_interaction": datetime.utcnow()
                  })
        else:
             logger.info(f"Resuming demographics for {phone_number} at field '{field}'.")


        tpl = demo_flow.get(field, {})
        if tpl.get('type') == 'interactive' and tpl.get('content_sid'):
             logger.info(f"Sending demographic question '{field}' template {tpl['content_sid']} to {phone_number}")
             # Use await here as send_interactive_message is async
             return await send_interactive_message(phone_number, tpl['content_sid'], user_ref)

        # Text fallback
        if tpl.get('content'):
            logger.warning(f"Template for field '{field}' missing SID. Sending text fallback to {phone_number}.")
            twilio_client.messages.create(
                body=tpl['content'],
                from_=f"whatsapp:{twilio_number}",
                to=phone_number
            )
            return True

        logger.error(f"Template for field '{field}' missing content_sid and content.")
        return False

    except Exception as e:
        logger.error(f"start_demographic_collection error for {phone_number}: {e}")
        return False

@retry_with_backoff(retries=3,
    exceptions_to_check=(TwilioRestException, OpenAIError,
                         firebase_exceptions.FirebaseError,
                         requests.exceptions.RequestException))
async def handle_demographic_response(
        phone_number: str,
        message: str,
        user_ref,
        event_id: str = "syria_survey_2025"):
    """
    Stores the answer for the current demographic field.
    When the 3‑step flow is finished, thanks the user and
    immediately starts the main survey.

    Args:
        phone_number: User's phone number
        message: User's response text
        user_ref: Firestore user document reference
        event_id: Survey event ID (QUICK FIX: from webhook context)
    """
    try:
        # ------- fetch event‑level demographic flow -------
        event_doc = db.collection('events').document(event_id).get()  # FIXED: Use event_id parameter
        # Added existence check
        if not event_doc.exists:
            logger.error(f"Event {event_id} not found in handle_demographic_response.")  # FIXED: Use event_id parameter
            return {'message': "Configuration error (event) – please try again later."}
        event_data = event_doc.to_dict()
        demo  = event_data.get('demographic_flow', {})
        # Added check for demo itself
        if not demo:
             logger.error(f"demographic_flow missing in event document {event_id}.")  # FIXED: Use event_id parameter
             return {'message': "Configuration error (flow) – please try again later."}


        # ------- current user state -------
        user_doc    = user_ref.get()
        # Added existence check
        if not user_doc.exists:
            logger.error(f"User {phone_number} not found in handle_demographic_response.")
            return {'message': "Sorry, we couldn't find your data. Please start over."}
        user_data   = user_doc.to_dict()
        field       = user_data.get('current_demographic_field')
        demographics = user_data.get('demographics', {})

        logger.info(f"[DEMOS] {phone_number} field={field} answer='{message}'")

        # ---------- store answer & decide next ----------
        # Initialize next_field and next_tpl for clarity
        next_field = None
        next_tpl = {}

        if field == 'gender':
            logger.info(f"Storing gender response for {phone_number}: {message}")
            demographics['gender'] = message
            next_field = 'org_affiliation' # Set next field
            user_ref.update({
                'demographics'            : demographics,
                'current_demographic_field': next_field, # Update field in DB
                'last_interaction'        : datetime.utcnow(),
                 # Ensure collecting is still True
                'collecting_demographics'  : True
            })
            next_tpl = demo.get(next_field, {}) # Get template for next step

        elif field == 'org_affiliation':
            logger.info(f"Storing org_affiliation response for {phone_number}: {message}")
            demographics['org_affiliation'] = message
            next_field = 'region_work' # Set next field
            user_ref.update({
                'demographics'            : demographics,
                'current_demographic_field': next_field, # Update field in DB
                'last_interaction'        : datetime.utcnow(),
                 # Ensure collecting is still True
                'collecting_demographics'  : True
            })
            next_tpl = demo.get(next_field, {}) # Get template for next step

        elif field == 'region_work':
            logger.info(
                f"Storing region_work response for {phone_number}: {message}. "
                f"Demographics complete."
            )
            demographics['region_work'] = message

            # ----- persist user state -----
            update_payload = {
                'demographics'             : demographics,
                'collecting_demographics'  : False,
                'current_demographic_field': None,
                'demographics_completed'   : True,
                'welcome_step'             : 5,          # resume *after* the last welcome msg
                'last_interaction'         : datetime.utcnow()
            }
            user_ref.update(update_payload)
            logger.info(f"Updated user {phone_number} state: {update_payload}")


            # NEW ► persist a synthetic survey_responses doc so the dashboard shows the row
            try: # Add try/except for robustness
                 db.collection("survey_responses").add({
                     "event_id"        : event_id,  # FIXED: Use event_id parameter
                     "phone_number"    : phone_number.replace('whatsapp:', ''), # Use clean phone number
                     "question_number" : -1, # Use -1 or similar to indicate placeholder
                     "question_text"   : "Demographics Complete", # Clearer placeholder text
                     "response"        : "", # Explicitly empty response
                     "english_translation": "", # Explicitly empty translation
                     "is_audio"        : False,
                     "audio_url"       : "",
                     "demographics"    : demographics, # Store collected demographics
                     "timestamp"       : firestore.SERVER_TIMESTAMP, # Use server timestamp
                 })
                 logger.info(f"Created placeholder survey_responses doc for {phone_number}")
            except Exception as e:
                 logger.error(f"Failed to create placeholder survey_responses doc for {phone_number}: {e}")
                 # Continue anyway, main flow should proceed


            # ----- 1️⃣ start the actual survey immediately -----
            logger.info(f"[SURVEY] About to start survey for {phone_number}, event_id={event_id}")

            # ① Send event-specific transition message (from Firestore)
            # Fetch event data to get the transition message
            event_doc_for_transition = db.collection('events').document(event_id).get()
            transition_message = None
            if event_doc_for_transition.exists:
                event_data_for_transition = event_doc_for_transition.to_dict()
                transition_message = event_data_for_transition.get('transition_message')

            # If transition message exists in event config, send it
            if transition_message:
                twilio_client.messages.create(
                    body=transition_message,
                    from_=f"whatsapp:{twilio_number}",
                    to=phone_number
                )
                logger.info(f"[SURVEY] Sent event-specific transition message to {phone_number}")
                # Short pause for better UX
                await asyncio.sleep(1.5)
            else:
                logger.warning(f"[SURVEY] No transition_message found in event {event_id}, skipping")

            # ② fetch & send the FIRST survey question
            try:
                survey_resp = await survey_manager.start_survey(
                    phone_number,
                    event_id  # FIXED: Use event_id parameter
                )
                logger.info(f"[SURVEY] survey_manager.start_survey returned: {survey_resp}")

                # Check if survey_resp is not None and has 'message'
                if survey_resp and survey_resp.get('message'):
                    first_q = survey_resp['message']
                    logger.info(f"[SURVEY] Sending first question: {first_q[:50]}...")

                    twilio_client.messages.create(
                        body=first_q,
                        from_=f"whatsapp:{twilio_number}",
                        to=phone_number
                    )
                    logger.info(f"[SURVEY] Successfully started for {phone_number}")
                    return {'message': None}   # we already pushed the first question
                else:
                    logger.error(f"[SURVEY] No message in survey_resp: {survey_resp}")
                    return {'message': "عذراً، حدث خطأ في بدء الاستبيان. يرجى المحاولة مرة أخرى."}  # "Sorry, error starting survey"

            except Exception as survey_error:
                logger.error(f"[SURVEY] Error starting survey for {phone_number}: {survey_error}", exc_info=True)
                return {'message': "عذراً، حدث خطأ في بدء الاستبيان. يرجى المحاولة مرة أخرى."}  # "Sorry, error starting survey"
        else:
             # unexpected state handling remains unchanged
             logger.warning(f"Unexpected field '{field}' for {phone_number}")
             # Attempt recovery if somehow already completed
             if user_data.get('demographics_completed'):
                  logger.info(f"Demographics already marked complete for {phone_number}, attempting survey start.")
                  # Try starting survey as a fallback
                  survey_resp = await survey_manager.start_survey(phone_number, event_id)  # FIXED: Use event_id parameter
                  if survey_resp and survey_resp.get('message'):
                       thank_you = ("Looks like you already finished the background questions. "
                                    "Starting the main survey now. 👇\n")
                       twilio_client.messages.create(
                            body=thank_you + survey_resp['message'],
                            from_=f"whatsapp:{twilio_number}",
                            to=phone_number
                       )
                       return {'message': None}
                  else:
                       logger.error(f"Fallback survey start failed for {phone_number} after unexpected field.")
                       return {'message': "Sorry, there was an issue starting the survey."}

             return {'message': "Sorry, something went wrong – please try again."}


        # ---------- send next demographic question ----------
        # This block now correctly executes after gender or org_affiliation updates
        if next_field is not None: # Check if we determined a next step
             # Now next_tpl should be correctly populated from the elif block above
             if next_tpl.get('type') == 'interactive' and next_tpl.get('content_sid'):
                  logger.info(f"Sending next demo question ({next_field}) template {next_tpl['content_sid']} to {phone_number}.")
                  await send_interactive_message(
                      phone_number, next_tpl['content_sid'], user_ref)
                  return {'message': None}
             elif next_tpl.get('content'):
                  # Send text fallback
                  logger.warning(f"Template for {next_field} missing SID. Sending text fallback to {phone_number}.")
                  return {'message': next_tpl['content']}
             else:
                  # Error: next template misconfigured
                  logger.error(f"Template for next field '{next_field}' missing content_sid and content.")
                  return {'message': "Sorry, the next question isn't configured correctly."}
        else:
             # This should only be reached if field was region_work, which already returned. Log if reached.
             logger.error(f"Reached end of handle_demographic_response unexpectedly for field {field}.")
             return {'message': "An unexpected error occurred in the flow."}


    except Exception as e:
        logger.error(f"handle_demographic_response error for {phone_number}: {e}")
        # Consider logging traceback for more detail: logger.exception("...")
        return {'message': "Sorry, an error occurred. Please try again."}

@app.get("/export-survey-data")
async def export_survey_data(event_id: str = Query(..., description="Event ID (e.g., syria_survey_2025)")):
    """
    Export survey data as CSV - event_id REQUIRED.
    Usage: /export-survey-data?event_id=syria_survey_2025
    """
    try:
        response = await data_export_service.export_to_csv(event_id=event_id)
        return response

    except Exception as e:
        logger.error(f"Error exporting survey data for event {event_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/list-survey-data", response_class=HTMLResponse)
async def list_survey_data(event_id: str = Query(..., description="Event ID (e.g., syria_survey_2025)")):
    """
    Renders survey data in HTML with audio playback - event_id REQUIRED.
    Usage: /list-survey-data?event_id=syria_survey_2025
    """
    try:
        html_response = await data_export_service.render_html(event_id=event_id)
        return html_response
    except Exception as e:
        logger.error(f"Error rendering HTML for event {event_id}: {e}", exc_info=True)
        return HTMLResponse(
            f"<html><body><h1>Error</h1><p>{str(e)}</p></body></html>",
            status_code=500
        )

@app.delete("/delete-user-data/{phone_number}")
async def delete_user_data(phone_number: str, background_tasks: BackgroundTasks):
    """
    Delete user data across 'users', 'survey_responses', 'audio_files' 
    and optionally the .ogg files in Firebase Storage.
    """
    try:
        # 1) Delete user doc
        user_ref = db.collection('users').document(phone_number)
        if user_ref.get().exists:
            user_ref.delete()
            logger.info(f"Deleted user document for {phone_number}")
        else:
            logger.info(f"No user doc found for {phone_number}")
            return {"status": "ok", "message": "No user document to delete."}

        # 2) Delete survey_responses
        resp_ref = db.collection('survey_responses').where('phone_number','==',phone_number)
        deleted_responses = 0
        for doc in resp_ref.stream():
            doc.reference.delete()
            deleted_responses += 1
        logger.info(f"Deleted {deleted_responses} survey responses for {phone_number}")

        # 3) Delete audio_files
        audio_ref = db.collection('audio_files').where('phone_number','==',phone_number)
        audio_docs = list(audio_ref.stream())
        storage_paths = []
        for doc in audio_docs:
            d = doc.to_dict()
            doc.reference.delete()
            if 'firebase_path' in d:
                storage_paths.append(d['firebase_path'])

        logger.info(f"Deleted {len(audio_docs)} audio metadata records for {phone_number}")

        # 4) Optionally remove .ogg files from bucket
        for path in storage_paths:
            background_tasks.add_task(delete_from_bucket, path)
            logger.info(f"Scheduled deletion of {path} from bucket")

        return {
            "status": "ok",
            "message": f"Deleted all data for {phone_number}",
            "details": {
                "survey_responses_deleted": deleted_responses,
                "audio_metadata_deleted": len(audio_docs),
                "storage_files_scheduled_for_deletion": len(storage_paths)
            }
        }

    except Exception as e:
        logger.error(f"Error deleting user data: {phone_number} => {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def delete_from_bucket(path: str):
    """Background task to remove the file from Firebase Storage."""
    try:
        blob = bucket.blob(path)
        if blob.exists():
            blob.delete()
            logger.info(f"Deleted blob from bucket: {path}")
        else:
            logger.warning(f"Blob not found: {path}")
    except Exception as e:
        logger.error(f"Error deleting blob {path}: {e}")

# Add this at the end of the file to make the app work with Heroku
if __name__ == "__main__":
    import uvicorn
    import os
    
    # Get the port from the environment variable (Heroku sets this)
    port = int(os.environ.get("PORT", 8000))
    
    # Run the app with the host set to 0.0.0.0 to bind to all interfaces
    # and the port set to the one provided by Heroku
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, log_level="info")