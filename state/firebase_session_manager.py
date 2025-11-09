import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta, timezone
import firebase_admin
from firebase_admin import credentials
from google.cloud.firestore_v1 import Client, SERVER_TIMESTAMP, Query
from google.cloud.firestore_v1.base_query import FieldFilter
from config import get_settings

settings = get_settings()

# Access Firestore attributes directly
QUERY_DESCENDING = Query.DESCENDING

class FirebaseSessionManager:
    """Session management using Firebase Firestore"""
    
    def __init__(self):
        # Initialize Firebase Admin SDK
        if not firebase_admin._apps:
            cred = credentials.Certificate(settings.firebase_credentials_path)
            firebase_admin.initialize_app(cred, {
                'projectId': settings.firebase_project_id
            })
        
        self.db = Client()
        self.sessions_collection = self.db.collection('sessions')
        self.conversations_collection = self.db.collection('conversations')
        
        # Create indexes if needed (run once manually in Firebase console)
        # Index on: sessions.session_id (ascending)
        # Index on: conversations.session_id (ascending) + timestamp (descending)
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve session state from Firestore"""
        try:
            doc = self.sessions_collection.document(session_id).get()
            
            if doc.exists:
                session_data: Dict[str, Any] = doc.to_dict() or {}
                # Check if session is expired (optional: 30 min TTL)
                updated_at = session_data.get('updated_at')
                if updated_at:
                    # Convert Firestore timestamp to datetime
                    if hasattr(updated_at, 'seconds'):
                        updated_datetime = datetime.fromtimestamp(updated_at.seconds)
                    else:
                        updated_datetime = updated_at
                    
                    # Check if expired (30 minutes)
                    # Ensure both datetimes are naive or both are timezone-aware
                    current_time = datetime.utcnow()
                    if updated_datetime.tzinfo is not None:
                        # If updated_datetime is timezone-aware, make current_time timezone-aware
                        current_time = current_time.replace(tzinfo=timezone.utc)
                    
                    if current_time - updated_datetime > timedelta(minutes=30):
                        return None
                
                return session_data.get('state')
            
            return None
        except Exception as e:
            print(f"Error retrieving session: {e}")
            return None
    
    def save_session(self, session_id: str, state: Dict[str, Any]):
        """Save session state to Firestore"""
        try:
            session_doc = {
                'session_id': session_id,
                'state': state,
                'updated_at': SERVER_TIMESTAMP,
                'created_at': SERVER_TIMESTAMP
            }
            
            # Use set with merge to update or create
            self.sessions_collection.document(session_id).set(
                session_doc,
                merge=True
            )
        except Exception as e:
            print(f"Error saving session: {e}")
    
    def save_conversation_turn(
        self, 
        session_id: str, 
        user_message: str, 
        agent_response: str,
        metadata: Dict[str, Any]
    ):
        """Save individual conversation turn to Firestore"""
        try:
            conversation_turn = {
                'session_id': session_id,
                'timestamp': SERVER_TIMESTAMP,
                'user_message': user_message,
                'agent_response': agent_response,
                'metadata': metadata
            }
            
            # Auto-generate document ID
            self.conversations_collection.add(conversation_turn)
        except Exception as e:
            print(f"Error saving conversation turn: {e}")
    
    def get_conversation_history(
        self, 
        session_id: str, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Retrieve recent conversation history"""
        try:
            query = (
                self.conversations_collection
                .where(filter=FieldFilter('session_id', '==', session_id))
                .order_by('timestamp', direction=QUERY_DESCENDING)
                .limit(limit)
            )
            
            docs = query.stream()
            history = []
            
            for doc in docs:
                turn = doc.to_dict()
                # Convert Firestore timestamp to ISO string
                if 'timestamp' in turn and hasattr(turn['timestamp'], 'seconds'):
                    turn['timestamp'] = datetime.fromtimestamp(
                        turn['timestamp'].seconds
                    ).isoformat()
                history.append(turn)
            
            # Reverse to get chronological order
            return list(reversed(history))
        except Exception as e:
            print(f"Error retrieving conversation history: {e}")
            return []
    
    def clear_session(self, session_id: str):
        """Mark session as ended"""
        try:
            self.sessions_collection.document(session_id).update({
                'ended_at': SERVER_TIMESTAMP,
                'active': False
            })
        except Exception as e:
            print(f"Error clearing session: {e}")
    
    def get_user_sessions(self, user_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get all sessions for a user"""
        try:
            query = (
                self.sessions_collection
                .where(filter=FieldFilter('state.user_id', '==', user_id))
                .order_by('updated_at', direction=QUERY_DESCENDING)
                .limit(limit)
            )
            
            docs = query.stream()
            sessions = []
            
            for doc in docs:
                session = doc.to_dict()
                sessions.append({
                    'session_id': doc.id,
                    'created_at': session.get('created_at'),
                    'updated_at': session.get('updated_at'),
                    'current_stage': session.get('state', {}).get('current_stage')
                })
            
            return sessions
        except Exception as e:
            print(f"Error retrieving user sessions: {e}")
            return []