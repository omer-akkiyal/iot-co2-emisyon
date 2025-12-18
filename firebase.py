import firebase_admin
from firebase_admin import credentials, db

cred = credentials.Certificate("firebase_key.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://karbon-proje-89418-default-rtdb.europe-west1.firebasedatabase.app/"
})

def get_db():
    return db.reference("/")