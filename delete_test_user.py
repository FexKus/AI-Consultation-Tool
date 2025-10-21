#!/usr/bin/env python3
"""
Delete Test User from Syria Survey
===================================
This script deletes your test user so you can start the survey fresh.
"""

import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase (check if already initialized)
try:
    firebase_admin.get_app()
except ValueError:
    cred = credentials.Certificate('AI-WhatsApp-Survey-Tool-main/yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json')
    firebase_admin.initialize_app(cred)

db = firestore.client()

# Your test phone number (from the logs)
test_phone = "+491742055327"

print("=" * 80)
print("🗑️  Deleting Test User for Fresh Start")
print("=" * 80)
print(f"\nPhone number: {test_phone}")
print()

# Delete from syria_users
try:
    user_ref = db.collection('syria_users').document(test_phone)
    user_doc = user_ref.get()

    if user_doc.exists:
        user_data = user_doc.to_dict()
        print(f"✓ Found user in syria_users collection")
        print(f"  Created: {user_data.get('created_at', 'N/A')}")
        print(f"  Welcome step: {user_data.get('welcome_step', 'N/A')}")

        user_ref.delete()
        print(f"✅ Deleted user from syria_users")
    else:
        print(f"⚠️  User not found in syria_users")

except Exception as e:
    print(f"❌ Error deleting from syria_users: {e}")

# Delete any responses
try:
    responses_ref = db.collection('syria_responses')
    responses = responses_ref.where('user_phone', '==', test_phone).stream()

    deleted_count = 0
    for response_doc in responses:
        response_doc.reference.delete()
        deleted_count += 1

    if deleted_count > 0:
        print(f"✅ Deleted {deleted_count} responses from syria_responses")
    else:
        print(f"⚠️  No responses found in syria_responses")

except Exception as e:
    print(f"❌ Error deleting responses: {e}")

print()
print("=" * 80)
print("✅ CLEANUP COMPLETE")
print("=" * 80)
print("\nYou can now send a fresh 'Hello' to +358454903164 to start over!")
print()
