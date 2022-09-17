import uuid
from database import Database

db = Database('database.db')

class vars:
    room = 0
    name = ''

def generate(user):
    key = str(uuid.uuid4())
    db.add_key(key)
    db.set_creator(key, user)
    db.set_room(key, vars.room)
    db.set_name(key, vars.name)
    return(key)
