import firebase_admin
from firebase_admin import credentials, db
import os
import json

# Firebase Admin SDK'yı sadece bir kez initialize et
_initialized = False

def get_db():
    global _initialized
    
    if not _initialized:
        # Önce environment variables'dan oku (production için)
        firebase_credentials = os.getenv("FIREBASE_CREDENTIALS")
        database_url = os.getenv("FIREBASE_DATABASE_URL")
        
        if firebase_credentials and database_url:
            # Production: JSON string'den credentials oluştur
            try:
                cred_dict = json.loads(firebase_credentials)
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred, {
                    "databaseURL": database_url
                })
                _initialized = True
            except json.JSONDecodeError:
                raise ValueError("FIREBASE_CREDENTIALS geçerli bir JSON string değil")
        else:
            # Local development: Dosya yolundan oku
            key_path = os.getenv("FIREBASE_KEY_PATH", "firebase_key.json")
            default_database_url = "https://karbon-proje-89418-default-rtdb.europe-west1.firebasedatabase.app/"
            
            if os.path.exists(key_path):
                cred = credentials.Certificate(key_path)
                firebase_admin.initialize_app(cred, {
                    "databaseURL": database_url if database_url else default_database_url
                })
                _initialized = True
            else:
                raise FileNotFoundError(
                    f"Firebase key dosyası bulunamadı: {key_path}. "
                    "Lütfen FIREBASE_CREDENTIALS ve FIREBASE_DATABASE_URL environment variables'larını ayarlayın "
                    "veya firebase_key.json dosyasını oluşturun."
                )
    
    return db.reference("/")
