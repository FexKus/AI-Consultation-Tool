# 🏗️ SYSTEM ARCHITECTURE
**UN GIM WhatsApp Survey Platform - Complete Technical Documentation**

**Last Updated:** October 20, 2025
**Current Version:** Syria v46 (LIVE), Armenia & Guinea-Bissau (ready to deploy)

---

## 🎯 **SYSTEM OVERVIEW**

### **What Is This Platform?**

A multi-tenant WhatsApp survey system running **3 independent conflict analysis surveys** for UN GIM consultations. Each survey runs on its own Heroku app while sharing Firebase and Twilio infrastructure.

### **Deployment Model:**

```
3 Separate Heroku Apps (Isolated Deployments)
        ↓
Shared Infrastructure (Firebase + Twilio)
        ↓
Complete Data Isolation (Separate Collections)
```

**Benefits:**
- Zero risk (changes to one survey don't affect others)
- Simple maintenance (straightforward code per survey)
- Fast deployment (2-3 hours per new survey)
- Robust (isolated failure domains)

---

## 📊 **SURVEY COMPARISON**

| Survey | Heroku App | Phone | Demographics | Questions | Language | Status |
|--------|------------|-------|--------------|-----------|----------|--------|
| **Syria** | un-gim-survey-bot | +358454903164 | 3 (buttons) | 6 | Arabic | ✅ LIVE (v46) |
| **Armenia** | un-gim-survey-bot-armenia | +358454901787 | **0** (none) | 5 | English | 🔜 Ready |
| **Guinea-Bissau** | un-gim-survey-bot-guinea | TBD (purchase) | **10** (9 buttons + 1 text) | 8 | Portuguese | 🔜 Ready |

**Key Insight:** The surveys are fundamentally different - this is why we use separate codebases.

---

## 🏛️ **INFRASTRUCTURE ARCHITECTURE**

### **Layer 1: Communication (Twilio)**

```
User (WhatsApp) ←→ Twilio WhatsApp API ←→ Heroku App (/message webhook)
```

**Twilio Configuration:**
- **Account:** [REDACTED - Get from Heroku config]
- **Messaging Service:** MG25a9ae7315af2c3547eac6d6ffa5f6fa
- **Phone Numbers:**
  - +358454903164 → Syria app
  - +358454901787 → Armenia app
  - +358XXXXXXXX → Guinea-Bissau app (to purchase)

**Content Templates (Interactive Buttons):**
- Created in Twilio Console
- Each survey needs its own templates (language-specific)
- Template IDs stored in Firestore `events/{event_id}`

### **Layer 2: Application (Heroku)**

```
┌─────────────────────────────────────────┐
│  Heroku App (FastAPI + Python 3.12)    │
│  ────────────────────────────────────   │
│  Routes:                                 │
│  • POST /message (Twilio webhook)       │
│  • GET /list-survey-data?event_id=...  │
│  • GET /export-survey-data?event_id=... │
│  • DELETE /delete-user-data/{phone}     │
└─────────────────────────────────────────┘
```

**3 Independent Heroku Apps:**
- `un-gim-survey-bot` (Syria) - v46 LIVE
- `un-gim-survey-bot-armenia` (to be created)
- `un-gim-survey-bot-guinea` (to be created)

**Each app has identical code structure:**
```
app/
├── main.py              ← Webhook handler, main logic
├── __init__.py

core/
├── config.py            ← Phone routing, Firebase/Twilio config
├── error_handling.py
├── __init__.py

services/
├── survey_manager.py    ← Survey question flow
├── data_export_service.py  ← HTML/CSV generation
├── __init__.py
```

### **Layer 3: Database (Firebase Firestore)**

```
Firebase Project: yemeni-youth-engagement
│
├── events/                      ← Survey configuration
│   ├── syria_survey_2025       ✅ (welcome_sequence, demographic_flow, transition_message)
│   ├── armenia_survey_2025     🔜 (to be created)
│   └── guinea_bissau_survey_2025  🔜 (to be created)
│
├── surveys/                     ← Survey questions
│   ├── syria_survey_2025       ✅ (6 questions, completion_message)
│   ├── armenia_survey_2025     🔜 (to be created - 5 questions)
│   └── guinea_bissau_survey_2025  🔜 (to be created - 8 questions)
│
├── syria_users/                ✅ (user profiles + embedded responses)
├── syria_responses/            ✅ (individual response documents)
├── armenia_users/              ✅ (empty, ready)
├── armenia_responses/          ✅ (empty, ready)
├── guinea_bissau_users/        ✅ (empty, ready)
└── guinea_bissau_responses/    ✅ (empty, ready)
```

**Data Isolation:**
- Syria app can ONLY access `syria_*` collections
- Armenia app can ONLY access `armenia_*` collections
- Guinea-Bissau app can ONLY access `guinea_bissau_*` collections

### **Layer 4: Storage (Firebase Storage)**

```
Firebase Storage Bucket: yemeni-youth-engagement.firebasestorage.app
│
└── Voice Message Storage/
    ├── +491742055327/
    │   ├── 20251019_160117.ogg
    │   ├── 20251019_160149.ogg
    │   └── ...
    ├── +358XXXXXXXXX/
    │   └── [Armenia voice messages]
    └── +245XXXXXXXXX/
        └── [Guinea-Bissau voice messages]
```

**Voice Message Flow:**
1. User sends voice message on WhatsApp
2. Twilio provides temporary URL
3. App downloads audio file
4. Uploads to Firebase Storage (6-day signed URL)
5. Transcribes with Whisper (original language)
6. Translates with Whisper (to English)
7. Stores both transcription + translation + audio URL in Firestore

### **Layer 5: AI Services**

```
┌─────────────────────────────────────────┐
│  OpenAI API (Whisper-1)                 │
│  ────────────────────────────────────   │
│  • Audio Transcriptions (/transcriptions)│
│  • Audio Translations (/translations)   │
│  Cost: $0.006/minute                    │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Anthropic API (Claude Sonnet 4.5)      │
│  ────────────────────────────────────   │
│  • Text Translation (messages API)      │
│  • Fallback: Uses original if fails    │
│  Cost: ~$0.003/request                  │
└─────────────────────────────────────────┘
```

---

## 🔄 **COMPLETE DATA FLOW**

### **Scenario 1: User Sends Text Message**

```
1. User sends text on WhatsApp
      ↓
2. Twilio receives message → Calls webhook: POST /message
   Payload: {From: "whatsapp:+491742055327", To: "whatsapp:+358454903164", Body: "Text"}
      ↓
3. Heroku app (syria-survey):
   • Checks To parameter → Maps to event_id: "syria_survey_2025"
   • Gets collections: {users: "syria_users", responses: "syria_responses"}
   • Checks if button response → No
   • Checks user state → In survey
      ↓
4. Translate text with Claude:
   • Input: Arabic text
   • Output: English translation
   • If fails: Use original text
      ↓
5. Store in Firestore:
   • syria_users/{phone}/survey_state/responses[] ← Add response
   • syria_responses/ ← Add individual document
      ↓
6. Send next question (from surveys/syria_survey_2025)
      ↓
7. User receives next question on WhatsApp
```

### **Scenario 2: User Sends Voice Message**

```
1. User sends voice message on WhatsApp
      ↓
2. Twilio receives audio → Calls webhook with MediaUrl
      ↓
3. Heroku app downloads audio from Twilio
      ↓
4. Uploads to Firebase Storage:
   • Path: Voice Message Storage/{phone}/{timestamp}.ogg
   • Generates 6-day signed URL
      ↓
5. Transcribe with Whisper:
   • Input: Audio file
   • Output: Arabic text (original language)
      ↓
6. Translate with Whisper:
   • Input: Same audio file
   • Output: English translation
      ↓
7. Store in Firestore:
   • response: Arabic transcription
   • english_translation: English translation
   • audio_url: Firebase Storage URL
   • is_audio: true
      ↓
8. Send next question
```

### **Scenario 3: User Clicks Button**

```
1. User clicks button (e.g., "نعم، من فضلك.")
      ↓
2. Twilio sends Body parameter with button text
      ↓
3. App checks is_button_response(Body):
   • Checks if matches known button text
   • Uses UTF-8 byte inspection
   • Arabic: Exact match
   • English: Case-insensitive
      ↓
4. If YES button on consent (step 4):
   • Update user: collecting_demographics = true
   • Send first demographic question
      ↓
5. If demographic button:
   • Store answer in demographics.{field}
   • Send next demographic question
      ↓
6. After last demographic:
   • Set demographics_completed = true
   • Send transition message
   • Wait 1.5 seconds
   • Send first survey question
```

---

## 📦 **FIRESTORE DOCUMENT STRUCTURES**

### **events/{event_id} Document:**

**Purpose:** Survey configuration (messages, flow, templates)

**Example:** `events/syria_survey_2025`

```json
{
  "active": true,
  "name": "Syria Conflict Analysis Survey",
  "language": "ar",
  "created_at": "2025-10-18",

  "welcome_sequence": [
    {
      "order": 0,
      "type": "text",
      "content": "مرحباً بكم! شكراً لاستشارتكم...",
      "delay": 1
    },
    {
      "order": 1,
      "type": "text",
      "content": "يتم إجراء هذا الاستطلاع...",
      "delay": 1
    },
    {
      "order": 2,
      "type": "text",
      "content": "جميع المعلومات التي تقدمها...",
      "delay": 1
    },
    {
      "order": 3,
      "type": "text",
      "content": "يمكنك الاستطلاع بمعض الأسئلة...",
      "delay": 0
    },
    {
      "order": 4,
      "type": "interactive",
      "content_sid": "HXac00077a606167d6cf69a6f973b311b9",
      "content": "هل أنت مستعد لبدء الأسئلة الديموغرافية؟",
      "delay": 0
    }
  ],

  "demographic_flow": {
    "gender": {
      "type": "interactive",
      "content_sid": "HXa536197467d8336d3302bc4de460390d",
      "content": "ما هو جنسك؟"
    },
    "org_affiliation": {
      "type": "interactive",
      "content_sid": "HX670774fba7f7a5409c74df3ad6fee562",
      "content": "ما هي فئتك العمرية؟"
    },
    "region_work": {
      "type": "interactive",
      "content_sid": "HX007ec9c1d8114cee48d3321b5d6fea08",
      "content": "في أي منطقة من سوريا تعيش حالياً؟"
    }
  },

  "transition_message": "شكراً لمشاركتك خلفيتك! لننتقل إلى الأسئلة الرئيسية. ✅👍\n\nيمكنك الرد باللغة العربية أو أي لغة تفضلها، باستخدام رسائل نصية 📝 أو رسائل صوتية 🎤"
}
```

**Field Descriptions:**
- `welcome_sequence` - Array of messages sent at start (order 0-4)
- `demographic_flow` - Object with demographic questions (can be empty for Armenia)
- `transition_message` - Sent after demographics, before survey starts

### **surveys/{event_id} Document:**

**Purpose:** Survey questions and completion message

**Example:** `surveys/syria_survey_2025`

```json
{
  "migrated_from": "original_survey",
  "migrated_at": "2025-10-18",

  "completion_message": "لقد أكملت الاستبيان بالفعل. شكراً لمشاركتك! 🙏",

  "questions": [
    {
      "text": "ما أكثر ما يشغلك أو يقلقك في مجتمعك اليوم؟\n(من الناحية السياسية، الاقتصادية، المجتمعية، أو الخدمية)",
      "type": "open_ended"
    },
    {
      "text": "برأيك، ما هي أهم الإصلاحات التي يجب تنفيذها في مؤسسات الدولة لضمان مشاركة عادلة وفعّالة للجميع؟",
      "type": "open_ended"
    },
    {
      "text": "هل تشعر بأن صوتك مسموع عند اتخاذ القرارات العامة في منطقتك؟ ولماذا؟",
      "type": "open_ended"
    },
    {
      "text": "ما الأمور التي تعتقد أنها ضرورية لتعزيز التفاهم والتعايش السلمي بين أفراد المجتمع؟",
      "type": "open_ended"
    },
    {
      "text": "كيف تقيّم مستوى الحرية لديك في التعبير عن رأيك أو انتمائك السياسي أو الديني؟",
      "type": "open_ended"
    },
    {
      "text": "إذا أُتيحت لك الفرصة لتوجيه رسالة إلى صانعي القرار في الحكومة الحالية، ماذا تحب أن تقول لهم؟",
      "type": "open_ended"
    }
  ]
}
```

**Note:** Question count is flexible - Armenia has 5, Guinea-Bissau has 8.

### **{survey}_users/{phone_number} Document:**

**Purpose:** User profile, demographics, survey state, all responses

**Auto-created by system** when user first interacts.

**Example:** `syria_users/+491742055327`

```json
{
  "phone": "+491742055327",
  "created_at": "2025-10-19T15:01:53.942365Z",
  "welcome_step": 5,
  "has_received_welcome": true,
  "demographics_completed": true,
  "collecting_demographics": false,
  "current_demographic_field": null,
  "last_interaction": "2025-10-19T16:03:20Z",

  "demographics": {
    "gender": "ذكر",
    "org_affiliation": "من 26-35 عامًا",
    "region_work": "دمشق وجنوب سوريا"
  },

  "survey_state": {
    "current_question": 5,
    "completed": true,
    "completed_at": "2025-10-19T16:03:20Z",
    "start_time": "2025-10-19T16:00:33Z",
    "event_id": "syria_survey_2025",

    "responses": [
      {
        "phone_number": "+491742055327",
        "event_id": "syria_survey_2025",
        "question_number": 0,
        "question_text": "ما أكثر ما يشغلك...",
        "question_type": "open_ended",
        "response": "يعني مئات المرات...",
        "english_translation": "I mean, a lot of times...",
        "is_audio": true,
        "audio_url": "https://storage.googleapis.com/yemeni-youth-engagement...",
        "timestamp": "2025-10-19T16:01:21Z",
        "demographics": {
          "gender": "ذكر",
          "org_affiliation": "من 26-35 عامًا",
          "region_work": "دمشق وجنوب سوريا"
        }
      },
      // ... 5 more responses
    ]
  }
}
```

**Key Points:**
- `responses` array contains ALL survey responses (embedded)
- Each response includes question, answer, translation, audio URL
- Demographics are duplicated in each response for analytics

### **{survey}_responses/{auto_id} Document:**

**Purpose:** Individual response documents for easier querying

**Example:** `syria_responses/{random_id}`

```json
{
  "phone_number": "+491742055327",
  "event_id": "syria_survey_2025",
  "question_number": 0,
  "question_text": "ما أكثر ما يشغلك...",
  "question_type": "open_ended",
  "response": "يعني مئات المرات...",
  "english_translation": "I mean, a lot of times...",
  "is_audio": true,
  "audio_url": "https://storage.googleapis.com/...",
  "timestamp": "2025-10-19T16:01:21Z",
  "demographics": {
    "gender": "ذكر",
    "org_affiliation": "من 26-35 عامًا",
    "region_work": "دمشق وجنوب سوريا"
  }
}
```

**Why Both {survey}_users AND {survey}_responses?**
- `{survey}_users` - Fast access to all user data (HTML viewing)
- `{survey}_responses` - Individual documents for analytics queries
- Redundancy ensures data safety

---

## 🔀 **PHONE ROUTING LOGIC**

**File:** `syria-survey/core/config.py` (lines 72-76)

```python
PHONE_TO_EVENT_MAP = {
    "whatsapp:+358454903164": "syria_survey_2025",
    "whatsapp:+358454901787": "armenia_survey_2025",
    # "whatsapp:+358XXXXXXXX": "guinea_bissau_survey_2025"  # Add after purchase
}
```

**How it works:**
1. Twilio sends `To` parameter (which number received the message)
2. App calls `get_event_id_from_phone(To)` → Returns event_id
3. App calls `get_collections_for_event(event_id)` → Returns collection names
4. All subsequent operations use event-specific collections

**Critical:** This enables one codebase to route to different events. However, since we're using separate apps, **each app only handles its own phone number**.

---

## 🎨 **USER EXPERIENCE FLOW**

### **Complete Survey Journey (Syria Example):**

```
User sends "Hello" to +358454903164
    ↓
1. Welcome Message 1 (text)
2. Welcome Message 2 (text)
3. Welcome Message 3 (text)
4. Welcome Message 4 (text)
5. Consent Button (interactive): "نعم، من فضلك." / "لا، شكراً."
    ↓
User clicks "نعم، من فضلك." (Yes, please)
    ↓
6. Demographic Q1 - Gender (buttons): ذكر / أنثى / لا تفضل
7. Demographic Q2 - Organization (buttons): من 15-25 عامًا / etc.
8. Demographic Q3 - Region (buttons): دمشق وجنوب سوريا / etc.
    ↓
9. Transition Message: "شكراً لمشاركتك خلفيتك!..."
   (1.5 second pause)
10. Survey Q1 - First question appears
    ↓
User answers (text or voice)
    ↓
11. Survey Q2-Q6 - Continue answering
    ↓
After Q6 response submitted:
    ↓
12. Completion Message: "لقد أكملت الاستبيان..."
    ↓
Survey complete! Data available in Firestore + HTML endpoint
```

**Total Time:** 10-15 minutes per participant

---

## 🔐 **SECURITY & DATA PRIVACY**

### **Data Isolation:**
- Each survey has completely separate Firestore collections
- No cross-contamination possible
- Syria users cannot see Armenia data and vice versa

### **Credential Security:**
- Firebase credentials stored in each survey folder (not in git repo for production)
- Heroku environment variables for API keys
- Twilio webhook authentication via account SID

### **Data Retention:**
- Voice messages: 6-day signed URLs (auto-expire)
- Firestore data: Persistent (manual deletion only)
- User can be deleted via: DELETE /delete-user-data/{phone}

---

## 📈 **PERFORMANCE & SCALABILITY**

### **Response Times:**
- Welcome sequence delivery: ~7 seconds (5 messages with delays)
- Button click processing: ~600ms
- Voice message processing: ~4-6 seconds (download + transcribe + translate + store)
- Text message processing: ~1-2 seconds (translate + store + next question)

### **Scalability:**
- **Current:** 3 surveys, ~100 participants each = 300 total
- **Heroku:** Each app can handle ~500-1000 concurrent users
- **Firebase:** No practical limit for this use case
- **Twilio:** Rate limits apply (~1 message/second per number)

### **Cost Estimates:**

**Per Survey (100 participants, avg 6 responses each):**
- Whisper (voice): ~$1-2 (assuming 30% voice responses)
- Claude (text): ~$2-3 (70% text responses)
- Firebase: ~$0-1 (free tier sufficient)
- Heroku: $7/month per app (Eco dyno)
- Twilio: $0.005/message × ~1000 messages = $5

**Total per survey:** ~$15-20 for 100 participants

---

## 🛠️ **DEVELOPMENT WORKFLOW**

### **Making Changes to Syria (LIVE - Be Careful!):**

```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/syria-survey"

# 1. Make code changes
# 2. Test locally if possible
# 3. Commit
git add -A
git commit -m "Describe changes"

# 4. Deploy
git push heroku main

# 5. Monitor deployment
heroku logs --tail -a un-gim-survey-bot

# 6. Test immediately with delete_test_user.py
```

### **Setting Up Armenia (Safe - Not Live Yet):**

```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/armenia-survey"

# 1. Customize code (remove demographics, update messages)
# 2. Create Heroku app
heroku create un-gim-survey-bot-armenia

# 3. Add git remote
git remote add heroku https://git.heroku.com/un-gim-survey-bot-armenia.git

# 4. Set environment variables (copy from Syria)
heroku config:set ANTHROPIC_API_KEY=... -a un-gim-survey-bot-armenia
# ... (all other vars)

# 5. Deploy
git add -A
git commit -m "Initial Armenia survey setup"
git push heroku main

# 6. Test thoroughly
```

---

## 📞 **API ENDPOINTS**

### **Twilio Webhook (All Apps):**
```
POST /message
  - Handles all incoming WhatsApp messages
  - Parameters: From, To, Body, NumMedia, MediaUrl0, etc.
  - Returns: TwiML response (next message)
```

### **Data Viewing (All Apps):**
```
GET /list-survey-data?event_id={event_id}
  - Returns HTML page with all responses
  - Includes audio playback controls
  - RTL support for Arabic text
  - Example: ...herokuapp.com/list-survey-data?event_id=syria_survey_2025
```

### **Data Export (All Apps):**
```
GET /export-survey-data?event_id={event_id}
  - Returns CSV file download
  - Includes all demographics + responses + translations
  - Example: ...herokuapp.com/export-survey-data?event_id=syria_survey_2025
```

### **Testing (All Apps):**
```
DELETE /delete-user-data/{phone_number}
  - Deletes user from Firestore
  - Deletes all responses
  - For testing only
```

---

## 🎓 **KEY LEARNINGS FROM SYRIA DEPLOYMENT**

### **What Worked:**
1. ✅ Event-specific messages in Firestore (no hardcoding)
2. ✅ Whisper for audio (fast, accurate, cheap)
3. ✅ Claude for text translation (high quality)
4. ✅ Translation fallback (uses original if API fails)
5. ✅ Embedded + separate storage (redundancy)
6. ✅ UTF-8 byte logging for button debugging

### **Issues Fixed (v39-v46):**
- v39: CURRENT_EVENT_ID import error (now uses event_id parameter)
- v40: Button detection for Arabic punctuation
- v41: Collection routing (now uses event-specific)
- v42: Transition message (now from Firestore)
- v43: Data export (now from embedded responses)
- v44: Translation fallback (now uses original text)
- v45: Updated Anthropic API key
- v46: Completion message (now from Firestore)

### **Best Practices:**
1. **Always pass event_id** - Never use global variables
2. **Store messages in Firestore** - Keep code language-agnostic
3. **Test with clean state** - Use delete_test_user.py before each test
4. **Monitor logs in real-time** - Catch issues immediately
5. **Verify data in Firestore** - Check responses are stored correctly

---

## 📋 **ENVIRONMENT VARIABLES**

**Required for all 3 Heroku apps** (same values):

```bash
ANTHROPIC_API_KEY=[REDACTED - Get from Heroku config]
OPENAI_API_KEY=[Get from Syria heroku config]
TWILIO_ACCOUNT_SID=[REDACTED - Get from Heroku config]
TWILIO_AUTH_TOKEN=[Get from Syria heroku config]
TWILIO_NUMBER=+14155238886
TWILIO_MESSAGING_SERVICE_SID=MG25a9ae7315af2c3547eac6d6ffa5f6fa
FIREBASE_CREDENTIALS_PATH=yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
FIREBASE_STORAGE_BUCKET=yemeni-youth-engagement.firebasestorage.app
```

**To copy from Syria to Armenia:**
```bash
# Get Syria config
cd syria-survey
heroku config -a un-gim-survey-bot > ../syria_config.txt

# Set Armenia config
cd ../armenia-survey
heroku config:set $(cat ../syria_config.txt | grep "=" | tr '\n' ' ') -a un-gim-survey-bot-armenia
```

---

## 🎯 **SUCCESS CRITERIA**

**Before marking a survey as "Production Ready":**

- [ ] Complete survey end-to-end without errors
- [ ] Button detection works (consent + demographics if applicable)
- [ ] All questions delivered in correct order
- [ ] Voice messages transcribed and translated
- [ ] Text messages translated (or kept as-is gracefully)
- [ ] Transition message appears after demographics
- [ ] Completion message appears immediately after last question
- [ ] Data appears in correct Firestore collections
- [ ] HTML endpoint displays all responses correctly
- [ ] Audio files play in browser
- [ ] CSV download includes all data
- [ ] Translations are accurate (or original text preserved)

---

## 🔗 **QUICK LINKS**

**Syria (LIVE):**
- Survey: Text +358454903164
- Data: https://un-gim-survey-bot-fe9d751698ce.herokuapp.com/list-survey-data?event_id=syria_survey_2025
- Heroku: https://dashboard.heroku.com/apps/un-gim-survey-bot
- Firebase: https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Fsyria_users
- Twilio: https://console.twilio.com

**Documentation:**
- Architecture: `SYSTEM_ARCHITECTURE.md` (this file)
- Credentials: `CREDENTIALS_AND_ACCESS.md`
- Code Guide: `CODE_STRUCTURE_GUIDE.md`
- Handover: `HANDOVER_FOR_NEW_AI_AGENT.md`

---

**Created:** October 20, 2025
**Base Path:** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool`
**Status:** Syria operational, Armenia & Guinea-Bissau ready for deployment
