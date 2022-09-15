import uuid
from database import Database

db = Database('database.db')

def generate(user):
    key = str(uuid.uuid4())
    db.add_key(key)
    db.set_creator(key, user)
    return(key)
