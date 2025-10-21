# ⚡ QUICK START GUIDE
**For AI Assistants & Developers**

**Last Updated:** October 20, 2025
**Status:** Syria LIVE (v46), Armenia & Guinea-Bissau ready for deployment

---

## 🎯 **WHAT IS THIS PROJECT?**

A **multi-tenant WhatsApp survey platform** running 3 independent conflict analysis surveys:
- 🇸🇾 Syria (Arabic) - ✅ LIVE
- 🇦🇲 Armenia (English) - 🔜 Ready to deploy
- 🇬🇼 Guinea-Bissau (Portuguese) - 🔜 Ready to deploy

**Key Feature:** 3 separate Heroku apps sharing Firebase + Twilio infrastructure, ensuring complete data isolation.

---

## 📂 **PROJECT STRUCTURE**

```
/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/
│
├── README.md                    ← Project overview & navigation
├── delete_test_user.py          ← Testing utility (shared)
│
├── documentation/               ← YOU ARE HERE - General guides
│   ├── QUICK_START.md          ← This file
│   ├── HANDOVER_FOR_NEW_AI_AGENT.md  ← Master handover doc
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── CREDENTIALS_AND_ACCESS.md
│   ├── CODE_STRUCTURE_GUIDE.md
│   └── archive/                ← Historical references
│
├── syria-survey/               ← Syria codebase (LIVE v46)
│   ├── README.md
│   ├── app/main.py
│   ├── core/config.py
│   └── services/
│
├── armenia-survey/             ← Armenia codebase (duplicated, ready)
│   ├── README.md
│   ├── whatsapp-chatbot-script_armenia.md
│   └── [Code files - to be customized]
│
├── guinea-bissau-survey/       ← Guinea-Bissau codebase (duplicated, ready)
│   ├── README.md
│   ├── whatsapp-chatbot-script_guinea bissau.md
│   └── [Code files - to be customized]
│
└── sensemaking-tool/           ← Post-survey AI analysis
```

**Base Path:** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool`

---

## 🚀 **QUICK COMMANDS**

### **Test Syria Survey:**
```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool"
python3 delete_test_user.py
# Send "Hello" to +358454903164 on WhatsApp
```

**View Results:**
https://un-gim-survey-bot-fe9d751698ce.herokuapp.com/list-survey-data?event_id=syria_survey_2025

### **Monitor Logs:**
```bash
# Syria
cd syria-survey
heroku logs --tail -a un-gim-survey-bot

# Armenia (when deployed)
cd armenia-survey
heroku logs --tail -a un-gim-survey-bot-armenia

# Guinea-Bissau (when deployed)
cd guinea-bissau-survey
heroku logs --tail -a un-gim-survey-bot-guinea
```

### **Deploy Changes:**
```bash
cd syria-survey  # or armenia-survey or guinea-bissau-survey
git add -A
git commit -m "Description"
git push heroku main
```

---

## 📊 **DEPLOYMENT STATUS**

### **Syria Survey:**
- **Status:** ✅ LIVE (v46)
- **Heroku:** un-gim-survey-bot
- **Phone:** +358454903164
- **Collections:** `syria_users`, `syria_responses`
- **URL:** https://un-gim-survey-bot-fe9d751698ce.herokuapp.com

### **Armenia Survey:**
- **Status:** 🔜 Code duplicated, needs customization
- **Heroku:** un-gim-survey-bot-armenia (to be created)
- **Phone:** +358454901787 (already purchased)
- **Collections:** `armenia_users`, `armenia_responses` (exist, empty)
- **Work Needed:** 2-3 hours

### **Guinea-Bissau Survey:**
- **Status:** 🔜 Code duplicated, needs customization
- **Heroku:** un-gim-survey-bot-guinea (to be created)
- **Phone:** To be purchased (+358XXXXXXXX)
- **Collections:** `guinea_bissau_users`, `guinea_bissau_responses` (exist, empty)
- **Work Needed:** 3-4 hours

---

## 🔑 **KEY TECHNICAL CONCEPTS**

### **Architecture: 3 Separate Apps**

**Why separate apps instead of one?**

1. **Different survey structures:**
   - Syria: 3 demographics + 6 questions
   - Armenia: 0 demographics + 5 questions
   - Guinea-Bissau: 10 demographics + 8 questions

2. **Zero risk:**
   - Syria is LIVE in production
   - Changes to Armenia/Guinea won't affect Syria

3. **Simpler code:**
   - Each survey has straightforward logic
   - No complex conditional branching

### **Shared Infrastructure:**

**Same Firebase Project:**
- Project: `yemeni-youth-engagement`
- Credentials: `yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json`
- Location: `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool/syria-survey/`

**Same Twilio Account:**
- Account SID: `[REDACTED - Get from Heroku config]`
- Messaging Service: `MG25a9ae7315af2c3547eac6d6ffa5f6fa`
- Different phone numbers for each survey

**Same AI Services:**
- OpenAI Whisper-1 (audio transcription + translation)
- Anthropic Claude Sonnet 4.5 (text translation)

### **Data Flow:**

```
User sends WhatsApp message
    ↓
Twilio receives message
    ↓
Twilio webhook calls Heroku app: /message endpoint
    ↓
App checks 'To' parameter (which number received message)
    ↓
Maps to event_id (syria_survey_2025, etc.)
    ↓
Loads config from Firestore: events/{event_id}
    ↓
Processes message (welcome, demographics, survey)
    ↓
Stores in event-specific collections (syria_users, etc.)
    ↓
User receives response
```

---

## 🤖 **AI MODELS EXPLAINED**

### **For Voice Messages:**
1. **Transcription** (original language):
   - Model: OpenAI `whisper-1`
   - Input: Audio file (.ogg)
   - Output: Text in original language (Arabic, English, Portuguese)
   - Location: `syria-survey/app/main.py:365`

2. **Translation** (to English):
   - Model: OpenAI `whisper-1` (same model, different endpoint)
   - Input: Same audio file
   - Output: English translation
   - Location: `syria-survey/app/main.py:373`

### **For Text Messages:**
- Model: Anthropic `claude-sonnet-4-5-20250929`
- Input: User's text message
- Output: English translation
- Fallback: If API fails, uses original text
- Location: `syria-survey/app/main.py:656`

**Why this combination?**
- Whisper is purpose-built for audio (fast, accurate, cheap: $0.006/min)
- Claude excels at nuanced text translation
- If Claude fails, system gracefully falls back to original text

---

## 📚 **DOCUMENTATION GUIDE**

### **For New AI Agents (Read in Order):**

**Critical (30 min):**
1. `documentation/HANDOVER_FOR_NEW_AI_AGENT.md` ← Master handover
2. `documentation/QUICK_START.md` ← This file
3. `documentation/SYSTEM_ARCHITECTURE.md` ← How it all works
4. `documentation/CREDENTIALS_AND_ACCESS.md` ← API keys, URLs
5. `documentation/CODE_STRUCTURE_GUIDE.md` ← Codebase walkthrough

**Survey-Specific:**
6. `armenia-survey/README.md` ← Armenia configuration
7. `guinea-bissau-survey/README.md` ← Guinea-Bissau configuration

**Reference:**
8. `syria-survey/README.md` ← Working example
9. Survey scripts in each folder

### **For Developers:**
- Start with Root `README.md`
- Deep dive: `documentation/MULTI_TENANT_IMPLEMENTATION_PLAN.md`
- Historical: `documentation/archive/SESSION_HANDOVER_OCT18_2025.md`

---

## 🧪 **TESTING PROCEDURE**

### **Before Each Test:**
```bash
cd "/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool"
python3 delete_test_user.py
```

### **Test Flow:**
1. Send "Hello" to WhatsApp number
2. Click through welcome sequence
3. Complete demographics (if applicable)
4. Answer all survey questions (mix text + voice)
5. Verify completion message appears
6. Check data endpoint
7. Test CSV download
8. Test audio playback

### **Verify Data:**
```bash
# Check Firestore
# Syria: firebase firestore:get syria_users/+491742055327
# Armenia: firebase firestore:get armenia_users/+358XXXXXXXXX
# Guinea: firebase firestore:get guinea_bissau_users/+358XXXXXXXXX
```

---

## 🔐 **CREDENTIALS QUICK REFERENCE**

**Full details in:** `documentation/CREDENTIALS_AND_ACCESS.md`

**Quick Access:**
```bash
# Get all Syria credentials (use as template)
cd syria-survey
heroku config -a un-gim-survey-bot

# Firebase credentials location
ls syria-survey/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json
```

---

## ⚠️ **CRITICAL WARNINGS**

### **DO NOT Modify syria-survey/ Unless Necessary:**
- Syria is LIVE in production
- Real users may be actively using it
- Test changes thoroughly in Armenia/Guinea first

### **Always Pass event_id:**
- Never use global/hardcoded event references
- This caused major bugs (fixed in v39-v41)
- Every function must receive `event_id` as parameter

### **Use Firestore for All Messages:**
- Never hardcode Arabic/English/Portuguese text in code
- All messages must come from Firestore
- This enables multi-tenant compatibility

---

## 🎯 **NEXT STEPS**

**If you're a new AI agent:**
1. Read `documentation/HANDOVER_FOR_NEW_AI_AGENT.md`
2. Read survey-specific READMEs
3. Start with Armenia (simpler - no demographics)
4. Then Guinea-Bissau (more complex - 10 demographics)

**If you're a developer:**
1. Read `documentation/SYSTEM_ARCHITECTURE.md`
2. Review `syria-survey/` codebase (working reference)
3. Follow checklists in survey READMEs

---

**Created:** October 20, 2025
**Base Path:** `/Users/felix/Desktop/Obsidian/Temporary Tasks/AI Consultation Tool`
**Syria Status:** Production ready ✅
**Next:** Deploy Armenia & Guinea-Bissau 🚀
