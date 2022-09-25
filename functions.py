import uuid
from database import Database
from datetime import datetime
import random
import numpy
from datetime import date, datetime, timedelta
import asyncfuncs

db = Database('database.db')

class vars: 
    """Этот класс с переменными пользователя,

    room(int) - комната 

    name(string) - имя
    """
    room = 0
    name = ''
    key = ''
    flag = 0
    msg = {}
    list_number = 0
    len_list = 0
    return_list = dict()

def generate(user, data):
    """Функция генерации индивидуального ключа

    Args:
        user (int): ID аккаунта телеграм
    """
    #key = str(uuid.uuid4())
    names = str(data["name"]).split(' ')
    random_integer_array = numpy.random.random_integers(0, 9, 6)
    key = str(data["room"]) + "-" + str(names[0]).lower() + "-" + ''.join(str(x) for x in random_integer_array)
    db.add_key(key)
    db.keys_set(key, 'generated_by', user)
    db.keys_set(key, 'room', data["room"])
    db.keys_set(key, 'name', data["name"])
    db.keys_set(key, 'expires', '31.12.2022')
    return(key)

async def update_expiration_status():
    result = db.keys_get_all('key, name, room, status, expires, expiration_status')
    people = []
    for i in range(len(result)):
        key = result[i][0]
        expires = result[i][4].split('.')
        status = result[i][3]
        id = db.keys_get(key, 'user_id')[0]
        date_exp = f'{expires[-1]}{expires[-2]}{expires[-3]}'
        date_now = datetime.now().strftime('%Y%m%d')
        if date_now >= date_exp:
            db.keys_set(key, 'expiration_status', 'expired')
            if id != None:
                if status == 'signed':
                    people_2 = []
                    people_2.append(id)
                    people_2.append(key)
                    people.append(people_2)
        if (int(date_exp) - int(date_now)) <= 7:
            if id != None:
                if status == 'signed':
                    people_2 = []
                    people_2.append(id)
                    people_2.append(key)
                    people.append(people_2)
    return(people)

def daylist(number):
    date_today = (date.today() + timedelta(days=number)).strftime("%Y-%m-%d") #изменить
    all_time_today = ""
    for i in asyncfuncs.times:
        if  db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'flag')[0]:
            answer = '❌'
        else:
            answer = '✅'
        all_time_today += (db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_start')[0].strftime('%H:%M')) + " - " + db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_end')[0].strftime('%H:%M') + " " + answer + '\n'
    return str(db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_start')[0].strftime('%d, %B - %A') + "\n" + all_time_today)

def test_key(from_id):
    """Функция проверки истёкшего ключа

    Args:
        from_id (int): id пользователя

    Returns:
        bool: False если ключ истёк; True если ключ не истёк; 'enterkey' если ключ по id не найден
    """
    key = db.users_get(from_id, 'key')[0]
    if key == None:
        return None
    else:
        if db.keys_get(key, 'expiration_status') == 'expired':
            return False
        else: return True

NUMBER_OF_KEYS_PER_PAGE = int(3)

def list_return():
    """функция парсит все строки из БД о ключах и возвращает словарь со всеми пользователями

        dict:
            'key': ключ; 
            'name': имя; 
            'room': комната;
            'status': статус использования (вошли или нет); 
            'expires': истекает (дата в формате int); 
            'expiration_status': статус ключа (истёк или нет); 
            'user_id': id пользователя, которому привязан ключ; 
            'nickname': имя пользователя в ТГ, к которому привязан ключ
    """
    result = db.keys_get_all_dict()
    answer = []
    for j in range(0, len(result), NUMBER_OF_KEYS_PER_PAGE):
        mes = ""
        for i in range(j, j + NUMBER_OF_KEYS_PER_PAGE):
            if (i >= len(result)): continue
            words = {'signed': 'привязан', 'not_signed': 'не привязан'}
            key_status = {'expired': '<b>Истёк</b>', 'new': f'<b>Истекает:</b> {str(*result[i]["expires"])}'}
            if str(*result[i]['status']) == 'signed':
                mes += f"{str(*result[i]['key'])}\n<b>На имя:</b> {str(*result[i]['name'])}\n<b>Из комнаты:</b> {str(*result[i]['room'])}\n<b>Статус:</b> {words[str(*result[i]['status'])]}\n<b>К пользователю:</b> {str(*result[i]['nickname'])}\n<b>Его id:</b> {str(*result[i]['user_id'])}\n{key_status[str(*result[i]['expiration_status'])]}\n\n"
            elif str(*result[i]['status']) == 'not_signed':
                mes += f"{str(*result[i]['key'])}\n<b>На имя:</b> {str(*result[i]['name'])}\n<b>Из комнаты:</b> {str(*result[i]['room'])}\n{key_status[str(*result[i]['expiration_status'])]}\n\n"
        answer.append(mes)
    vars.len_list = len(result)
    vars.return_list = answer