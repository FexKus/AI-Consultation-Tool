# 🔐 CREDENTIALS & ACCESS GUIDE
**All API Keys, URLs, and Access Information**

**Last Updated:** October 20, 2025
**⚠️ CONFIDENTIAL** - Contains sensitive credentials

---

## 🌐 **LIVE URLS**

### **Syria Survey (LIVE):**
- **Survey Entry:** Send WhatsApp to `+358454903164`
- **Data Viewing:** https://un-gim-survey-bot-fe9d751698ce.herokuapp.com/list-survey-data?event_id=syria_survey_2025
- **CSV Export:** https://un-gim-survey-bot-fe9d751698ce.herokuapp.com/export-survey-data?event_id=syria_survey_2025

### **Armenia Survey (Pending):**
- **Survey Entry:** Send WhatsApp to `+358454901787`
- **Data Viewing:** https://un-gim-survey-bot-armenia-[xxxxx].herokuapp.com/list-survey-data?event_id=armenia_survey_2025 (TBD)

### **Guinea-Bissau Survey (Pending):**
- **Survey Entry:** Send WhatsApp to `+358XXXXXXXX` (purchase number first)
- **Data Viewing:** TBD

---

## 🔑 **API KEYS & CREDENTIALS**

### **1. Heroku**

**Account:** felix.kufus@cmi.fi

**Apps:**
- `un-gim-survey-bot` (Syria) - ✅ LIVE
- `un-gim-survey-bot-armenia` - 🔜 To be created
- `un-gim-survey-bot-guinea` - 🔜 To be created

**Dashboard:** https://dashboard.heroku.com/apps

**Access via CLI:**
```bash
heroku login
heroku apps  # List all apps
heroku config -a un-gim-survey-bot  # View Syria config
```

### **2. Firebase**

**Project:** `yemeni-youth-engagement`

**Console:** https://console.firebase.google.com/project/yemeni-youth-engagement

**Firestore Database:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore

**Storage:** https://console.firebase.google.com/project/yemeni-youth-engagement/storage

**Credentials File:**
- **Filename:** `yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`
- **Location (Syria):** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/syria-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`
- **Location (Armenia):** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/armenia-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`
- **Location (Guinea):** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/guinea-bissau-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`

**Storage Bucket:** `yemeni-youth-engagement.firebasestorage.app`

### **3. Twilio**

**Account SID:** `[REDACTED - Get from Heroku config]`

**Auth Token:** [Stored in Heroku config - retrieve with `heroku config`]

**Messaging Service SID:** `MG25a9ae7315af2c3547eac6d6ffa5f6fa`

**Console:** https://console.twilio.com

**Phone Numbers:**
- **Syria:** +358454903164 → un-gim-survey-bot
- **Armenia:** +358454901787 → un-gim-survey-bot-armenia (to be configured)
- **Guinea-Bissau:** To be purchased

**Content Templates (Syria - Reference):**
| Template Name | Template ID | Purpose |
|---------------|-------------|---------|
| Syria Consent | HXac00077a606167d6cf69a6f973b311b9 | Welcome step 4 button |
| Syria Gender | HXa536197467d8336d3302bc4de460390d | Demographic Q1 |
| Syria Organization | HX670774fba7f7a5409c74df3ad6fee562 | Demographic Q2 |
| Syria Region | HX007ec9c1d8114cee48d3321b5d6fea08 | Demographic Q3 |

**Armenia:** Create new English templates (same structure)
**Guinea-Bissau:** Create new Portuguese templates (more templates needed)

### **4. OpenAI**

**API Key:** [Stored in Heroku config]

**Model Used:** `whisper-1`

**Endpoints:**
- `/v1/audio/transcriptions` - Voice transcription
- `/v1/audio/translations` - Voice translation to English

**Pricing:** $0.006/minute

**Dashboard:** https://platform.openai.com/api-keys

**Retrieve Key:**
```bash
cd syria-survey
heroku config -a un-gim-survey-bot | grep OPENAI_API_KEY
```

### **5. Anthropic**

**API Key:** `[REDACTED - Get from Heroku config]`

**Model Used:** `claude-sonnet-4-5-20250929`

**Endpoint:** `/v1/messages`

**Pricing:** ~$3/million input tokens, ~$15/million output tokens

**Dashboard:** https://console.anthropic.com

**Set in Heroku:**
```bash
heroku config:set ANTHROPIC_API_KEY=your-api-key-here -a un-gim-survey-bot
```

---

## 📱 **TWILIO WEBHOOK CONFIGURATION**

### **For Each Phone Number:**

**Syria (+358454903164):**
- Webhook URL: `https://un-gim-survey-bot-fe9d751698ce.herokuapp.com/message`
- Method: POST
- Content Type: application/x-www-form-urlencoded
- Status: ✅ Configured

**Armenia (+358454901787):**
- Webhook URL: `https://un-gim-survey-bot-armenia-[xxxxx].herokuapp.com/message` (update after Heroku app created)
- Method: POST
- Content Type: application/x-www-form-urlencoded
- Status: 🔜 To be configured

**Guinea-Bissau (TBD):**
- Webhook URL: TBD (after number purchase and Heroku app creation)
- Method: POST
- Content Type: application/x-www-form-urlencoded
- Status: ⏳ Pending

**Configuration Steps:**
1. Go to Twilio Console → Phone Numbers
2. Click on specific number
3. Scroll to "Messaging Configuration"
4. Under "A MESSAGE COMES IN": Enter webhook URL
5. Save

---

## 🗄️ **FIRESTORE ACCESS**

### **Console Access:**

**Main Console:** https://console.firebase.google.com/project/yemeni-youth-engagement

**Direct Collection Links:**
- **Syria Users:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Fsyria_users
- **Syria Responses:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Fsyria_responses
- **Armenia Users:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Farmenia_users
- **Armenia Responses:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Farmenia_responses
- **Events:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Fevents
- **Surveys:** https://console.firebase.google.com/project/yemeni-youth-engagement/firestore/databases/-default-/data/~2Fsurveys

### **CLI Access (Local Development):**

**Using Python:**
```python
import firebase_admin
from firebase_admin import credentials, firestore

# Initialize
cred = credentials.Certificate("syria-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

# Query data
users = db.collection('syria_users').stream()
for user in users:
    print(user.id, user.to_dict())
```

---

## 🔒 **SECURITY BEST PRACTICES**

### **Credential Management:**

**DO:**
- ✅ Store credentials in Heroku config vars (not in code)
- ✅ Use `.gitignore` for Firebase JSON files
- ✅ Rotate API keys if compromised
- ✅ Use environment variables for all sensitive data

**DON'T:**
- ❌ Commit Firebase credentials to git
- ❌ Share API keys in documentation (use placeholders)
- ❌ Hardcode credentials in code
- ❌ Expose credentials in logs

### **Access Control:**

**Firebase:**
- Service account has full access to Firestore + Storage
- Each Heroku app uses same credentials but accesses different collections

**Heroku:**
- Apps are isolated (can't access each other's data)
- Environment variables are app-specific

**Twilio:**
- Webhook validates requests via account SID
- Each phone number routes to specific app

---

## 🧪 **TESTING CREDENTIALS**

### **Test Phone Numbers:**
- **Primary Test:** +491742055327 (used in delete_test_user.py)
- Add more test numbers as needed

### **Test User Management:**

**Delete Test User:**
```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool"
python3 delete_test_user.py
```

**Script does:**
- Prompts for phone number (default: +491742055327)
- Deletes from syria_users collection
- Deletes from syria_responses collection
- Ready for fresh test

---

## 📞 **GETTING CREDENTIALS**

### **If Starting Fresh:**

**1. Get Heroku Config:**
```bash
cd syria-survey
heroku config -a un-gim-survey-bot
```

This shows all environment variables:
- ANTHROPIC_API_KEY
- OPENAI_API_KEY
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- etc.

**2. Get Firebase Credentials:**
```bash
# Located in each survey folder
ls syria-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
```

**3. Get Twilio Template IDs:**
- Go to Twilio Console → Messaging → Content Templates
- Find Syria templates
- Note IDs (format: HXxxxx...)

---

## 🆘 **CREDENTIAL TROUBLESHOOTING**

### **"Authentication Error" (401):**
**Cause:** Invalid API key
**Fix:**
```bash
# For Claude translation errors
heroku config:set ANTHROPIC_API_KEY=sk-ant-api03-qU2H... -a un-gim-survey-bot

# For Whisper transcription errors
heroku config:set OPENAI_API_KEY=sk-... -a un-gim-survey-bot
```

### **"Twilio Error" (403 Forbidden):**
**Cause:** Invalid auth token or webhook not configured
**Fix:**
1. Verify webhook URL in Twilio console
2. Check TWILIO_AUTH_TOKEN is correct
3. Verify phone number is in messaging service

### **"Firebase Error" (Permission Denied):**
**Cause:** Invalid credentials file
**Fix:**
1. Verify `yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json` exists
2. Check FIREBASE_CREDENTIALS_PATH environment variable
3. Ensure file is in correct location

---

## 📋 **ENVIRONMENT VARIABLE CHECKLIST**

**For each new Heroku app, set these:**

- [ ] ANTHROPIC_API_KEY (Claude)
- [ ] OPENAI_API_KEY (Whisper)
- [ ] TWILIO_ACCOUNT_SID
- [ ] TWILIO_AUTH_TOKEN
- [ ] TWILIO_NUMBER (base number, e.g., +14155238886)
- [ ] TWILIO_MESSAGING_SERVICE_SID
- [ ] FIREBASE_CREDENTIALS_PATH
- [ ] FIREBASE_STORAGE_BUCKET

**Quick Copy Command:**
```bash
# Get from Syria
cd syria-survey
heroku config -a un-gim-survey-bot | grep "=" > ../credentials.txt

# Set to Armenia
cd ../armenia-survey
# Manually set each one (safer than bulk)
heroku config:set ANTHROPIC_API_KEY=... -a un-gim-survey-bot-armenia
# ... repeat for each variable
```

---

## 🔗 **CONSOLE LINKS**

| Service | Console URL |
|---------|-------------|
| **Heroku** | https://dashboard.heroku.com |
| **Firebase Console** | https://console.firebase.google.com/project/yemeni-youth-engagement |
| **Firebase Firestore** | https://console.firebase.google.com/project/yemeni-youth-engagement/firestore |
| **Firebase Storage** | https://console.firebase.google.com/project/yemeni-youth-engagement/storage |
| **Twilio Console** | https://console.twilio.com |
| **Twilio Phone Numbers** | https://console.twilio.com/us1/develop/phone-numbers/manage/incoming |
| **Twilio Templates** | https://console.twilio.com/us1/develop/sms/content-editor |
| **OpenAI API Keys** | https://platform.openai.com/api-keys |
| **Anthropic Console** | https://console.anthropic.com |

---

## 📂 **FILE LOCATIONS**

### **Firebase Credentials:**
```
syria-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
armenia-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
guinea-bissau-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
```

**⚠️ Note:** These are copies of the same file. Each survey folder has its own copy for deployment independence.

### **Environment Files:**
```
syria-survey/.env (if exists - for local development)
armenia-survey/.env (if exists)
guinea-bissau-survey/.env (if exists)
```

**⚠️ Note:** `.env` files are **NOT committed to git** (in .gitignore). Heroku uses `heroku config` instead.

---

## 🔐 **SECURITY NOTES**

### **What's Safe to Share:**
✅ Heroku app URLs (public anyway)
✅ Firebase project name
✅ Twilio account SID (public identifier)
✅ Template IDs (not sensitive)

### **What's Confidential:**
❌ API keys (OpenAI, Anthropic)
❌ Twilio auth token
❌ Firebase credentials JSON
❌ Heroku config vars

### **If Credentials Are Compromised:**

**Anthropic API Key:**
```bash
# Generate new key at https://console.anthropic.com
# Update Heroku
heroku config:set ANTHROPIC_API_KEY=new_key -a un-gim-survey-bot
heroku config:set ANTHROPIC_API_KEY=new_key -a un-gim-survey-bot-armenia
heroku config:set ANTHROPIC_API_KEY=new_key -a un-gim-survey-bot-guinea
```

**OpenAI API Key:**
```bash
# Revoke old key at https://platform.openai.com/api-keys
# Create new key
# Update all 3 Heroku apps
heroku config:set OPENAI_API_KEY=new_key -a un-gim-survey-bot
# ... (repeat for other apps)
```

**Twilio Auth Token:**
```bash
# Reset in Twilio Console → Account → API credentials
# Update all 3 Heroku apps
```

---

## 🧪 **TESTING ACCESS**

### **Test User Phone:**
- **Default:** +491742055327
- **Script:** `delete_test_user.py` (in root folder)

### **Test Procedure:**
```bash
# 1. Delete test user
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool"
python3 delete_test_user.py

# 2. Send "Hello" to survey number
# 3. Complete survey
# 4. Check data
# 5. Delete test user again (clean up)
```

---

## 📋 **QUICK REFERENCE**

### **Get All Syria Credentials:**
```bash
cd syria-survey
heroku config -a un-gim-survey-bot
```

**Output:**
```
ANTHROPIC_API_KEY: sk-ant-api03-qU2H...
FIREBASE_CREDENTIALS_PATH: yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
FIREBASE_STORAGE_BUCKET: yemeni-youth-engagement.firebasestorage.app
OPENAI_API_KEY: sk-...
TWILIO_ACCOUNT_SID: [REDACTED]
TWILIO_AUTH_TOKEN: ...
TWILIO_MESSAGING_SERVICE_SID: MG25a9ae7315af2c3547eac6d6ffa5f6fa
TWILIO_NUMBER: +14155238886
```

### **Set Credentials for New App:**
```bash
cd armenia-survey
heroku config:set ANTHROPIC_API_KEY=... -a un-gim-survey-bot-armenia
heroku config:set OPENAI_API_KEY=... -a un-gim-survey-bot-armenia
# ... (repeat for all vars)
```

---

**Created:** October 20, 2025
**⚠️ Keep this document secure - contains sensitive information**
**Do NOT commit to public repositories**
