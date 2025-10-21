# 💻 CODE STRUCTURE GUIDE
**Complete Walkthrough of the Codebase**

**Last Updated:** October 20, 2025
**Reference Implementation:** `syria-survey/` (v46)

---

## 📂 **CODEBASE STRUCTURE**

```
syria-survey/  (or armenia-survey/ or guinea-bissau-survey/)
│
├── app/
│   ├── __init__.py
│   └── main.py                    ← Main application (webhook handler)
│
├── core/
│   ├── __init__.py
│   ├── config.py                  ← Configuration, phone routing
│   └── error_handling.py          ← Error handling utilities
│
├── services/
│   ├── __init__.py
│   ├── survey_manager.py          ← Survey question flow logic
│   └── data_export_service.py     ← HTML/CSV generation
│
├── yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json  ← Firebase credentials
├── requirements.txt                ← Python dependencies
├── Procfile                        ← Heroku startup command
├── runtime.txt                     ← Python version
├── .gitignore                      ← Files to exclude from git
├── README.md                       ← Survey-specific info
└── TECHNICAL_DEBT_WARNING.md       ← Code approach notes
```

---

## 🔧 **KEY FILES EXPLAINED**

### **1. app/main.py** (Main Application Logic)

**Location:** `syria-survey/app/main.py`
**Lines:** ~1150 lines
**Purpose:** FastAPI application, webhook handler, main survey flow

**Key Functions:**

#### **`is_button_response(user_input: str) -> bool`** (Line 121)
- Detects if incoming message is a button click
- Handles Arabic (exact match) and English (case-insensitive)
- Returns True if button, False if regular text

**Code:**
```python
def is_button_response(user_input: str) -> bool:
    text = user_input.strip()

    # Known button texts
    universal_yes = ["yes", "yes please", "نعم", "نعم، من فضلك", "نعم، من فضلك."]
    universal_no = ["no", "no thank you", "لا", "لا، شكراً", "لا، شكراً."]
    gender_btns = ["Female", "Male", "Prefer not to say"]
    org_btns = ["Member State", "United Nations", ...]
    region_btns = ["Europe", "Africa", "Americas", ...]

    # Check if button text matches
    # ... (see code for details)
```

**For Armenia:** Remove Arabic entries, keep English only
**For Guinea-Bissau:** Add Portuguese button texts

#### **`handle_message(...)`** (Line 512)
- **Main webhook endpoint:** POST /message
- Receives all WhatsApp messages from Twilio
- Routes to correct handler based on user state

**Flow:**
```python
1. Get event_id from phone number (To parameter)
2. Get event-specific collections
3. Check if button response → handle_button_response()
4. Check if new user → send welcome sequence
5. Check if collecting demographics → handle_demographic_response()
6. Check if in survey → handle_survey_response()
7. Otherwise → continue welcome or fallback
```

**Critical Parameters:**
- `From`: User's phone (whatsapp:+491742055327)
- `To`: Which number received message (whatsapp:+358454903164)
- `Body`: Text content
- `NumMedia`: Number of media files
- `MediaUrl0`: URL of audio file (if voice message)

#### **`send_welcome_sequence(...)`** (Line 679)
- Sends welcome messages from Firestore
- Stops at step 4 (consent button)
- Waits for button response before continuing

**For Armenia:** Same logic (welcome → consent → directly to survey)

#### **`handle_button_response(...)`** (Line 217)
- Processes button clicks
- Matches last_template_sent to determine context
- Routes to demographics or continues welcome

**Template Matching:**
```python
demographics_start_templates = [
    "HXac00077a606167d6cf69a6f973b311b9",  # Syria consent
]

if last_template in demographics_start_templates:
    if button == "Yes":
        # Start demographics
    elif button == "No":
        # Send farewell
```

**For Armenia:** Skip demographics, go directly to survey

#### **`start_demographic_collection(...)`** (Line 780)
- Kicks off demographic question flow
- Loads templates from Firestore event document
- Sends first demographic question (gender)

**For Armenia:** This function should not be called (0 demographics)

#### **`handle_demographic_response(...)`** (Line 867)
- Stores demographic answers
- Progresses through: gender → org → region
- After last demographic: sends transition message + starts survey

**For Armenia:** This function should not be called
**For Guinea-Bissau:** Expand to handle 10 fields instead of 3

#### **`handle_audio_message(...)`** (Line 339)
- Downloads audio from Twilio
- Uploads to Firebase Storage
- Transcribes with Whisper (original language)
- Translates with Whisper (to English)
- Returns audio_url + {original_text, english_translation}

**Same for all 3 surveys** (no changes needed)

---

### **2. core/config.py** (Configuration)

**Location:** `syria-survey/core/config.py`
**Lines:** ~147 lines
**Purpose:** Environment variables, Firebase/Twilio initialization, phone routing

**Key Components:**

#### **Environment Variables** (Lines 16-21)
```python
OPENAI_API_KEY = config("OPENAI_API_KEY", default=None)
ANTHROPIC_API_KEY = config("ANTHROPIC_API_KEY")
TWILIO_ACCOUNT_SID = config("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = config("TWILIO_AUTH_TOKEN")
TWILIO_NUMBER = config("TWILIO_NUMBER")
TWILIO_MESSAGING_SERVICE_SID = config("TWILIO_MESSAGING_SERVICE_SID")
```

#### **Firebase Initialization** (Lines 38-45)
```python
cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
firebase_admin.initialize_app(cred, {
    'storageBucket': FIREBASE_STORAGE_BUCKET
})

db = firestore.client()
bucket = storage.bucket()
```

#### **AI Client Initialization** (Lines 51-61)
```python
openai_client = openai.Client(api_key=OPENAI_API_KEY)
anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
twilio_client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
```

#### **Phone Routing** (Lines 72-93)
```python
PHONE_TO_EVENT_MAP = {
    "whatsapp:+358454903164": "syria_survey_2025",
    "whatsapp:+358454901787": "armenia_survey_2025",
}

EVENT_TO_COLLECTIONS_MAP = {
    "syria_survey_2025": {
        "users": "syria_users",
        "responses": "syria_responses"
    },
    "armenia_survey_2025": {
        "users": "armenia_users",
        "responses": "armenia_responses"
    },
}

def get_event_id_from_phone(phone_number: str) -> str:
    event_id = PHONE_TO_EVENT_MAP.get(phone_number, "syria_survey_2025")
    return event_id

def get_collections_for_event(event_id: str) -> dict:
    collections = EVENT_TO_COLLECTIONS_MAP.get(event_id, ...)
    return collections
```

**For New Survey:**
1. Add phone number to `PHONE_TO_EVENT_MAP`
2. Add event to `EVENT_TO_COLLECTIONS_MAP`
3. That's it! Routing is automatic.

---

### **3. services/survey_manager.py** (Survey Logic)

**Location:** `syria-survey/services/survey_manager.py`
**Lines:** ~205 lines
**Purpose:** Manages survey question flow, stores responses

**Key Methods:**

#### **`load_questions(event_id)`** (Line 15)
- Loads questions from Firestore: `surveys/{event_id}`
- Stores in `self.questions` and `self.question_texts`

#### **`start_survey(phone_number, event_id)`** (Line 27)
- Initializes survey_state in user document
- Returns first question
- Sets current_question = 0

#### **`handle_survey_response(...)`** (Line 61)
- Stores user's answer
- Increments question number
- If last question → marks complete, returns completion_message
- Otherwise → returns next question

#### **`store_survey_response(...)`** (Line 152)
- Writes response to BOTH locations:
  - `{survey}_responses/` collection (individual document)
  - `{survey}_users/{phone}/survey_state/responses[]` (embedded array)

**For Armenia:** Change question count: 6 → 5
**For Guinea-Bissau:** Change question count: 6 → 8

---

### **4. services/data_export_service.py** (Data Export)

**Location:** `syria-survey/services/data_export_service.py`
**Lines:** ~240 lines
**Purpose:** HTML viewing page, CSV export

**Key Methods:**

#### **`get_event_users_with_responses(event_id)`** (Line 44)
- Fetches all users from `{survey}_users` collection
- Returns list of user documents with embedded responses

#### **`aggregate_survey_data(event_id)`** (Line 134)
- Combines demographics + responses
- Flattens into rows for export
- Each user = 1 row with all data

#### **`export_to_csv(event_id)`** (Line 204)
- Generates CSV file
- Columns: phone, demographics, q1_question, q1_response, q1_translation, ...
- Returns as downloadable file

#### **`render_html(event_id)`** (Line 239)
- Creates beautiful HTML page
- Card-based layout (one card per user)
- Audio playback controls for voice messages
- RTL support for Arabic text
- CSV download button

**Same for all 3 surveys** (no customization needed)

---

## 🔀 **MESSAGE FLOW DIAGRAMS**

### **Welcome Sequence Flow:**

```
User sends "Hello"
    ↓
is_button_response("Hello") → False
    ↓
Check user_doc.exists → False (new user)
    ↓
Create user document:
  • welcome_step: 0
  • collecting_demographics: false
  • demographics_completed: false
    ↓
send_welcome_sequence(phone, user_ref, event_id)
    ↓
Load event from Firestore: events/syria_survey_2025
    ↓
Send message at step 0 (text message)
Update welcome_step: 1
    ↓
Wait 1.2 seconds
    ↓
Recursively call send_welcome_sequence (step 1)
    ↓
... (repeat for steps 1, 2, 3)
    ↓
Reach step 4 → Send interactive template (consent button)
    ↓
STOP - Wait for user to click button
```

### **Demographic Flow:**

```
User clicks "نعم، من فضلك." (Yes button)
    ↓
is_button_response() → True
    ↓
handle_button_response(phone, button_text, event_id, collections)
    ↓
Check last_template_sent → Matches consent template
    ↓
Update user:
  • collecting_demographics: true
  • current_demographic_field: "gender"
  • welcome_step: 4
    ↓
start_demographic_collection(phone, user_ref, event_id)
    ↓
Load demographic_flow from Firestore
    ↓
Send gender question (interactive template)
    ↓
User clicks gender button (e.g., "ذكر")
    ↓
handle_button_response() → Routes to handle_demographic_response()
    ↓
Store: demographics.gender = "ذكر"
Update: current_demographic_field = "org_affiliation"
    ↓
Send organization question
    ↓
... (repeat for all 3 demographics)
    ↓
After region_work answered:
  • Set demographics_completed = true
  • Set collecting_demographics = false
  • Send transition message
  • Wait 1.5 seconds
  • Call survey_manager.start_survey()
  • Send first survey question
```

### **Survey Flow:**

```
First survey question sent
    ↓
User responds (text or voice)
    ↓
If voice:
  • Download audio
  • Upload to Firebase Storage
  • Transcribe with Whisper
  • Translate with Whisper
    ↓
If text:
  • Translate with Claude
  • Fallback to original if fails
    ↓
survey_manager.handle_survey_response(phone, event_id, user_input, ...)
    ↓
Load questions from surveys/{event_id}
    ↓
Store response:
  • In {survey}_responses/ collection
  • In {survey}_users/{phone}/survey_state/responses[] array
    ↓
Increment current_question
    ↓
If current_question >= total_questions - 1:
  • Mark survey as completed
  • Load completion_message from surveys/{event_id}
  • Return completion_message
    ↓
Else:
  • Return next question text
    ↓
Send response to user via Twilio
```

---

## 🧩 **KEY CODE SECTIONS**

### **Button Detection (main.py:121-183)**

**Purpose:** Identify if incoming message is a button click

**Logic:**
```python
# 1. Strip whitespace
text = user_input.strip()

# 2. Define known buttons
universal_yes = ["yes", "yes please", "نعم", "نعم، من فضلك", "نعم، من فضلك."]
universal_no = ["no", "no thank you", "لا", "لا، شكراً", "لا، شكراً."]
gender_btns = ["Female", "Male", "Prefer not to say"]
# ... etc

# 3. Check if Latin or Arabic
is_latin = any('a' <= ch.lower() <= 'z' for ch in text)

# 4. Match accordingly
if is_latin:
    # Case-insensitive match
    return text.lower() in {b.lower() for b in known_buttons if has_latin(b)}
else:
    # Exact match (case-sensitive for Arabic punctuation)
    return text in {b for b in known_buttons if not has_latin(b)}
```

**Debug Logging:**
```python
logger.info(f"🔍 Button detection - Input: '{text}' | Bytes: {text.encode('utf-8')}")
logger.info(f"🔍 Button detection - Arabic match result: {matched}")
```

**For New Survey:**
- Add language-specific button texts to the lists
- Test with UTF-8 byte logging to verify exact matches

### **Phone Routing (config.py:95-127)**

**Purpose:** Map incoming phone number to event_id

**Code:**
```python
def get_event_id_from_phone(phone_number: str) -> str:
    """
    Detect which survey based on 'To' parameter.

    Args:
        phone_number: Format "whatsapp:+358454903164"

    Returns:
        Event ID: "syria_survey_2025"
    """
    event_id = PHONE_TO_EVENT_MAP.get(phone_number, "syria_survey_2025")
    logger.info(f"Phone {phone_number} mapped to event: {event_id}")
    return event_id
```

**Used in:** `handle_message()` at line 537:
```python
event_id = get_event_id_from_phone(To)
collections = get_collections_for_event(event_id)
```

**Critical:** This is how multi-tenancy works. Each app will have its own phone mapping.

### **Audio Processing (main.py:339-395)**

**Purpose:** Handle voice messages

**Flow:**
```python
async def handle_audio_message(audio_url, phone_number, question_number):
    # 1. Download from Twilio
    r = requests.get(audio_url, auth=HTTPBasicAuth(twilio_account_sid, twilio_auth_token))

    # 2. Upload to Firebase Storage
    filename = f"Voice Message Storage/{phone_number}/{timestamp}.ogg"
    blob = bucket.blob(filename)
    blob.upload_from_string(r.content, content_type="audio/ogg")
    firebase_audio_url = blob.generate_signed_url(expiration=timedelta(days=6))

    # 3. Save to temp file
    with open("temp_audio.ogg", "wb") as f:
        f.write(r.content)

    # 4. Transcribe (original language)
    with open("temp_audio.ogg", "rb") as audio_file:
        transcript = openai_client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            response_format="json"
        )
    original_text = transcript.text

    # 5. Translate to English
    with open("temp_audio.ogg", "rb") as audio_file2:
        translation = openai_client.audio.translations.create(
            model="whisper-1",
            file=audio_file2,
            response_format="text"
        )
    english_text = translation.strip()

    # 6. Return results
    return firebase_audio_url, {
        'original_text': original_text,
        'english_translation': english_text
    }
```

**Same for all 3 surveys** (no changes needed)

### **Text Translation (main.py:654-674)**

**Purpose:** Translate text messages to English

**Code:**
```python
english_translation = Body  # Default fallback

if Body.strip():
    try:
        translation_response = anthropic_client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1000,
            temperature=0.3,
            system=(
                "You are a professional translator. "
                "Detect the language and translate to English. "
                "If already English, return as-is. "
                "Return *only* the translation."
            ),
            messages=[{"role": "user", "content": Body}]
        )
        english_translation = translation_response.content[0].text.strip()
    except Exception as e:
        logger.error(f"Translation error: {e}")
        english_translation = Body  # Fallback to original
```

**Critical:** Fallback to original text prevents "Translation failed" errors

**Same for all 3 surveys** (no changes needed)

---

## 🎯 **CODE CUSTOMIZATION REQUIREMENTS**

### **For Armenia Survey:**

**Changes Needed:**

1. **app/main.py (Line 724-744):**
   - Skip demographic step if `demographic_flow` is empty
   ```python
   if step == 4:
       demo_flow = event.get('demographic_flow', {})
       if demo_flow and not state.get('demographics_completed'):
           # Send demographics (Syria, Guinea-Bissau)
       else:
           # Skip demographics (Armenia)
           user_ref.update({'welcome_step': 5, 'demographics_completed': True})
           # Send transition message + start survey
   ```

2. **app/main.py (Line 121-183):**
   - Remove Arabic button texts, keep English only
   ```python
   universal_yes = ["yes", "yes please", "yes, please"]
   universal_no = ["no", "no thank you", "no, thank you"]
   # Remove Arabic entries
   ```

3. **services/survey_manager.py:**
   - No changes needed (question count is dynamic)

**Estimated Time:** 1-2 hours

### **For Guinea-Bissau Survey:**

**Changes Needed:**

1. **app/main.py:**
   - Expand demographic fields: 3 → 10
   - Add new fields: age, education, religion, role, organization, experience, networks
   - Handle text input for "organization" field (not a button)

2. **app/main.py (Line 121-183):**
   - Add Portuguese button texts
   ```python
   universal_yes += ["sim", "sim por favor"]
   universal_no += ["não", "não obrigado"]
   ```

3. **handle_demographic_response():**
   - Expand to handle 10 fields instead of 3
   - Add logic for text input (organization)

**Estimated Time:** 2-3 hours

---

## 📦 **DEPENDENCIES (requirements.txt)**

```
fastapi==0.115.0
uvicorn==0.32.0
python-decouple==3.8
firebase-admin==6.6.0
twilio>=9.3.0
openai==1.54.4
anthropic==0.39.0
requests==2.32.3
python-multipart==0.0.12
pydantic==2.9.2
python-dotenv==1.0.1
httpx==0.27.2
pydub==0.25.1
pandas==2.2.3
```

**Same for all 3 surveys** (no changes needed)

---

## 🚀 **DEPLOYMENT CONFIGURATION**

### **Procfile:**
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### **runtime.txt:**
```
python-3.12.0
```

**Note:** Heroku warns this is deprecated. Consider switching to `.python-version` file with content `3.12`.

---

## 🐛 **DEBUGGING GUIDE**

### **Enable Debug Logging:**

All critical functions have comprehensive logging:

```python
logger.info(f"📞 Message from {From} to {To} → Event: {event_id}")
logger.info(f"📦 Using collections: {collections}")
logger.info(f"🔍 Button detection - Input: '{text}' | Bytes: {text.encode('utf-8')}")
logger.info(f"✅ Detected button response: '{Body}'")
```

### **Common Log Patterns:**

**Successful flow:**
```
INFO:core.config:📞 Message from whatsapp:+491742055327 to whatsapp:+358454903164 → Event: syria_survey_2025
INFO:core.config:📦 Using collections: {'users': 'syria_users', 'responses': 'syria_responses'}
INFO:core.config:✅ Detected button response: 'نعم، من فضلك.'
INFO:core.config:🎯 Matched demographics_start_templates
INFO:core.config:✅ YES button detected! Starting demographic collection
```

**Error pattern:**
```
ERROR:core.config:Translation error: Error code: 401
ERROR:services.survey_manager:No survey questions found for event_id: armenia_survey_2025
```

### **Debugging Checklist:**

**Button not working:**
1. Check logs for "🔍 Button detection" messages
2. Verify button text matches exactly (UTF-8 bytes)
3. Check last_template_sent matches expected template ID
4. Verify template ID in Firestore matches Twilio

**Questions not appearing:**
1. Check `surveys/{event_id}` exists in Firestore
2. Verify `questions` array is populated
3. Check logs for "No survey questions found"

**Wrong collection:**
1. Check logs for "📦 Using collections"
2. Verify phone number in PHONE_TO_EVENT_MAP
3. Check To parameter is correct format (whatsapp:+358...)

---

## 📖 **CODE READING ORDER**

**For Understanding the System:**

1. **Start:** `core/config.py` (understand initialization, phone routing)
2. **Then:** `app/main.py` - `handle_message()` function (understand main flow)
3. **Then:** `app/main.py` - `is_button_response()` (understand button detection)
4. **Then:** `app/main.py` - `send_welcome_sequence()` (understand welcome flow)
5. **Then:** `app/main.py` - `handle_button_response()` (understand button routing)
6. **Then:** `app/main.py` - `handle_demographic_response()` (understand demographics)
7. **Then:** `services/survey_manager.py` - `start_survey()` and `handle_survey_response()` (understand survey logic)
8. **Finally:** `services/data_export_service.py` (understand data viewing)

**Total Reading Time:** ~2 hours for complete understanding

---

## ✅ **CODE QUALITY NOTES**

### **What's Good:**
- ✅ Comprehensive logging at all critical points
- ✅ Error handling with fallbacks (graceful degradation)
- ✅ Multi-tenant design (event_id passed throughout)
- ✅ Separation of concerns (main.py, survey_manager, data_export)
- ✅ Async/await for performance

### **Technical Debt:**
- Some functions use event_id from closure (not ideal for unit testing)
- Demographic fields are hardcoded (gender, org, region)
- Button detection could be more modular

**See:** `syria-survey/TECHNICAL_DEBT_WARNING.md` for details

**Impact:** Minimal - System works correctly, just not perfectly elegant

---

**Created:** October 20, 2025
**Reference:** Syria survey codebase (v46)
**Next:** Use this guide to customize Armenia and Guinea-Bissau
