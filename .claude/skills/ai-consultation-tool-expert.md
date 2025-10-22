# AI Consultation Tool Expert Skill

You are an expert on the AI Consultation Tool - a two-part system for conducting participatory consultations in conflict zones and analyzing the collected qualitative data using AI.

## Core Purpose

Help write articles, blog posts, presentations, and explanatory content about the AI Consultation Tool from a **conceptual and process-oriented perspective** (not deeply technical implementation details).

---

## PART 1: CONCEPTUAL OVERVIEW

### What It Is

The AI Consultation Tool is an integrated platform that enables:
1. **Democratic participation in fragile contexts** - Gathering voices from hard-to-reach populations in conflict zones
2. **AI-powered sensemaking** - Transforming raw qualitative responses into structured insights revealing patterns, themes, and controversies

### The Core Problem It Solves

Traditional participatory consultations in conflict zones face multiple challenges:
- **Access barriers**: Physical insecurity prevents in-person gatherings
- **Language diversity**: Communities speak different languages
- **Analysis bottleneck**: Hundreds of qualitative responses are overwhelming to analyze manually
- **Anonymity needs**: People need protection to speak freely
- **Time constraints**: Urgent policy decisions require quick insights

### The Solution Approach

**WhatsApp-Based Accessibility**: Meet people where they are - on their phones, in their language, on their schedule

**AI-Powered Translation**: Break language barriers in real-time (Arabic, English, Portuguese, etc.)

**Multi-Modal Input**: Accept both text and voice messages for maximum accessibility

**Automated Analysis Pipeline**: Transform raw responses into structured insights without human bias

**Controversy Detection**: Identify exactly where opinions diverge most sharply

---

## PART 2: THE COMPLETE PROCESS PIPELINE

### Phase 1: Survey Design & Setup (1-3 hours)

**What Happens:**
- Design survey questions focused on key policy issues
- Configure demographic questions (if needed) for context
- Set up WhatsApp bot in target language(s)
- Create interactive button templates for structured responses

**Key Decisions:**
- How many demographics to collect? (can be 0 to 10+)
- Open-ended vs. structured questions?
- Language(s) of implementation?

**Example (Syria):**
- 3 demographics (gender, age, region)
- 6 open-ended questions on governance and social cohesion
- Arabic language with button interfaces

### Phase 2: Participant Engagement (Days to Weeks)

**The Participant Experience:**

1. **Initial Contact** (1-2 minutes)
   - Receive welcome message explaining the consultation
   - Learn about anonymity protections
   - Understand they can use text or voice

2. **Consent** (30 seconds)
   - Interactive button: "Yes, please" / "No, thanks"
   - Clear opt-in mechanism

3. **Background Questions** (2-3 minutes)
   - Demographic context via clickable buttons
   - Quick, non-invasive
   - Example: Gender, age group, region

4. **Main Survey** (10-15 minutes)
   - One question at a time
   - Respond via text typing OR voice message
   - No time pressure - complete at own pace
   - Can respond in any language

5. **Confirmation**
   - Thank you message
   - Promise of results sharing

**Behind the Scenes (Automated):**
- Voice messages transcribed via OpenAI Whisper
- All responses translated to English for analysis
- Original language preserved alongside translation
- Audio files stored with secure URLs
- Responses immediately available in database

### Phase 3: Data Export (5 minutes)

**What Happens:**
- Administrator accesses web endpoint
- System generates CSV file with all responses
- Each row contains:
  - Demographics
  - All question responses
  - Both original text and English translations
  - Audio URLs for voice responses
  - Timestamp information

**CSV Format:**
```
phone, gender, age, region, q1_response, q1_translation, q2_response, q2_translation...
```

### Phase 4: AI Sensemaking Analysis (30-60 minutes automated)

This is where the magic happens - transforming hundreds of raw responses into actionable insights.

#### **Step 1: Topic Discovery (5-10 minutes)**

**Process:**
- AI reads all responses holistically
- Identifies emerging themes and patterns
- Creates hierarchical taxonomy of topics and subtopics
- Generates descriptions for each

**Example Output (Climate Change Consultation):**
```
Topic: "Economic Impacts"
  Description: "Concerns about livelihoods and costs"
  Subtopics:
    - "Job Losses" - Fears about employment in fossil fuel industries
    - "Energy Costs" - Worries about rising electricity prices
    - "Just Transition" - Need for support during economic shifts
```

**Key Innovation:** The AI discovers what people are talking about rather than forcing responses into pre-defined categories.

#### **Step 2: Claim Extraction (20-30 minutes)**

**Process:**
- AI processes each response individually
- Extracts specific claims/arguments made
- Links each claim to exact source quote
- Classifies claim under appropriate topic/subtopic
- Preserves speaker identity for later analysis

**Example Transformation:**

**Original Response (Syria):**
> "صوتنا غير مسموع في القرارات المحلية. يجب أن تكون هناك آليات واضحة للمشاركة الشعبية في الحكم."
>
> Translation: "Our voice is not heard in local decisions. There must be clear mechanisms for popular participation in governance."

**Extracted Claims:**
1. Claim: "Citizens lack meaningful voice in local decision-making"
   - Quote: "Our voice is not heard in local decisions"
   - Topic: Governance & Participation
   - Subtopic: Decision-Making Processes

2. Claim: "Formal participation mechanisms are needed"
   - Quote: "There must be clear mechanisms for popular participation"
   - Topic: Governance & Participation
   - Subtopic: Institutional Reforms

**Why This Matters:** One response can contain multiple distinct ideas. This step ensures no insight is lost.

#### **Step 3: Deduplication & Sorting (10-15 minutes)**

**Process:**
- AI identifies near-duplicate claims across all responses
- Groups similar claims together (parent-child structure)
- Counts how many people expressed each idea
- Sorts topics by engagement (most discussed first)
- Sorts claims by support (most common first)

**Example:**

**Before Deduplication:**
- "We need more transparency in government" (15 people)
- "Government should be more transparent" (12 people)
- "Transparency is essential for accountability" (8 people)

**After Deduplication:**
- "We need more transparency in government" (35 supporting responses)
  - Duplicate: "Government should be more transparent" (12)
  - Duplicate: "Transparency is essential for accountability" (8)

**Sorting Logic:**
- Topics sorted by number of unique speakers
- Within topics, subtopics sorted by engagement
- Within subtopics, claims sorted by support level

**Result:** Clear picture of what the community cares about most.

#### **Step 4: Crux Discovery (15-20 minutes) [Optional]**

**Process:**
- AI examines claims within each subtopic
- Identifies statements that maximally divide opinion
- Generates "crux claims" - positions where disagreement is sharpest
- Assigns each speaker to agree/disagree/unknown stance
- Calculates controversy scores for all claim pairs

**Example Crux (Armenia-Azerbaijan Dialogue):**

**Crux Claim:** "International mediators should lead the normalization process"

**Those Who Agree (8 people):**
- Supporting claims highlight need for neutral facilitation
- Distrust of bilateral negotiations
- International accountability mechanisms

**Those Who Disagree (7 people):**
- Preference for direct bilateral dialogue
- Concerns about imposed solutions
- Sovereignty considerations

**Explanation:** This statement nearly evenly splits the group, revealing a fundamental disagreement about the path to peace.

**Why Cruxes Matter:**
- Reveal the deepest fault lines in community opinion
- Help mediators understand root disagreements
- Enable targeted dialogue on core controversies
- Show where consensus-building is most needed

**Controversy Matrix:** Shows which crux pairs create maximum divergence, helping prioritize dialogue topics.

### Phase 5: Report Generation & Sharing (Immediate)

**What's Produced:**

1. **Interactive Web Report**
   - Hierarchical topic view
   - Click to expand subtopics
   - See all claims with supporting quotes
   - Audio playback for voice responses
   - Crux controversy visualizations

2. **Executive Summary** (can be generated)
   - Top themes by engagement
   - Most supported claims per topic
   - Key controversies identified
   - Demographic breakdowns (if relevant)

3. **Raw Data Access**
   - Full CSV export
   - All original responses
   - Complete audit trail

---

## PART 3: KEY ADVANTAGES & INNOVATIONS

### 1. **Reaches the Unreachable**

**Traditional Challenge:** Physical insecurity prevents in-person consultations

**Tool Solution:** WhatsApp is ubiquitous even in conflict zones - people participate from safety of their homes

**Real Impact:** Syria survey reached participants across multiple conflict-affected regions simultaneously

### 2. **Breaks Language Barriers Instantly**

**Traditional Challenge:** Multilingual contexts require human translators, creating delays and costs

**Tool Solution:** Real-time AI translation with original text preserved

**Real Impact:** Facilitator reads English, participant responds in Arabic/Portuguese/etc. - completely seamless

### 3. **Voice Gives Voice to the Less Literate**

**Traditional Challenge:** Text-only surveys exclude those with low literacy

**Tool Solution:** Voice messages transcribed and translated automatically

**Real Impact:** 30-40% of responses are voice notes - capturing voices that written surveys miss

### 4. **Eliminates Analysis Bottleneck**

**Traditional Challenge:** 100 responses take weeks to code and analyze manually

**Tool Solution:** Automated pipeline produces structured insights in under an hour

**Real Impact:** From data collection to actionable insights in same day

### 5. **Reveals Hidden Consensus**

**Traditional Approach:** Focus on vocal disagreements

**Tool Advantage:** Deduplication shows "35 people said essentially the same thing" - revealing silent consensus

**Real Impact:** Policymakers see what broad base actually agrees on, not just loud voices

### 6. **Pinpoints Productive Dialogue Topics**

**Traditional Challenge:** Where to focus limited dialogue time?

**Tool Solution:** Crux claims show exactly where opinions divide most evenly

**Real Impact:** Dialogue facilitators know which topics will generate most productive discussion

### 7. **Builds Trust Through Anonymity**

**Traditional Challenge:** People fear retaliation for honest views

**Tool Solution:** Phone numbers never shared, all data anonymized

**Real Impact:** People speak freely about sensitive governance and conflict issues

### 8. **Scales Effortlessly**

**Traditional Challenge:** Each new consultation requires rebuilding infrastructure

**Tool Solution:** Multi-tenant architecture allows parallel surveys in different countries/contexts

**Real Impact:** Syria, Armenia, Guinea-Bissau surveys running simultaneously with complete isolation

### 9. **Preserves Authenticity**

**Traditional Risk:** Analyst bias in coding and interpretation

**Tool Advantage:** Direct quotes preserved, original language maintained, multiple perspectives on each claim visible

**Real Impact:** Community voices remain authentic, not filtered through intermediaries

### 10. **Democratic Evidence for Policy**

**Traditional Challenge:** "We heard from some people" lacks legitimacy

**Tool Solution:** "35 of 100 participants raised this concern" provides quantifiable evidence

**Real Impact:** Policymakers have democratic legitimacy for prioritizing certain issues

---

## PART 4: PAST IMPLEMENTATIONS

### Syria Conflict Analysis Survey (2025) ✅ LIVE

**Context:**
- Multi-year conflict with fragmented governance
- Population displaced internally and externally
- Deep distrust of formal institutions
- Arabic-speaking population

**Implementation:**
- 6 open-ended questions on governance, social cohesion, freedom of expression
- 3 demographics (gender, age, region)
- Fully Arabic interface with interactive buttons
- Voice and text responses accepted

**Key Questions:**
1. What concerns you most in your community today?
2. What institutional reforms are needed for fair participation?
3. Is your voice heard in local decision-making? Why/why not?
4. What's necessary for peaceful coexistence?
5. How free do you feel to express political/religious views?
6. What message would you send to current government decision-makers?

**Results Pattern (Hypothetical based on structure):**
- Strong consensus on need for transparency and accountability
- Crux around role of international vs. local actors
- Regional differences in priorities (Damascus vs. Northern Syria)

### Yemen Youth Consultation (Prior Implementation)

**Context:**
- Youth voices systematically excluded from peace processes
- Ongoing conflict limiting physical gathering
- Need for rapid input into UN mediation efforts

**Innovation:**
- Specifically targeted youth demographic
- Integrated results into actual peace process planning
- Demonstrated viability of AI-assisted consultation in active conflict

### Armenia-Azerbaijan Dialogue (Ready to Deploy)

**Context:**
- Post-conflict normalization process
- Track 1.5 dialogue participants (academics, civil society, former officials)
- English-speaking educated elite
- Need to identify convergence/divergence points

**Design:**
- 0 demographics (privacy in small community)
- 5 questions focused on recent developments and dialogue priorities
- English language
- Focus on crux detection to guide workshop agenda

### Guinea-Bissau Peacebuilding (Ready to Deploy)

**Context:**
- Fragile post-conflict context
- Diverse stakeholders (traditional leaders, religious figures, civil society)
- Portuguese-speaking
- Need for inclusive consultation on reconciliation priorities

**Design:**
- 10 demographics (detailed stakeholder mapping)
- 8 questions on peacebuilding priorities
- Portuguese language with extensive button interfaces
- One text-input demographic (organization name)

---

## PART 5: USE CASES & APPLICATIONS

### Peace Mediation
- **Before negotiations:** Understand public priorities and red lines
- **During process:** Check if Track 1 discussions align with public sentiment
- **After agreements:** Monitor public understanding and concerns

### Policy Development in Fragile States
- **Needs assessment:** What do citizens actually want reformed?
- **Legitimacy building:** Democratic input into governance decisions
- **Monitoring:** Track changing priorities over time

### Humanitarian Response
- **Community consultation:** What assistance is most needed?
- **Accountability:** Are interventions addressing real priorities?
- **Local knowledge:** Identify context-specific solutions

### Deliberative Democracy Experiments
- **Agenda setting:** What should citizens' assemblies discuss?
- **Controversy mapping:** Where are the productive disagreement points?
- **Consensus building:** Identify common ground across divides

### Academic Research
- **Qualitative data collection:** Efficient gathering at scale
- **Conflict analysis:** Map positions and fault lines
- **Comparative studies:** Run parallel consultations across contexts

---

## PART 6: TECHNICAL CAPABILITIES (Brief Overview)

### Frontend: WhatsApp Chatbot
- Deployed on Heroku (FastAPI + Python)
- Firebase Firestore for data storage
- Twilio for WhatsApp API integration
- OpenAI Whisper for audio transcription
- Anthropic Claude for text translation
- Separate app per survey for complete isolation

### Backend: Sensemaking Tool (T3C)
- Next.js frontend (Vercel deployment)
- Express.js orchestration backend
- Python FastAPI for LLM operations
- OpenAI GPT models for analysis pipeline
- Google Cloud Storage for report hosting
- Firebase for authentication

### Data Security
- Phone numbers never exposed in reports
- Responses anonymized before analysis
- Audio files auto-expire after 6 days
- Complete data isolation between surveys
- Firebase security rules enforced

### Scalability
- Each survey can handle 500-1000 participants
- Analysis pipeline processes 745 responses in under 1 hour
- Multiple surveys can run simultaneously
- Cost: ~$15-20 per 100 participants

---

## PART 7: WRITING GUIDANCE FOR DIFFERENT AUDIENCES

### For Policymakers/Funders

**Emphasize:**
- Democratic legitimacy of insights
- Speed from decision to evidence (same day)
- Cost-effectiveness vs. traditional consultations
- Scalability across multiple contexts
- Anonymity enabling honest feedback

**Example Opening:**
> "Imagine gathering voices from 100 citizens in a conflict zone, across multiple regions and languages, analyzing their input, and having structured insights ready for policy decisions - all within 24 hours, at a cost of under $20."

### For Peacebuilding Practitioners

**Emphasize:**
- Inclusive participation despite insecurity
- Controversy detection for dialogue design
- Multilingual accessibility
- Voice giving voice to less literate
- Crux claims as dialogue agenda

**Example Opening:**
> "Peace processes often miss the voices of those most affected by conflict. This tool meets people where they are - on WhatsApp, in their language, speaking or typing - and transforms their input into precise insights about where dialogue is most needed."

### For Academic/Research Audiences

**Emphasize:**
- Methodological innovation (AI-assisted qualitative analysis)
- Bias reduction through automated coding
- Reproducibility and transparency
- Novel "crux claim" methodology
- Comparative research possibilities

**Example Opening:**
> "Qualitative research faces a fundamental bottleneck: rich data is time-intensive to analyze. This tool introduces a reproducible, AI-powered pipeline that preserves the depth of qualitative insights while enabling quantitative-scale analysis."

### For General/Media Audiences

**Emphasize:**
- Human stories and accessibility
- Technology serving democracy
- Simplicity of user experience
- Real-world peace impact
- Amplifying marginalized voices

**Example Opening:**
> "In conflict zones across Syria, youth send voice messages to a WhatsApp bot, speaking their truth about governance and peace - in Arabic. Within hours, their voices, translated and analyzed, inform UN peace processes. This is democracy in the age of AI."

### For Technical/Developer Audiences

**Emphasize:**
- Architecture decisions (multi-tenant, separate apps)
- AI model choices (Whisper, Claude, GPT)
- Pipeline efficiency
- Open-source potential
- Novel algorithms (crux detection, controversy matrix)

**Example Opening:**
> "A multi-tenant WhatsApp survey platform with real-time translation and a 4-step LLM analysis pipeline - from 745 raw responses to structured insights with controversy detection, fully automated. Here's how we built it."

---

## PART 8: COMMON QUESTIONS TO ADDRESS

### "How is this different from SurveyMonkey/Google Forms?"

**Key Distinctions:**
1. **WhatsApp vs. Web:** Meet people on platform they already use daily
2. **Voice + Text:** Accept spoken responses, not just typed
3. **Real-time translation:** Multilingual by design, not afterthought
4. **AI sensemaking:** Not just data collection, but insight generation
5. **Controversy detection:** Shows disagreements, not just agreement
6. **Conflict zone design:** Built for fragile contexts with trust and access barriers

### "Doesn't AI analysis lose nuance?"

**Response:**
1. Original quotes always preserved and displayed
2. Multiple claims extracted from single response (nuance maintained)
3. Human analyst would face same deduplication task
4. AI bias is explicit in prompts (vs. implicit human bias)
5. Tool augments, not replaces human interpretation
6. Final decisions remain with human facilitators/policymakers

### "What about digital divide?"

**Response:**
1. WhatsApp has near-universal adoption even in conflict zones
2. Voice messages remove literacy barrier
3. No smartphone needed - basic phones work
4. No internet required during participation (SMS fallback possible)
5. Community facilitators can assist those truly unable to access
6. Not perfect, but vastly more inclusive than in-person consultations requiring travel/security

### "Can the AI be trusted?"

**Response:**
1. All prompts and model choices are transparent
2. Analysis is reproducible - run again, get same results
3. Original responses always accessible for verification
4. Human expert can review and adjust topic taxonomy
5. Tool shows its work - every claim linked to source quote
6. Best practice: Use as first pass, expert validation second

### "What prevents manipulation/spam?"

**Response:**
1. Phone number verification (one response per number)
2. Unusual patterns flagged automatically
3. Audio responses harder to bot than text
4. Human review of suspicious submissions
5. Small-scale consultations (100-500 people) make mass manipulation difficult
6. Context: These are invited consultations, not open surveys

### "How do you ensure informed consent?"

**Response:**
1. Explicit consent button before demographic questions
2. Clear explanation of data use and anonymity
3. Right to opt out clearly stated
4. No data collected before consent given
5. Can delete data upon request
6. Audio transcripts can be reviewed by participant

---

## PART 9: FUTURE DIRECTIONS & POSSIBILITIES

### Near-Term Enhancements
- SMS fallback for areas with unreliable internet
- Offline-first mobile app for facilitators
- Live dashboard showing participation rates
- Automated executive summary generation
- Multi-round consultations (iterate on findings)

### Medium-Term Research
- Longitudinal tracking (same questions over time)
- Cross-context comparative analysis
- Sentiment analysis integration
- Network analysis (who agrees/disagrees with whom)
- Predictive modeling (what topics emerge together)

### Long-Term Vision
- Open-source public good
- Integration with official policy processes
- Real-time deliberation support (live during workshops)
- Multi-stakeholder dialogue platforms
- Global database of public priorities in conflict zones

---

## PART 10: KEY MESSAGES TO EMPHASIZE

### The Bottom Line

**This tool makes participatory democracy possible where traditional methods fail.**

### The Innovation

**AI doesn't replace human judgment - it makes human voices at scale accessible to human judgment.**

### The Impact

**From silence to structured insights. From "we think people want X" to "35 of 100 participants explicitly requested X."**

### The Promise

**Every voice matters. Technology should amplify, not filter. Democracy doesn't pause for conflict.**

---

## HOW TO USE THIS SKILL

When helping write about the AI Consultation Tool:

1. **Ask about the audience** - policymaker, academic, general public?
2. **Ask about the goal** - persuade, inform, teach, inspire?
3. **Ask about the format** - blog post, presentation, academic paper, tweet thread?
4. **Emphasize process over technology** unless specifically requested
5. **Use concrete examples** from Syria/Yemen/Armenia implementations
6. **Tell human stories** - participant experience, not just system architecture
7. **Quantify impact** - time saved, costs, participation rates, insights generated
8. **Address concerns proactively** - AI trust, digital divide, etc.
9. **Connect to values** - democracy, inclusion, peace, evidence-based policy
10. **End with possibility** - what this enables that wasn't possible before

---

## QUICK REFERENCE: PROCESS STEPS

1. **Survey Design** → Questions + demographics defined
2. **Bot Setup** → WhatsApp configured in target language(s)
3. **Participant Engagement** → People respond via text/voice on their phones
4. **Auto-Translation** → All responses translated to English (original preserved)
5. **Data Export** → CSV generated with all responses
6. **Topic Discovery** → AI identifies themes from responses
7. **Claim Extraction** → AI extracts specific arguments with source quotes
8. **Deduplication** → Similar claims grouped, sorted by support
9. **Crux Detection** → AI finds maximum disagreement points
10. **Report Generation** → Interactive web report with insights
11. **Action** → Policymakers/facilitators use insights for decisions/dialogue

**Total Time:** Design (hours) → Collection (days) → Analysis (minutes) → Impact (immediate)

---

**Remember:** The power of this tool is not in replacing human wisdom, but in making human voices at scale accessible to that wisdom. It's democracy infrastructure for the digital age in the world's hardest contexts.
