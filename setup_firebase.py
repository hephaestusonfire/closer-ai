"""
Run this script once to set up Firebase collections and indexes
"""
import firebase_admin
from firebase_admin import credentials
from google.cloud import firestore
from google.cloud.firestore import SERVER_TIMESTAMP
from config import get_settings

settings = get_settings()

def setup_firebase():
    """Initialize Firebase and create required collections"""
    
    # Initialize Firebase
    cred = credentials.Certificate(settings.firebase_credentials_path)
    firebase_admin.initialize_app(cred)
    
    db = firestore.Client()
    
    print("Setting up Firebase Firestore collections...")
    
    # Create sample session document (to initialize collection)
    sessions_ref = db.collection('sessions')
    sample_session = {
        'session_id': 'sample',
        'state': {},
        'created_at': SERVER_TIMESTAMP,
        'updated_at': SERVER_TIMESTAMP,
        'active': True
    }
    sessions_ref.document('sample').set(sample_session)
    print("✓ Created 'sessions' collection")
    
    # Create sample conversation document
    conversations_ref = db.collection('conversations')
    sample_conversation = {
        'session_id': 'sample',
        'timestamp': SERVER_TIMESTAMP,
        'user_message': 'Sample',
        'agent_response': 'Sample',
        'metadata': {}
    }
    conversations_ref.add(sample_conversation)
    print("✓ Created 'conversations' collection")
    
    print("\n✅ Firebase setup complete!")
    print("\nNext steps:")
    print("1. Go to Firebase Console > Firestore > Indexes")
    print("2. Create composite index on 'conversations':")
    print("   - session_id (Ascending)")
    print("   - timestamp (Descending)")
    print("3. Create index on 'sessions':")
    print("   - state.user_id (Ascending)")
    print("   - updated_at (Descending)")

if __name__ == "__main__":
    setup_firebase()