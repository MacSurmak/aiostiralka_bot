import uuid
from database import Database
from datetime import datetime

db = Database('database.db')

class vars: 
    """Этот класс с переменными пользователя,

    room(int) - комната 

    name(string) - имя
    """
    room = 0
    name = ''
    key = ''

def generate(user):
    """Функция генерации индивидуального ключа

    Args:
        user (int): ID аккаунта телеграм
    """
    key = str(uuid.uuid4())
    name = str(vars.room).split(' ')
    key2 = + str(vars.room) + str(vars.name).split(' ')
    print(key2)
    db.add_key(key)
    db.keys_set(key, 'generated_by', user)
    db.keys_set(key, 'room', vars.room)
    db.keys_set(key, 'name', vars.name)
    db.keys_set(key, 'expires', '31.12.2022')
    return(key)

async def update_expiration_status():
    result = db.keys_get_all('key, name, room, status, expires, expiration_status')
    people = []
    for i in range(len(result)):
        key = result[i][0]
        expires = result[i][4].split('.')
        id = db.keys_get(key, 'user_id')[0]
        date_exp = f'{expires[-1]}{expires[-2]}{expires[-3]}'
        date_now = datetime.now().strftime('%Y%m%d')
        if date_now >= date_exp:
            db.keys_set(key, 'expiration_status', 'expired')
            if id != None:
                people.append(id)
        if (int(date_exp) - int(date_now)) <= 7:
            if id != None:
                people.append(id)
    return(people)
    

        