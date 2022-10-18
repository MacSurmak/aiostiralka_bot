from itertools import count
from math import remainder
from unittest import result
import uuid
from database import Database
from datetime import datetime
import random
import numpy
from datetime import date, datetime, timedelta
import aioschedule
import asyncio
import datetime

NUMBER_OF_KEYS_PER_PAGE = int(3)

db = Database('database.db')

times = [
    datetime.time(7, 0),
    datetime.time(9, 30),
    datetime.time(12, 0),
    datetime.time(14, 30),
    datetime.time(17, 0),
    datetime.time(19, 30),
    datetime.time(21, 45)
]

weekdays = {
    1: 'понедельник',
    2: 'вторник',
    3: 'среда',
    4: 'четверг',
    5: 'пятница',
    6: 'суббота',
    7: 'воскресенье'
}

class vars: 
    """Этот класс с переменными пользователя,

    room(int) - комната 

    name(string) - имя
    """
    EMOJI = ['😭','😞','😢','😔','😩','😤','😡','😦','😪','🥴','😵','🙄','😿','🙀','👄','¿quieres? 🫵']

def generate(user, data):
    """Функция генерации индивидуального ключа

    Args:
        user (int): ID аккаунта телеграм
    """
    #key = str(uuid.uuid4())
    names = str(data["name"]).split(' ')
    random_integer_array = numpy.random.random_integers(0, 9, 6)
    key = str(data["room"]) + "-" + str(names[0]).lower() + "-" + ''.join(str(x) for x in random_integer_array)
    db.keys_add(key)
    db.keys_set(key, 'generated_by', user)
    db.keys_set(key, 'room', data["room"])
    db.keys_set(key, 'name', data["name"])
    db.keys_set(key, 'expires', '31.12.2022')
    return(key)

async def update_expiration_status():
    result = db.keys_get_all()
    people = []
    for i in range(len(result)):
        key = result[i]['key'][0]
        expires = result[i]['expires'][0].split('.')
        status = result[i]['status'][0]
        id = result[i]['user_id'][0]
        date_exp = f'{expires[-1]}{expires[-2]}{expires[-3]}'
        date_now = datetime.datetime.now().strftime('%Y%m%d')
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
    for i in times:
        if datetime.datetime.strptime((db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_start')[0]), "%Y-%m-%d %H:%M:%S") < datetime.datetime.now() and not db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'flag')[0]:
            answer = "❌"
            db.times_set((date_today + ' ' + i.strftime('%H:%M:%S')), "flag", 1)
            db.times_set((date_today + ' ' + i.strftime('%H:%M:%S')), "room", " ---")
            db.times_set((date_today + ' ' + i.strftime('%H:%M:%S')), "name", "---")
        if  db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'flag')[0]:
            answer = '❌' + " " + str(db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'name')[0]).split(' ')[0] + ", " + str(db.get_anything(date_today + ' ' + i.strftime('%H:%M:%S'), 'room')[0])
        else:
            answer = '✅'
        all_time_today += (db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_start')[0].strftime('%H:%M')) + " - " + db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_end')[0].strftime('%H:%M') + " " + answer + '\n'
    return f"<b>------ {db.get_times(date_today + ' ' + i.strftime('%H:%M:%S'), 'datetime_start')[0].strftime('%d %b - %A')} ------</b>" + "\n" + all_time_today

def daylist_for_buttons(number):
    date_today = (date.today() + timedelta(days=number)).strftime("%d %b, %a") #изменить
    return str(date_today)

def sign_up(time_num, user_id):
    """Функция записи на время

    Args:
        time_num (int): номер времени от 0 до 6, где 0 это 7-9, а 6 это 21:45-23:45
        user_id (int): ключ пользователя

    Returns:
        string: 
    """
    remaining =  db.users_get(user_id, 'remaining')[0]
    list_number_time = db.users_get(user_id, "list_number_time")[0]
    date_today = (date.today() + timedelta(days=list_number_time)).strftime("%Y-%m-%d")
    key = db.users_get(user_id, 'key')[0]
    name = db.keys_get(key, 'name')[0]
    room = db.keys_get(key, 'room')[0]
    if db.get_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), 'flag')[0]:
        return "время"
    elif not db.get_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), 'flag')[0] and remaining > 0:
        db.set_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), "flag", True)
        db.set_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), "name", name)
        db.set_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), "room", room)
        db.set_anything(date_today + ' ' + times[time_num].strftime('%H:%M:%S'), "id_user", user_id)
        if remaining == 2:
            db.users_set(user_id, 'first_sign', datetime.datetime.now())
        db.users_set(user_id, 'remaining', remaining-1)
        db.users_set(user_id, 'status_sign', False)
        return "успешно"
    elif remaining == 0:
        return "лимит"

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
        if db.keys_get(key, 'expiration_status')[0] == 'expired':
            return False
        else: return True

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
    result = db.keys_get_all()
    answer = []
    count = 0
    for j in range(0, len(result), NUMBER_OF_KEYS_PER_PAGE):
        mes = ""
        for i in range(j, j + NUMBER_OF_KEYS_PER_PAGE):
            if (i >= len(result)): continue
            words = {'signed': 'привязан', 'not_signed': 'не привязан'}
            key_status = {'expired': '<b>Истёк</b>', 'new': f'<b>Истекает:</b> {str(*result[i]["expires"])}'}
            count += 1
            if count > 3: count = 1
            if str(*result[i]['status']) == 'signed':
                mes += f"{count} ключ\n<tg-spoiler>{str(*result[i]['key'])}</tg-spoiler>\n<b>На имя:</b> {str(*result[i]['name'])}\n<b>Из комнаты:</b> {str(*result[i]['room'])}\n<b>Статус:</b> {words[str(*result[i]['status'])]}\n<b>К пользователю:</b> {str(*result[i]['nickname'])}\n<b>Его id:</b> {str(*result[i]['user_id'])}\n{key_status[str(*result[i]['expiration_status'])]}\n\n"
            elif str(*result[i]['status']) == 'not_signed':
                mes += f"{count} ключ\n<tg-spoiler>{str(*result[i]['key'])}</tg-spoiler>\n<b>На имя:</b> {str(*result[i]['name'])}\n<b>Из комнаты:</b> {str(*result[i]['room'])}\n{key_status[str(*result[i]['expiration_status'])]}\n\n"
        answer.append(mes)
    return answer

def list_edit(number):
    result = db.keys_get_all()
    answer = ''
    words = {'signed': 'привязан', 'not_signed': 'не привязан'}
    key_status = {'expired': '<b>Истёк</b>', 'new': f'<b>Истекает:</b> {str(*result[number]["expires"])}'}
    if str(*result[number]['status']) == 'signed':
        answer = f"<tg-spoiler>{str(*result[number]['key'])}</tg-spoiler>\n<b>На имя:</b> {str(*result[number]['name'])}\n<b>Из комнаты:</b> {str(*result[number]['room'])}\n<b>Статус:</b> {words[str(*result[number]['status'])]}\n<b>К пользователю:</b> {str(*result[number]['nickname'])}\n<b>Его id:</b> {str(*result[number]['user_id'])}\n{key_status[str(*result[number]['expiration_status'])]}\n\n"
    elif str(*result[number]['status']) == 'not_signed':
        answer = f"<tg-spoiler>{str(*result[number]['key'])}</tg-spoiler>\n<b>На имя:</b> {str(*result[number]['name'])}\n<b>Из комнаты:</b> {str(*result[number]['room'])}\n{key_status[str(*result[number]['expiration_status'])]}\n\n"
    return [str(*result[number]['key']), answer]

async def make_days():
    today = datetime.datetime.today()
    if today.time().hour > 7:
        today = datetime.datetime(today.year, today.month, today.day, 0, 0)
        delta = datetime.timedelta(days=1)
        today = today + delta
    else:
        today = datetime.datetime(today.year, today.month, today.day, 0, 0)
    num = len(db.times_get_all('*', today))
    needed_rows = 105 - num
    needed_days = int(needed_rows / 7)

    for day in range(needed_days, 0, -1):    
        day_shift = 15 - day
        delta = datetime.timedelta(days = day_shift)    
        out_day = today + delta
        weekday = weekdays[out_day.isoweekday()]
        for i in times:
            delta_time = datetime.timedelta(hours=i.hour, minutes=i.minute)
            time = out_day + delta_time
            delta_time_end = datetime.timedelta(hours=2)
            time_end = time + delta_time_end
            db.add_times_start(time)
            db.times_set(time, 'datetime_end', time_end)
            db.times_set(time, 'weekday', weekday)