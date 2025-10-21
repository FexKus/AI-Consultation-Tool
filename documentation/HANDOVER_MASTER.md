# 🎯 MASTER HANDOVER DOCUMENT
**Complete Briefing for New AI Assistant**

**Date:** October 20, 2025
**Session:** Setting up Armenia & Guinea-Bissau WhatsApp Surveys
**Priority:** High
**Estimated Time:** 5-7 hours total

---

## 📋 **MISSION BRIEF**

You are taking over a **multi-tenant WhatsApp survey platform** for UN GIM conflict analysis consultations. The **Syria survey is fully operational** (v46). Your task is to **configure and deploy Armenia and Guinea-Bissau surveys** using the same infrastructure.

**What's Done:**
- ✅ Syria survey LIVE on Heroku (v46)
- ✅ Multi-tenant architecture implemented
- ✅ Firebase collections created for all 3 surveys
- ✅ Codebases duplicated (armenia-survey/, guinea-bissau-survey/)
- ✅ Comprehensive documentation created
- ✅ Phone numbers mapped in code

**What You Must Do:**
- 🔜 Customize Armenia code (remove demographics, 5 questions, English)
- 🔜 Deploy Armenia to Heroku (new app: un-gim-survey-bot-armenia)
- 🔜 Customize Guinea-Bissau code (10 demographics, 8 questions, Portuguese)
- 🔜 Deploy Guinea-Bissau to Heroku (new app: un-gim-survey-bot-guinea)
- 🔜 Test both thoroughly
- 🔜 Verify data export for both

**Success Criteria:** All 3 surveys operational on separate Heroku apps, complete data isolation verified.

---

## 📂 **PROJECT LOCATION**

**Base Path:**
```
/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool
```

**Quick Navigation:**
```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool"
ls -la
# You'll see: README.md, documentation/, syria-survey/, armenia-survey/, guinea-bissau-survey/, sensemaking-tool/
```

---

## 📚 **REQUIRED READING (IN ORDER)**

### **🔴 CRITICAL - Read First (60 min total):**

**1. Root README.md** (5 min)
- **Path:** `README.md`
- **What:** Project overview, folder structure, quick navigation
- **Why:** Orients you to the entire project

**2. documentation/QUICK_START.md** (10 min)
- **Path:** `documentation/QUICK_START.md`
- **What:** Quick orientation, deployment status, key commands
- **Why:** Understand current state and how to interact with system

**3. documentation/SYSTEM_ARCHITECTURE.md** (20 min)
- **Path:** `documentation/SYSTEM_ARCHITECTURE.md`
- **What:** Complete technical architecture, data flow, Firestore structure
- **Why:** Deep understanding of how everything works together

**4. documentation/CREDENTIALS_AND_ACCESS.md** (10 min)
- **Path:** `documentation/CREDENTIALS_AND_ACCESS.md`
- **What:** All API keys, URLs, console links, credentials locations
- **Why:** You'll need these to deploy

**5. documentation/CODE_STRUCTURE_GUIDE.md** (15 min)
- **Path:** `documentation/CODE_STRUCTURE_GUIDE.md`
- **What:** Codebase walkthrough, key functions, customization points
- **Why:** Know what code to modify and how

### **🟡 IMPORTANT - Reference During Work:**

**6. armenia-survey/README.md** (5 min)
- **Path:** `armenia-survey/README.md`
- **What:** Armenia-specific configuration checklist
- **Why:** Step-by-step for Armenia deployment

**7. guinea-bissau-survey/README.md** (5 min)
- **Path:** `guinea-bissau-survey/README.md`
- **What:** Guinea-Bissau-specific configuration checklist
- **Why:** Step-by-step for Guinea-Bissau deployment

**8. Survey Scripts** (10 min each)
- **Armenia:** `armenia-survey/whatsapp-chatbot-script_armenia.md`
- **Guinea-Bissau:** `guinea-bissau-survey/whatsapp-chatbot-script_guinea bissau.md`
- **What:** Exact question text, flow specifications
- **Why:** Use these to configure Firestore

**9. syria-survey/ Codebase** (reference)
- **What:** Working production code
- **Why:** When in doubt, check how Syria does it

### **🟢 OPTIONAL - If You Get Stuck:**

**10. documentation/archive/SESSION_HANDOVER_OCT18_2025.md**
- Historical context from Oct 18 session
- Previous issues and how they were fixed

---

## 🎯 **YOUR TASKS - EXECUTION PLAN**

### **PHASE 1: ARMENIA SURVEY (2-3 hours)**

**Goal:** Deploy Armenia survey with 0 demographics, 5 questions, English language

#### **Task 1.1: Code Customization (1-2 hours)**

**File:** `armenia-survey/app/main.py`

**Change 1 - Skip Demographics (Line ~724):**
```python
# OLD (Syria):
if step == 4 and not state.get('demographics_completed'):
    # Always send demographics

# NEW (Armenia):
if step == 4:
    demo_flow = event.get('demographic_flow', {})
    if demo_flow and not state.get('demographics_completed'):
        # Send demographics (only if demo_flow exists)
        logger.info(f"Sending demographics for {phone_number}")
        # ... existing demographic logic
    else:
        # Skip demographics (Armenia case)
        logger.info(f"No demographics for {phone_number}, starting survey directly")
        user_ref.update({
            'welcome_step': 5,
            'demographics_completed': True,
            'last_interaction': datetime.utcnow()
        })

        # Load transition message
        transition_msg = event.get('transition_message')
        if transition_msg:
            twilio_client.messages.create(
                body=transition_msg,
                from_=f"whatsapp:{twilio_number}",
                to=phone_number
            )
            await asyncio.sleep(1.5)

        # Start survey
        survey_resp = await survey_manager.start_survey(phone_number, event_id)
        if survey_resp and survey_resp.get('message'):
            twilio_client.messages.create(
                body=survey_resp['message'],
                from_=f"whatsapp:{twilio_number}",
                to=phone_number
            )
        return True
```

**Change 2 - Button Detection (Line ~121):**
```python
# Remove all Arabic button texts
universal_yes = ["yes", "yes please", "yes, please"]
universal_no = ["no", "no thank you", "no, thank you"]
# Remove: "نعم", "نعم، من فضلك", etc.
```

**File:** `armenia-survey/core/config.py`

**Verify Phone Mapping (Line ~72):**
```python
PHONE_TO_EVENT_MAP = {
    "whatsapp:+358454903164": "syria_survey_2025",
    "whatsapp:+358454901787": "armenia_survey_2025",  # ← Must exist
}
```

**Change Event Name (Line ~80):**
```python
EVENT_TO_COLLECTIONS_MAP = {
    "syria_survey_2025": {...},  # Keep for reference
    "armenia_survey_2025": {     # ← Update this
        "users": "armenia_users",
        "responses": "armenia_responses"
    },
}
```

#### **Task 1.2: Twilio Configuration (30 min)**

**1. Create Consent Button Template:**
- Go to Twilio Console → Messaging → Content Templates
- Create new template:
  - Name: "Armenia Consent Button"
  - Language: English
  - Content: "Ready to begin?"
  - Buttons: "Yes, please" / "No, thank you"
- Note Template ID (e.g., `HXxxxxx...`)

**2. Configure Webhook (do AFTER Heroku app created):**
- Go to Phone Numbers → +358454901787
- Set webhook: `https://un-gim-survey-bot-armenia-[xxxxx].herokuapp.com/message`

#### **Task 1.3: Firestore Configuration (30 min)**

**Create:** `events/armenia_survey_2025`

```json
{
  "active": true,
  "name": "Armenia-Azerbaijan Dialogue Survey",
  "language": "en",
  "created_at": "2025-10-20",

  "welcome_sequence": [
    {
      "order": 0,
      "type": "text",
      "content": "Welcome! 👋 Thank you for participating in this survey for our upcoming Armenia-Azerbaijan dialogue workshop.",
      "delay": 1
    },
    {
      "order": 1,
      "type": "text",
      "content": "This survey will help us prepare the agenda for our next meeting. It should take about 10-15 minutes. Your responses are confidential.",
      "delay": 1
    },
    {
      "order": 2,
      "type": "text",
      "content": "You can respond with text or voice notes - whatever is easiest for you.",
      "delay": 1
    },
    {
      "order": 3,
      "type": "text",
      "content": "Ready to begin?",
      "delay": 0
    },
    {
      "order": 4,
      "type": "interactive",
      "content_sid": "HX_TEMPLATE_ID_FROM_TWILIO",
      "content": "Ready to begin?",
      "delay": 0
    }
  ],

  "demographic_flow": {},

  "transition_message": "Great! Let's begin with the first question.\n\nYou can respond in English using text 📝 or voice messages 🎤"
}
```

**Create:** `surveys/armenia_survey_2025`

```json
{
  "completion_message": "Thank you for completing this survey! Your responses will be carefully reviewed and synthesized to inform the agenda for our next workshop. We look forward to continuing this important dialogue with you. 🙏",

  "questions": [
    {
      "text": "Since July 1st, what significant changes have you observed in the Armenia-Azerbaijan context? These could be political, social, economic, or cultural developments that you believe are important for our work.",
      "type": "open_ended"
    },
    {
      "text": "Thinking about the changes you've observed, what opportunities do you see emerging for normalization and peacebuilding between Armenia and Azerbaijan? What doors might be opening?",
      "type": "open_ended"
    },
    {
      "text": "What risks or challenges do these recent changes bring to the normalization process? What concerns you most about the current trajectory?",
      "type": "open_ended"
    },
    {
      "text": "Beyond specific events, what broader positive and negative trends are you noticing within your society and across the region? This could include shifts in public mood, narratives, or attitudes toward peace and the 'other.'",
      "type": "open_ended"
    },
    {
      "text": "As we prepare for the next dialogue workshop, what topics or questions would be most valuable for the group to discuss? What would make the best use of our time together?",
      "type": "open_ended"
    }
  ]
}
```

#### **Task 1.4: Heroku Deployment (30 min)**

```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/armenia-survey"

# 1. Initialize git (if not already)
git init
git add -A
git commit -m "Initial Armenia survey setup - 0 demographics, 5 questions, English"

# 2. Create Heroku app
heroku create un-gim-survey-bot-armenia

# 3. Add git remote
git remote add heroku https://git.heroku.com/un-gim-survey-bot-armenia.git

# 4. Set ALL environment variables (get from Syria)
cd ../syria-survey
heroku config -a un-gim-survey-bot | grep "=" > ../armenia_env.txt
cd ../armenia-survey

# Set each one (copy values from armenia_env.txt):
heroku config:set ANTHROPIC_API_KEY=your-anthropic-key -a un-gim-survey-bot-armenia
heroku config:set OPENAI_API_KEY=your-openai-key -a un-gim-survey-bot-armenia
heroku config:set TWILIO_ACCOUNT_SID=your-twilio-sid -a un-gim-survey-bot-armenia
heroku config:set TWILIO_AUTH_TOKEN=... -a un-gim-survey-bot-armenia
heroku config:set TWILIO_NUMBER=+14155238886 -a un-gim-survey-bot-armenia
heroku config:set TWILIO_MESSAGING_SERVICE_SID=MG25a9ae7315af2c3547eac6d6ffa5f6fa -a un-gim-survey-bot-armenia
heroku config:set FIREBASE_CREDENTIALS_PATH=yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json -a un-gim-survey-bot-armenia
heroku config:set FIREBASE_STORAGE_BUCKET=yemeni-youth-engagement.firebasestorage.app -a un-gim-survey-bot-armenia

# 5. Deploy
git push heroku main

# 6. Monitor deployment
heroku logs --tail -a un-gim-survey-bot-armenia
```

#### **Task 1.5: Testing (30 min)**

```bash
# 1. Delete test user
cd ..
python3 delete_test_user.py
# Enter phone: +358XXXXXXXXX (your test number)

# 2. Send "Hello" to +358454901787 on WhatsApp

# 3. Verify flow:
# - Welcome sequence (5 messages)
# - Consent button appears
# - Click "Yes, please"
# - NO demographics (should skip directly to survey)
# - Transition message appears
# - First survey question appears
# - Answer all 5 questions (mix text + voice)
# - Completion message appears

# 4. Check data
# Open browser: https://un-gim-survey-bot-armenia-[xxxxx].herokuapp.com/list-survey-data?event_id=armenia_survey_2025

# 5. Verify in Firestore
# Check: armenia_users collection has your data
# Check: armenia_responses collection has responses
# Check: syria_users is UNCHANGED (data isolation!)
```

---

### **PHASE 2: GUINEA-BISSAU SURVEY (3-4 hours)**

**Goal:** Deploy Guinea-Bissau survey with 10 demographics, 8 questions, Portuguese language

#### **Task 2.1: Purchase Phone Number (15 min)**

```bash
# 1. Go to Twilio Console → Phone Numbers → Buy a Number
# 2. Search for Finnish numbers (+358)
# 3. Filter: WhatsApp enabled
# 4. Purchase number
# 5. Note number (e.g., +358XXXXXXXX)
```

#### **Task 2.2: Code Customization (2-3 hours)**

**File:** `guinea-bissau-survey/app/main.py`

**Change 1 - Expand Demographics to 10 Fields:**

Current hardcoded fields (Line ~570):
```python
'demographics': {
    'gender': '',
    'org_affiliation': '',
    'region_work': ''
}
```

Update to:
```python
'demographics': {
    'age': '',
    'gender': '',
    'education': '',
    'religion': '',
    'role': '',
    'organization': '',  # ← Text input (not button)
    'region': '',
    'experience': '',
    'networks': ''
}
```

**Change 2 - Handle Text Input for Organization (new logic):**

In `handle_demographic_response()` function, add special case:
```python
elif field == 'organization':
    # This is text input, not a button
    demographics['organization'] = message  # Store whatever user typed
    next_field = 'region'
    # Send next template (region buttons)
```

**Change 3 - Expand Demographic Flow (Line ~902-926):**

Update the field progression:
```python
if field == 'age':
    next_field = 'gender'
elif field == 'gender':
    next_field = 'education'
elif field == 'education':
    next_field = 'religion'
elif field == 'religion':
    next_field = 'role'
elif field == 'role':
    next_field = 'organization'
elif field == 'organization':
    next_field = 'region'
elif field == 'region':
    next_field = 'experience'
elif field == 'experience':
    next_field = 'networks'
elif field == 'networks':
    # Last demographic - start survey
    # ... existing completion logic
```

**Change 4 - Add Portuguese Buttons (Line ~121):**
```python
universal_yes = ["yes", "yes please", "sim", "sim por favor"]
universal_no = ["no", "no thank you", "não", "não obrigado"]
```

**File:** `guinea-bissau-survey/core/config.py`

**Update Phone Mapping (Line ~72):**
```python
PHONE_TO_EVENT_MAP = {
    "whatsapp:+358454903164": "syria_survey_2025",
    "whatsapp:+358454901787": "armenia_survey_2025",
    "whatsapp:+358XXXXXXXX": "guinea_bissau_survey_2025",  # ← Add purchased number
}
```

#### **Task 2.3: Twilio Configuration (1-2 hours)**

**Create 11 Content Templates (Portuguese):**

1. Consent button
2. Age (buttons: Under 25, 25-34, 35-44, 45-54, 55+)
3. Gender (buttons: Female, Male, Prefer not to answer)
4. Education (buttons: No schooling, Primary, Secondary, Technical, Higher)
5. Religion (buttons: Islam, Catholic, Protestant, Animist, Other, Prefer not to answer)
6. Role (buttons: Local mediator, ERD member, Traditional leader, Religious leader, Journalist, NGO/CSO, Other)
7. ⚠️ Organization - **TEXT MESSAGE** (not template): "Please type your organization name"
8. Region (buttons: Bissau, Biombo, Cacheu, Oio, Gabú, Quinara, Tombali, Bafatá, Other)
9. Experience (buttons: <1 year, 1-3 years, 4-6 years, 6+ years)
10. Networks (buttons: Yes, No, Occasionally)

**Note all 10 button template IDs** (organization doesn't need template - it's text input)

#### **Task 2.4: Firestore Configuration (30 min)**

Create `events/guinea_bissau_survey_2025` with:
- 5 welcome messages (Portuguese)
- 10 demographic_flow entries (9 interactive + 1 text for organization)
- transition_message (Portuguese)

Create `surveys/guinea_bissau_survey_2025` with:
- 8 questions (from script)
- completion_message (Portuguese)

#### **Task 2.5: Deploy & Test** (Similar to Armenia)

---

## 🔐 **CREDENTIALS YOU'LL NEED**

**All available in:** `documentation/CREDENTIALS_AND_ACCESS.md`

**Quick Access:**
```bash
# Get Syria credentials (use as template)
cd syria-survey
heroku config -a un-gim-survey-bot
```

**Critical Credentials:**
- Anthropic API Key: `[REDACTED - Get from Heroku config]`
- OpenAI API Key: [Get from Syria heroku config]
- Twilio Account SID: `[REDACTED - Get from Heroku config]`
- Twilio Auth Token: [Get from Syria heroku config]
- Firebase Credentials: `yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`

---

## ⚠️ **CRITICAL WARNINGS**

### **DO NOT Modify syria-survey/**
- Syria is **LIVE in production**
- Real participants may be using it
- Only modify armenia-survey/ and guinea-bissau-survey/

### **Always Pass event_id**
- Every function must receive `event_id` as parameter
- Never use hardcoded event references
- This was the cause of major bugs (fixed in v39-v41)

### **Test Thoroughly Before Going Live**
- Delete test user before each test
- Complete full survey end-to-end
- Verify data appears in correct collections
- Check audio playback works
- Verify translations work (or fallback gracefully)

---

## ✅ **SUCCESS CHECKLIST**

### **Armenia Survey Complete:**
- [ ] Code customized (demographics skipped)
- [ ] Heroku app created: un-gim-survey-bot-armenia
- [ ] Twilio template created (consent button)
- [ ] Twilio webhook configured
- [ ] Firestore events/armenia_survey_2025 created
- [ ] Firestore surveys/armenia_survey_2025 created (5 questions)
- [ ] Environment variables set
- [ ] Deployed to Heroku
- [ ] Tested end-to-end successfully
- [ ] Data appears in armenia_users collection
- [ ] HTML endpoint works
- [ ] CSV download works
- [ ] No demographics appear (correct behavior)

### **Guinea-Bissau Survey Complete:**
- [ ] Phone number purchased
- [ ] Code customized (10 demographics, 8 questions)
- [ ] Heroku app created: un-gim-survey-bot-guinea
- [ ] 10 Twilio templates created (9 buttons + organization text)
- [ ] Twilio webhook configured
- [ ] Firestore events/guinea_bissau_survey_2025 created
- [ ] Firestore surveys/guinea_bissau_survey_2025 created (8 questions)
- [ ] Environment variables set
- [ ] Deployed to Heroku
- [ ] Tested end-to-end successfully
- [ ] All 10 demographics captured
- [ ] Organization text input works
- [ ] Data appears in guinea_bissau_users collection
- [ ] HTML endpoint works
- [ ] CSV download works

### **Final Verification:**
- [ ] All 3 surveys operational
- [ ] Data isolation verified (Syria data ≠ Armenia data ≠ Guinea data)
- [ ] All HTML endpoints working
- [ ] All CSV exports working
- [ ] Audio playback working for all 3
- [ ] Translations working (or fallback gracefully)

---

## 🆘 **IF YOU GET STUCK**

### **Common Issues:**

**"Button clicks don't work"**
→ Check `is_button_response()` function
→ Verify button text matches exactly (case-sensitive for non-Latin)
→ Check logs for "🔍 Button detection" messages

**"Questions don't appear"**
→ Verify `surveys/{event_id}` exists in Firestore
→ Check `questions` array is populated
→ Check logs for "No survey questions found"

**"ImportError: cannot import CURRENT_EVENT_ID"**
→ This was fixed in v39
→ All functions should receive `event_id` as parameter
→ Check function signatures include `event_id: str`

**"Data going to wrong collection"**
→ Check logs for "📦 Using collections" message
→ Verify phone number in PHONE_TO_EVENT_MAP is correct
→ Verify To parameter format: "whatsapp:+358..."

**"Translation fails"**
→ Check API keys are set: `heroku config | grep API_KEY`
→ System will fallback to original text (this is OK)
→ Check logs for actual error message

### **Where to Look:**

**For routing issues:**
- Check: `core/config.py` (phone mapping)
- Check: Logs for "📞 Message from ... to ... → Event:"

**For button issues:**
- Check: `app/main.py` - `is_button_response()` function
- Check: Logs for "🔍 Button detection" messages

**For demographic issues:**
- Check: `app/main.py` - `handle_demographic_response()` function
- Check: Firestore `events/{event_id}/demographic_flow`

**For survey flow issues:**
- Check: `services/survey_manager.py`
- Check: Firestore `surveys/{event_id}/questions`

---

## 📖 **REFERENCE: SYRIA CODEBASE**

**Syria survey is your working reference** - when in doubt, check how Syria does it!

**Key Files:**
- `syria-survey/app/main.py` - Working webhook handler
- `syria-survey/core/config.py` - Working configuration
- `syria-survey/services/survey_manager.py` - Working survey logic

**Syria Works Perfectly:**
- ✅ Button detection (Arabic)
- ✅ 3 demographics
- ✅ 6 survey questions
- ✅ Voice + text processing
- ✅ Data export

**Use Syria as template** - copy patterns that work!

---

## 🎓 **KEY LEARNINGS**

From Syria deployment (v39-v46), we learned:

1. **Always pass event_id** - Never use globals
2. **Store messages in Firestore** - Keep code language-agnostic
3. **Use UTF-8 byte logging** - Essential for Arabic/special characters debugging
4. **Fallback to original text** - Better than "Translation failed"
5. **Comprehensive logging** - Makes debugging 10x easier
6. **Test with clean state** - Use delete_test_user.py before each test
7. **Monitor in real-time** - Watch logs during testing

---

## 📞 **GETTING HELP**

**Documentation:**
- System overview: `SYSTEM_ARCHITECTURE.md`
- Credentials: `CREDENTIALS_AND_ACCESS.md`
- Code guide: `CODE_STRUCTURE_GUIDE.md` (this file)
- Quick start: `QUICK_START.md`

**Consoles:**
- Heroku: https://dashboard.heroku.com
- Firebase: https://console.firebase.google.com/project/yemeni-youth-engagement
- Twilio: https://console.twilio.com

**Logs:**
```bash
heroku logs --tail -a un-gim-survey-bot-armenia
heroku logs --tail -a un-gim-survey-bot-guinea
```

---

## 🎯 **FINAL DELIVERABLES**

When you're done, you should have:

1. ✅ **Armenia survey LIVE:**
   - Heroku app: un-gim-survey-bot-armenia
   - Phone: +358454901787
   - Data URL: https://un-gim-survey-bot-armenia-[xxxxx].herokuapp.com/list-survey-data?event_id=armenia_survey_2025

2. ✅ **Guinea-Bissau survey LIVE:**
   - Heroku app: un-gim-survey-bot-guinea
   - Phone: +358XXXXXXXX
   - Data URL: https://un-gim-survey-bot-guinea-[xxxxx].herokuapp.com/list-survey-data?event_id=guinea_bissau_survey_2025

3. ✅ **All 3 surveys operational:**
   - Syria unchanged and working
   - Armenia tested and working
   - Guinea-Bissau tested and working
   - Complete data isolation verified

4. ✅ **Documentation updated:**
   - Add Armenia/Guinea deployment details to survey READMEs
   - Note any issues encountered
   - Update deployment versions

---

**Created:** October 20, 2025
**Status:** Ready for Armenia & Guinea-Bissau deployment
**Estimated Time:** 5-7 hours total
**Start with:** Armenia (simpler), then Guinea-Bissau (more complex)

**Good luck! Syria is your reference - when in doubt, check how Syria does it.** 🚀
