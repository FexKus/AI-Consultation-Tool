import os
import firebase_admin
from firebase_admin import credentials, firestore

def test_firebase():
    try:
        # Initialize Firebase if not already initialized
        if not firebase_admin._apps:
            cred = credentials.Certificate("yemeni-youth-engagement-firebase-adminsdk-qsu03-6ec6c6b0dc.json")
            firebase_admin.initialize_app(cred)
        
        db = firestore.client()
        
        # Try to read the test collection
        doc_ref = db.collection("AOI_test123").document("info")
        doc = doc_ref.get()
        if doc.exists:
            print("✅ Successfully connected to Firebase!")
            print("Retrieved data:", doc.to_dict())
        else:
            print("❌ Document not found!")
    except Exception as e:
        print("❌ Error connecting to Firebase:", e)

if __name__ == "__main__":
    test_firebase()