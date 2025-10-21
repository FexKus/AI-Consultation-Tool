from firebase_admin import firestore

def initialize_firestore():
    """Initialize Firestore client."""
    return firestore.client()
