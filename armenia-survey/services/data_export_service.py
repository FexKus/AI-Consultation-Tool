# services/data_export_service.py
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
import json
from fastapi import HTTPException
from firebase_admin import firestore
from core.config import logger, get_collections_for_event
import csv
from io import StringIO
from fastapi.responses import StreamingResponse, HTMLResponse

# Define keys used within survey_responses documents for consistency
# These are NOT the final CSV columns, but the keys within the response objects
SURVEY_RESPONSE_KEYS = {
    'QUESTION': 'question_text',
    'RESPONSE': 'response',
    'TRANSLATION': 'english_translation',
    'IS_AUDIO': 'is_audio',
    'AUDIO_URL': 'audio_url',
    'TIMESTAMP': 'timestamp'
}

# Define the base columns for the CSV export
BASE_EXPORT_COLUMNS = [
    "phone_number",
    "gender",
    "org_affiliation",
    "region_work",
]

# ---- PUBLIC constant used by main.py and DataExportService ----
RESPONSE_FIELDS = [
    "phone_number",
    "gender",
    "org_affiliation",
    "region_work",
]

class DataExportService:
    def __init__(self, db):
        self.db = db

    async def get_event_users_with_responses(self, event_id: str) -> List[Dict]:
        """
        NEW METHOD: Fetches all users from event-specific collection with their embedded responses.
        Returns list of user data with demographics and survey_state.responses.

        Args:
            event_id: Event identifier (e.g., 'syria_survey_2025')

        Returns:
            List of user dictionaries with all data
        """
        try:
            # Get event-specific collections
            collections = get_collections_for_event(event_id)

            # Query the event-specific users collection
            users_ref = self.db.collection(collections['users'])
            docs = users_ref.stream()

            result = []
            for doc in docs:
                user_data = doc.to_dict()
                user_data['phone_number'] = doc.id  # Add phone as explicit field
                result.append(user_data)

            logger.info(f"Fetched {len(result)} users from {collections['users']} collection")
            return result

        except Exception as e:
            logger.error(f"Error fetching users for event {event_id}: {e}")
            raise HTTPException(status_code=500, detail=f"Error fetching users: {e}")

    async def get_survey_responses(self, event_id: Optional[str] = None) -> Dict[str, List[Dict]]:
        """
        Returns { phone_number: [ {question_number,...}, ... ] }.
        Optionally filters responses by event_id.
        """
        try:
            # Start base query
            query = self.db.collection('survey_responses')
            # FIX: Apply event_id filter if provided
            if event_id:
                logger.info(f"Filtering survey responses for event_id: {event_id}")
                query = query.where('event_id', '==', event_id)
            else:
                logger.info("Fetching survey responses for ALL events.")

            # Apply ordering (index required if filtering by event_id and ordering)
            # NOTE: Ordering by phone_number then timestamp might require a new composite index
            # if you also filter by event_id. Let's simplify for now.
            # resp_docs = query.order_by("phone_number").order_by("timestamp").stream()
            resp_docs = query.order_by("timestamp").stream() # Order only by timestamp for broader index compatibility

            by_phone = {}
            count = 0
            for r in resp_docs:
                count += 1
                rd = r.to_dict()
                # Use clean phone number from stored data if possible, fallback to doc ID if needed
                phone_raw = rd.get('phone_number')
                if not phone_raw: # Should have phone_number field
                     logger.warning(f"Survey response {r.id} missing 'phone_number' field.")
                     continue # Skip records without phone numbers

                # Assuming phone_number is stored clean (without whatsapp:)
                clean_phone = phone_raw

                if clean_phone not in by_phone:
                    by_phone[clean_phone] = []

                t = rd.get('timestamp')
                t_str = t.strftime('%Y-%m-%d %H:%M:%S UTC') if isinstance(t, datetime) else str(t) if t else ''

                # Use SURVEY_RESPONSE_KEYS constants here
                by_phone[clean_phone].append({
                    'question_number': rd.get('question_number', 0),
                    SURVEY_RESPONSE_KEYS['QUESTION']: rd.get(SURVEY_RESPONSE_KEYS['QUESTION'], ''),
                    SURVEY_RESPONSE_KEYS['RESPONSE']: rd.get(SURVEY_RESPONSE_KEYS['RESPONSE'], ''),
                    SURVEY_RESPONSE_KEYS['IS_AUDIO']: rd.get(SURVEY_RESPONSE_KEYS['IS_AUDIO'], False),
                    SURVEY_RESPONSE_KEYS['AUDIO_URL']: rd.get(SURVEY_RESPONSE_KEYS['AUDIO_URL'], ''),
                    SURVEY_RESPONSE_KEYS['TRANSLATION']: rd.get(SURVEY_RESPONSE_KEYS['TRANSLATION'], ''),
                    SURVEY_RESPONSE_KEYS['TIMESTAMP']: t_str
                })

            logger.info(f"Processed {count} survey responses for {len(by_phone)} users (event_id: {event_id or 'ALL'}).")
            return by_phone
        except Exception as e:
            logger.error(f"Error in get_survey_responses (event_id: {event_id}): {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error fetching responses: {str(e)}")

    async def aggregate_survey_data(self, event_id: str) -> List[Dict]:
        """
        NEW: Pulls data from event-specific users collection where responses are embedded.
        Combines demographics + responses from syria_users.survey_state.responses array.

        Args:
            event_id: Event identifier (e.g., 'syria_survey_2025') - REQUIRED

        Returns:
            List of aggregated user data with demographics and flattened survey responses
        """
        try:
            if not event_id:
                raise HTTPException(status_code=400, detail="event_id is required")

            # Fetch all users from event-specific collection
            users = await self.get_event_users_with_responses(event_id)

            aggregated = []

            for user in users:
                phone = user.get('phone_number')
                demographics = user.get('demographics', {})

                # Build base user data
                user_data = {
                    'phone_number': phone,
                    'gender': demographics.get('gender', ''),
                    'org_affiliation': demographics.get('org_affiliation', ''),
                    'region_work': demographics.get('region_work', '')
                }

                # Extract responses from survey_state.responses array
                survey_state = user.get('survey_state', {})
                responses = survey_state.get('responses', [])

                # Flatten responses into columns (q1_, q2_, etc.)
                for response in responses:
                    qn = response.get('question_number')

                    # Skip if question_number is invalid
                    if not isinstance(qn, int) or qn < 0:
                        continue

                    prefix = f"q{qn + 1}_"  # 0 -> q1_, 1 -> q2_, etc.

                    user_data[f"{prefix}question_text"] = response.get('question_text', '')
                    user_data[f"{prefix}response"] = response.get('response', '')
                    user_data[f"{prefix}english_translation"] = response.get('english_translation', '')
                    user_data[f"{prefix}is_audio"] = response.get('is_audio', False)
                    user_data[f"{prefix}audio_url"] = response.get('audio_url', '')

                    # Format timestamp
                    ts = response.get('timestamp')
                    if isinstance(ts, datetime):
                        user_data[f"{prefix}timestamp"] = ts.strftime('%Y-%m-%d %H:%M:%S UTC')
                    else:
                        user_data[f"{prefix}timestamp"] = str(ts) if ts else ''

                # Only include users who have demographics
                if demographics:
                    aggregated.append(user_data)

            logger.info(f"Aggregated {len(aggregated)} users for event {event_id}")
            return aggregated

        except Exception as e:
            logger.error(f"Error aggregating data for event {event_id}: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Error aggregating data: {e}")

    async def export_to_csv(self, event_id: str) -> StreamingResponse:
        """Exports aggregated data to CSV format - event_id REQUIRED."""
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")

        data = await self.aggregate_survey_data(event_id=event_id)
        if not data:
            logger.info(f"No data to export to CSV for event_id: {event_id}")
            return StreamingResponse(iter(["No data available"]), media_type="text/plain", status_code=204)

        df = pd.DataFrame(data)

        # Reorder columns to put demographics first, then questions
        all_cols = list(df.columns)
        demo_cols = ['phone_number', 'gender', 'org_affiliation', 'region_work']
        question_cols = [c for c in all_cols if c not in demo_cols]

        # Sort question columns naturally (q1_, q2_, etc.)
        question_cols.sort()

        col_order = demo_cols + question_cols
        df = df.reindex(columns=col_order, fill_value="")

        proxy = StringIO()
        df.to_csv(proxy, index=False)
        proxy.seek(0)

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M")
        filename = f"survey_export_{event_id}_{timestamp}.csv"

        logger.info(f"Generated CSV export: {filename} ({len(data)} users)")
        return StreamingResponse(proxy,
                                 media_type="text/csv",
                                 headers={"Content-Disposition": f"attachment; filename={filename}"})

    async def render_html(self, event_id: str) -> HTMLResponse:
        """
        NEW: Renders survey data from event-specific users collection.
        Shows demographics, questions, responses (text/audio), and translations.

        Args:
            event_id: Event identifier - REQUIRED

        Returns:
            HTML page with survey data table and audio playback
        """
        try:
            if not event_id:
                raise HTTPException(status_code=400, detail="event_id is required")

            users = await self.get_event_users_with_responses(event_id)

            if not users:
                return HTMLResponse(
                    "<html><body><h1>No Survey Responses Found</h1>"
                    f"<p>No users found for event: {event_id}</p></body></html>",
                    status_code=200
                )

            # Build HTML
            html = f"""
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Survey Responses - {event_id}</title>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                        margin: 2em;
                        background-color: #f5f5f7;
                        color: #1d1d1f;
                    }}
                    h1 {{
                        font-weight: 600;
                        color: #1d1d1f;
                        margin-bottom: 0.5em;
                    }}
                    .controls {{
                        margin-bottom: 2em;
                    }}
                    .download-btn {{
                        display: inline-block;
                        padding: 12px 24px;
                        background-color: #0071e3;
                        color: white;
                        text-decoration: none;
                        border-radius: 8px;
                        font-weight: 500;
                        transition: background-color 0.2s;
                    }}
                    .download-btn:hover {{
                        background-color: #0077ed;
                    }}
                    .user-card {{
                        background: white;
                        border-radius: 12px;
                        padding: 24px;
                        margin-bottom: 24px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                    }}
                    .user-header {{
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                        gap: 16px;
                        margin-bottom: 24px;
                        padding-bottom: 16px;
                        border-bottom: 2px solid #f5f5f7;
                    }}
                    .demo-field {{
                        font-size: 14px;
                    }}
                    .demo-label {{
                        color: #86868b;
                        font-weight: 500;
                        margin-bottom: 4px;
                    }}
                    .demo-value {{
                        color: #1d1d1f;
                        font-weight: 400;
                    }}
                    .response-item {{
                        margin-bottom: 32px;
                        padding: 20px;
                        background: #fafafa;
                        border-radius: 8px;
                    }}
                    .question-text {{
                        font-weight: 600;
                        color: #1d1d1f;
                        margin-bottom: 12px;
                        font-size: 15px;
                    }}
                    .response-text {{
                        color: #1d1d1f;
                        margin-bottom: 8px;
                        line-height: 1.6;
                        font-size: 14px;
                    }}
                    .arabic-text {{
                        direction: rtl;
                        text-align: right;
                        font-size: 16px;
                    }}
                    .translation {{
                        color: #86868b;
                        font-style: italic;
                        margin-top: 8px;
                        font-size: 13px;
                    }}
                    audio {{
                        width: 100%;
                        max-width: 400px;
                        margin: 12px 0;
                    }}
                    .audio-badge {{
                        display: inline-block;
                        background: #34c759;
                        color: white;
                        padding: 4px 12px;
                        border-radius: 12px;
                        font-size: 12px;
                        font-weight: 500;
                        margin-bottom: 8px;
                    }}
                    .timestamp {{
                        color: #86868b;
                        font-size: 12px;
                        margin-top: 8px;
                    }}
                </style>
            </head>
            <body>
                <h1>📊 Survey Responses - {event_id}</h1>
                <div class="controls">
                    <a href="/export-survey-data?event_id={event_id}" class="download-btn">
                        📥 Download CSV
                    </a>
                </div>
            """

            # Generate user cards
            for user in users:
                phone = user.get('phone_number', 'Unknown')
                demographics = user.get('demographics', {})
                survey_state = user.get('survey_state', {})
                responses = survey_state.get('responses', [])

                html += f"""
                <div class="user-card">
                    <div class="user-header">
                        <div class="demo-field">
                            <div class="demo-label">Phone Number</div>
                            <div class="demo-value">{phone}</div>
                        </div>
                        <div class="demo-field">
                            <div class="demo-label">Gender / الجنس</div>
                            <div class="demo-value">{demographics.get('gender', '—')}</div>
                        </div>
                        <div class="demo-field">
                            <div class="demo-label">Organization / الانتماء</div>
                            <div class="demo-value">{demographics.get('org_affiliation', '—')}</div>
                        </div>
                        <div class="demo-field">
                            <div class="demo-label">Region / المنطقة</div>
                            <div class="demo-value">{demographics.get('region_work', '—')}</div>
                        </div>
                    </div>
                """

                # Add responses
                if responses:
                    for idx, resp in enumerate(responses):
                        q_text = resp.get('question_text', '')
                        response_text = resp.get('response', '')
                        translation = resp.get('english_translation', '')
                        is_audio = resp.get('is_audio', False)
                        audio_url = resp.get('audio_url', '')
                        ts = resp.get('timestamp')

                        # Format timestamp
                        timestamp_str = ''
                        if isinstance(ts, datetime):
                            timestamp_str = ts.strftime('%Y-%m-%d %H:%M:%S UTC')
                        elif ts:
                            timestamp_str = str(ts)

                        # Check if text is Arabic
                        is_arabic = any('\u0600' <= char <= '\u06FF' for char in (q_text + response_text))
                        text_class = 'arabic-text' if is_arabic else ''

                        html += f"""
                        <div class="response-item">
                            <div class="question-text {text_class}">Q{idx + 1}: {q_text}</div>
                        """

                        if is_audio and audio_url:
                            html += f"""
                            <div class="audio-badge">🎤 Voice Message</div>
                            <audio controls>
                                <source src="{audio_url}" type="audio/ogg">
                                Your browser does not support audio playback.
                            </audio>
                            """

                        if response_text:
                            html += f'<div class="response-text {text_class}">{response_text}</div>'

                        if translation and translation != response_text:
                            html += f'<div class="translation">Translation: {translation}</div>'

                        if timestamp_str:
                            html += f'<div class="timestamp">🕐 {timestamp_str}</div>'

                        html += "</div>"
                else:
                    html += "<p><em>No survey responses yet</em></p>"

                html += "</div>"

            html += """
            </body>
            </html>
            """

            logger.info(f"Rendered HTML for {len(users)} users from event {event_id}")
            return HTMLResponse(html)

        except Exception as e:
            logger.error(f"Error rendering HTML for event {event_id}: {e}", exc_info=True)
            return HTMLResponse(
                f"<html><body><h1>Error</h1><p>{str(e)}</p></body></html>",
                status_code=500
            )

    # ---------- helpers ----------
    # FIX: _gather_rows is now removed as aggregation happens in aggregate_survey_data
    # The old _gather_rows logic is incompatible with the new per-user aggregation.