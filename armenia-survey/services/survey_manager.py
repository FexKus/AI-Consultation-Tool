# services/survey_manager.py
from datetime import datetime
from firebase_admin import firestore
# REMOVED: from core.config import CURRENT_EVENT_ID (deprecated - now using dynamic event_id)
import logging

logger = logging.getLogger(__name__)

class SurveyManager:
    def __init__(self, db):
        self.db = db
        self.questions = []
        self.question_texts = []

    async def load_questions(self, event_id: str):
        """Loads a survey doc from Firestore, pulling out its 'questions' array."""
        survey_ref = self.db.collection('surveys').document(event_id)
        doc = survey_ref.get()
        if doc.exists:
            data = doc.to_dict()
            self.questions = data.get('questions', [])
            self.question_texts = [q['text'] for q in self.questions]
        else:
            self.questions = []
            self.question_texts = []

    async def start_survey(self, phone_number: str, event_id: str) -> dict:
        """Initialize the user's survey_state and ask the first question."""
        await self.load_questions(event_id)
        if not self.question_texts:
            logger.error(f"No survey questions found for event_id: {event_id}")
            return {
                'error': True,
                'message': "No survey questions found."
            }

        # FIXED: Get event-specific collections
        from core.config import get_collections_for_event
        collections = get_collections_for_event(event_id)

        clean_phone = phone_number.replace('whatsapp:', '')
        user_ref = self.db.collection(collections['users']).document(clean_phone)  # FIXED: Use event-specific collection

        survey_data = {
            'current_question': 0,
            'completed': False,
            'start_time': datetime.utcnow(),
            'event_id': event_id,
            'responses': []
        }
        user_ref.update({'survey_state': survey_data})

        logger.info(f"Survey started for {clean_phone} in {collections['users']} collection - First question: {self.question_texts[0][:50]}...")

        # Simply return the first question from Firestore; no extra text
        return {
            'message': self.question_texts[0],
            'completed': False
        }

    async def handle_survey_response(self,
                                     phone_number: str,
                                     event_id: str,
                                     user_input: str,
                                     is_audio: bool=False,
                                     audio_url: str=None,
                                     english_translation: str=None) -> dict:
        """
        Store the response. If not done, move to next question; else mark survey complete.
        """
        await self.load_questions(event_id)

        # FIXED: Get event-specific collections
        from core.config import get_collections_for_event
        collections = get_collections_for_event(event_id)

        clean_phone = phone_number.replace('whatsapp:', '')
        user_ref = self.db.collection(collections['users']).document(clean_phone)  # FIXED: Use event-specific collection
        user_doc = user_ref.get()
        if not user_doc.exists:
            # If user doc is gone, re‐start survey
            return await self.start_survey(phone_number, event_id)

        user_data = user_doc.to_dict()
        survey_state = user_data.get('survey_state', {})

        # ADD THIS CHECK: If survey already completed, don't process new responses
        if survey_state.get('completed', False):
             # Check for existing 'completed_at' field for consistency
             completed_at = survey_state.get('completed_at', survey_state.get('end_time')) # Use existing field if present
             logger.info(f"Survey already completed for {clean_phone} at {completed_at}. Sending already completed message.")
             return {
                 'message': "لقد أكملت الاستبيان بالفعل. شكرًا لمشاركتك!",  # "You have already completed the survey. Thank you for your participation!"
                 'completed': True
             }

        if not survey_state:
            return await self.start_survey(phone_number, event_id)

        current_q = survey_state.get('current_question', 0)
        total_qs = len(self.question_texts)

        # Ensure current_q is within bounds before proceeding
        if current_q >= total_qs:
             logger.warning(f"User {clean_phone} at invalid question number {current_q} (total: {total_qs}). Resetting or sending completion.")
             # Decide recovery: re-start survey? Mark complete?
             # For now, let's treat it as potentially completed.
             current_q = total_qs - 1 # Treat as if they just answered the last question


        # Store response with named arguments
        await self.store_survey_response(
            phone_number         = clean_phone,
            event_id            = event_id,
            question_number     = current_q, # Use potentially adjusted current_q
            response            = user_input,
            is_audio            = is_audio,
            audio_url           = audio_url or "",
            english_translation = english_translation or ""
        )

        # If last question
        if current_q >= total_qs - 1:
            logger.info(f"Last question ({current_q}) answered by {clean_phone}. Marking survey complete.")
            # Update Firestore: mark as completed
            user_ref.update({
                'survey_state.completed': True, # Keep existing field name for consistency
                'survey_state.completed_at': datetime.utcnow(), # Add completion timestamp
                'last_interaction': datetime.utcnow()
            })

            # FIXED: Load completion message from survey document
            survey_ref = self.db.collection('surveys').document(event_id)
            survey_doc = survey_ref.get()
            completion_message = None
            if survey_doc.exists:
                survey_data = survey_doc.to_dict()
                completion_message = survey_data.get('completion_message')

            # Return event-specific completion message or None
            return {
                'message': completion_message,  # Event-specific completion message from Firestore
                'completed': True
            }


        # Else go to next question
        next_q = current_q + 1
        logger.info(f"Moving user {clean_phone} from Q{current_q} to Q{next_q}.")
        user_ref.update({
            'survey_state.current_question': next_q,
            'last_interaction': datetime.utcnow()
        })
        # Return the next question text
        return {
            'message': self.question_texts[next_q],
            'completed': False
        }

    async def store_survey_response(self,
                                    phone_number: str,
                                    event_id: str,
                                    question_number: int,
                                    response: str,
                                    is_audio: bool=False,
                                    audio_url: str="",
                                    english_translation: str=""):
        """Write a single question/answer to Firestore."""
        try:
            # FIXED: Get event-specific collections
            from core.config import get_collections_for_event
            collections = get_collections_for_event(event_id)

            # Grab the question text & type
            if not self.questions or question_number >= len(self.questions):
                q_text = ""
                q_type = "open_ended"
            else:
                q_text = self.questions[question_number].get('text','')
                q_type = self.questions[question_number].get('type','open_ended')

            # Demographics
            user_doc = self.db.collection(collections['users']).document(phone_number).get()  # FIXED: Use event-specific collection
            user_demo = {}
            if user_doc.exists:
                user_demo = user_doc.to_dict().get('demographics', {})

            resp_data = {
                'phone_number': phone_number,
                'event_id': event_id,
                'question_number': question_number,
                'question_text': q_text,
                'question_type': q_type,
                'response': response,
                'english_translation': english_translation or "",
                'is_audio': is_audio,
                'audio_url': audio_url,
                'timestamp': datetime.utcnow(),
                'demographics': user_demo
            }

            # FIXED: Insert into event-specific responses collection (syria_responses, not global survey_responses)
            self.db.collection(collections['responses']).add(resp_data)
            logger.info(f"Stored response in {collections['responses']} collection")

            # Also attach to user doc in event-specific collection
            self.db.collection(collections['users']).document(phone_number).update({  # FIXED: Use event-specific collection
                'survey_state.responses': firestore.ArrayUnion([resp_data])
            })

        except Exception as e:
            print(f"Error storing survey response: {e}")
            raise