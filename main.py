# from concurrent.futures.process import _MAX_WINDOWS_WORKERS
# from curses.ascii import FS
from asyncio import constants
from cgitb import text
from codecs import ignore_errors
from email import message
import logging
import re
from re import S
from tkinter.messagebox import NO
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import markups
import keygen
from database import Database
from config import token, admin
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.dispatcher.filters import Text
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from keygen import vars
import aioschedule
import asyncio
from aiogram.utils.markdown import hspoiler
from datetime import date, datetime, timedelta
import asyncfuncs
import os
import locale
locale.setlocale(
    category=locale.LC_ALL,
    locale="Russian"
)

NUMBER_OF_KEYS_PER_PAGE = int(3)

class FSMAdmin(StatesGroup):
    room = State()
    name = State()

class FSMList(StatesGroup):
    next = State()
    back = State()
    enterkey = State()

logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
dp = Dispatcher(bot, storage=MemoryStorage())

db = Database('database.db')

def list_return():
    """функция парсит все строки из БД о ключах и возвращает словарь со всеми польхователями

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

def test_key(from_id):
    """Функция проверки истёкшего ключа

    Args:
        from_id (int): id пользователя

    Returns:
        bool: False если ключ истёк; True если ключ не истёк; 'enterkey' если ключ по id не найден
    """
    key = db.users_get(from_id, 'key')[0]
    if key == None:
        return 'enterkey'
    else:
        if db.keys_get(key, 'expiration_status') == 'expired':
            return False
        else: return True

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    if bool(db.users_get(message.from_id, '*')):
        if test_key(message.from_id) == 'enterkey':
            await message.answer('Снова привет, для продолжения работы вам необходима авторизоваться. Связитесь с администратором или пришли мне ноывй ключ:', reply_markup=markups.admins_call_markup)
        elif not test_key(message.from_id):
            await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
    elif not bool(db.users_get(message.from_id, '*')):
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        await FSMList.enterkey.set()
        db.add_user(message.from_id)

@dp.message_handler()
async def status_startup(message: types.Message, state: FSMContext):
    if bool(db.users_get(message.from_id, '*')):
        if test_key(message.from_id) == 'enterkey':
            await message.answer('Снова привет! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
            await FSMList.enterkey.set()
        elif test_key(message.from_id):
            await message.answer('Ты уже привязал(-а) ключ! Все функции Стиралка-бота доступны ;)', reply_markup=markups.user_markup)
        elif not test_key(message.from_id):
            await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
    elif not bool(db.users_get(message.from_id, '*')):
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        await FSMList.enterkey.set()
        db.add_user(message.from_id)

# @dp.message_handler(lambda message: re.fullmatch('\d{3,4}-\w{1,}-\d{6}', message.text))
# async def enterkey(message: types.Message, state: FSMContext):
    
@dp.message_handler(commands=['admin'])
async def admin(message: types.Message):
    if not message.from_id in admin:
        await message.answer('Можешь считать себя крутым хацкером, но у тебя нет прав для использования этой команды :(')
    elif(db.users_get(message.from_id, 'access')[0] != 'admin'):
        db.users_set(message.from_id, 'access', 'admin')
        await message.answer("Активирован профиль администратора ;)\n\tМеню администратора", reply_markup=markups.admin_markup)
    else:
        await message.answer("Ты уже админ! Куда больше то?", reply_markup=markups.admin_markup)

@dp.callback_query_handler(text="keygen", state=None)
async def generate_key(call: types.CallbackQuery):
    await FSMAdmin.room.set()
    await call.message.answer('Введите номер комнаты', reply_markup=markups.cancel)
    await call.answer()

@dp.message_handler(Text(equals='Отмена', ignore_case=True), state='*')
async def exit(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        return
    await state.finish()
    await message.answer("Отменил генерацию ключа", reply_markup=types.ReplyKeyboardRemove())
    await message.answer('Меню администратора', reply_markup=markups.admin_markup)

@dp.message_handler(content_types=['text'], state=FSMAdmin.room)
async def room(message: types.Message, state: FSMContext):
    room = message.text
    try:
        room = int(room)
    except ValueError:
        await message.answer('Некорректно указан номер комнаты! Комната это цифры.')
    if (room < 200 or room >= 500) and room != 1221:
        await message.answer('Эта комната не принадлежит геофаку! Попробуй ещё раз!')
    else:
        async with state.proxy() as data:
            data["room"] = int(message.text)
        await FSMAdmin.next()
        await message.answer('Введите фамилию и имя владельца ключа')

@dp.message_handler(content_types=['text'], state=FSMAdmin.name)
async def name(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data["name"] = message.text
    key = keygen.generate(message.from_id, data)
    await message.answer(f'Создан новый ключ для пользователя {data["name"]} из комнаты {data["room"]}', reply_markup=types.ReplyKeyboardRemove())
    await message.answer("<tg-spoiler>"+key+"</tg-spoiler>", parse_mode="HTML", reply_markup=markups.admin_markup)
    # await message.answer('Меню администратора', reply_markup=markups.admin_markup)
    await state.finish()

@dp.callback_query_handler(text="keys", state=None)
async def list_keys(call: types.CallbackQuery):
    list_return()
    answer = vars.return_list
    vars.list_number = 0
    await call.message.answer(text=str(answer[vars.list_number]), parse_mode="HTML", reply_markup=markups.list_next_markup) #+ "Всего ключей: " + str(len(answer[1]))
    await call.answer()

@dp.callback_query_handler(text="next", state=None)
async def list_next(call: types.CallbackQuery):
    answer = vars.return_list
    vars.list_number += 1
    if (vars.list_number >= len(answer)-1):
        await call.message.edit_text(text=str(answer[vars.list_number]) + "Всего ключей: " + str(vars.len_list), parse_mode="HTML", reply_markup=markups.list_back_markup)
    else:
        await call.message.edit_text(text=str(answer[vars.list_number]), parse_mode="HTML", reply_markup=markups.list_back_next_markup) #+ "Всего ключей: " + str(len(answer[1]))
    await call.answer()

@dp.callback_query_handler(text="back", state=None)
async def list_next(call: types.CallbackQuery):
    answer = vars.return_list
    vars.list_number -= 1
    if (vars.list_number < 1):
        await call.message.edit_text(text=str(answer[0]), parse_mode="HTML", reply_markup=markups.list_next_markup)
    else:
        await call.message.edit_text(text=str(answer[vars.list_number]), parse_mode="HTML", reply_markup=markups.list_back_next_markup) #+ "Всего ключей: " + str(len(answer[1]))
    await call.answer()

@dp.callback_query_handler(text='go_back', state=None)
async def admin_console(call: types.CallbackQuery):
    await call.message.answer("Меню админа", reply_markup=markups.admin_markup)
    await call.answer()

@dp.callback_query_handler(text="exit", state=None)
async def exit(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'access', 'user')
    # await call.message.delete()
    await call.message.answer('Меню пользователя', reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(text='sign', state=None)
async def sign_up(call: types.CallbackQuery):
    if test_key(call.message.chat.id):
        await call.answer("Запись")
    else:
        await call.message.answer("Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ: ", reply_markup=markups.admins_call_markup)

@dp.callback_query_handler(text='profile', state=None)
async def profile(call: types.CallbackQuery):
    key = db.users_get(call.message.chat.id, 'key')[0]
    name = db.keys_get(key, 'name')[0]
    room = db.keys_get(key, 'room')[0]
    expires = db.keys_get(key, 'expires')[0]
    await call.message.answer(f'<b>Твой ключ:</b> {key}\n<b>На имя:</b> {name}\n<b>Твоя комната:</b> {room}\n<b>Твой ключ истекает:</b> {expires}', parse_mode="HTML", reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(text='newkey', state=None)
async def new_key(call: types.CallbackQuery):
    await call.message.answer("Пришли мне новый ключ: ", reply_markup=markups.cancel_markup)
    await call.answer()

@dp.callback_query_handler(text='cancel', state=None)
async def cancel(call: types.CallbackQuery):
    await call.message.answer("Меню пользователя", reply_markup=markups.user_markup)
    await call.answer('Отмена привязки нового кчюча')

@dp.callback_query_handler(text)  
# @dp.message_handler()
# async def photo(message: types.Message):
#     reply_markup = InlineKeyboardMarkup().add(
#         InlineKeyboardButton(text="Изменить текст", callback_data="edit_text_all")
#     )
#     await message.answer("Начальный текст", reply_markup=reply_markup)

# @dp.callback_query_handler(text="edit_text_all")
# async def photo_update(query: types.CallbackQuery):
#     reply_markup = InlineKeyboardMarkup().add(
#         InlineKeyboardButton(text="Updated button", callback_data="dont_click_me")
#     )
#     await query.message.edit_text("Изменил текст", reply_markup=reply_markup)
# @dp.message_handler()
# async def logic(message: types.Message):
#     """функция обработки любого сообщения от пользователя

#     Args:
#         message (types.Message): message от пользователя
#     """

#     status = db.users_get(message.from_id, 'status')[0]
#     access = db.users_get(message.from_id, 'access')[0]
#     key = db.users_get(message.from_id, 'key')[0]
#     expiration_status = db.keys_get(key, 'expiration_status')


#     if access == 'admin':
        
#         if message.text == 'Сгенерировать ключ':
#             db.users_set(message.from_id, 'status', 'waiting for room')
#             await message.answer('Введите номер комнаты')
#         elif message.text == 'Список ключей':
#             result = db.keys_get_all('key, name, room, status, expires, expiration_status, user_id, nickname')
#             for i in range(len(result)):
#                 words = {'signed': 'привязан', 'not_signed': 'не привязан'}
#                 expires = result[i][4]
#                 key_status = {'expired': '<b>Истёк</b>', 'new': f'<b>Истекает:</b> {expires}'}
#                 if result[i][3] == 'signed':
#                     answer = f'{result[i][0]}\n\n<b>На имя:</b> {result[i][1]}\n<b>Из комнаты:</b> {result[i][2]}\n<b>Статус:</b> {words[result[i][3]]}\n<b>К пользователю:</b> {result[i][7]}\n<b>Его id:</b> {result[i][6]}\n{key_status[result[i][5]]}'
#                 elif result[i][3] == 'not_signed':
#                     answer = f'{result[i][0]}\n\n<b>На имя:</b> {result[i][1]}\n<b>Из комнаты:</b> {result[i][2]}\n<b>Статус:</b> {words[result[i][3]]}\n{key_status[result[i][5]]}'
#                 await message.answer(answer, parse_mode="HTML")
#         elif message.text == 'Выход':
#             db.users_set(message.from_id, 'access', 'user')
#             db.users_set(message.from_id, 'status', 'signed')
#             await message.answer('Ты снова простой смертный ;(', reply_markup=markup
#.user_main)

#         if status == 'waiting for room':
#             room = message.text
#             try:
#                 room = int(room)
#             except ValueError:
#                 await message.answer('Некорректно указан номер комнаты!')
#             if (room < 200 or room >= 500) and room != 1221:
#                 await message.answer('Эта комната не принадлежит геофаку!')
#             else:
#                 vars.room = room
#                 db.users_set(message.from_id, 'status', 'waiting for name')
#                 await message.answer('Введите фамилию и имя владельца ключа')

#         if status == 'waiting for name':
#             name = message.text
#             vars.name = name
#             db.users_set(message.from_id, 'status', 'signed')
#             key = keygen.generate(message.from_id)
#             await message.answer(f'Создан новый ключ для пользователя {vars.name} из комнаты {vars.room}')
#             await message.answer(key)


#     elif access == 'user':

#         if expiration_status == 'expired' and status != 'enterkey':
#             await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
#             db.users_set(message.from_id, 'status', 'enterkey')

#         if status == 'enterkey':
#             vars.key = message.text
#             if not len(db.keys_get(vars.key, '*')):
#                 await message.answer('Такого ключа не существует :(\nПовторите ввод:')
#             elif db.keys_get(vars.key, 'status')[0] != 'not_signed':
#                 await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
#             elif db.keys_get(vars.key, 'expiration_status')[0] == 'expired':
#                 await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
#             else:
#                 name = db.keys_get(vars.key, 'name')[0]
#                 room = db.keys_get(vars.key, 'room')[0]
#                 await message.answer(f'Ключ на имя {name}, комната {room}. Привязать?', reply_markup=markup
#.yesno)
#                 db.users_set(message.from_id, 'status', 'key_yesno_wait_1')

#         if status == 'key_yesno_wait_1':
#             if message.text == 'Да':
#                 db.users_set(message.from_id, 'nickname', message.from_user.username)
#                 db.users_set(message.from_id, 'key', vars.key)
#                 db.keys_set(vars.key, 'status', 'signed')
#                 db.keys_set(vars.key, 'user_id', message.from_id)
#                 db.keys_set(vars.key, 'nickname', message.from_user.username)
#                 await message.answer('Ты успешно авторизовался(-ась)! Теперь тебе доступны все функции Стиралка-бота ;)', reply_markup=markup
#.user_main)
#                 db.users_set(message.from_id, 'status', 'signed')
#             if message.text == 'Нет':
#                 await message.answer('Тогда обратись к администратору или введи другой ключ:')
#                 db.users_set(message.from_id, 'status', 'enterkey')                
#         if status == 'signed':
#             if message.text == 'Записаться на стирку':
#                 db.users_set(message.from_id, 'status', 'signed')
#                 await message.answer('Выберите день записи:')
#                 vars.msg = await message.answer(keygen.daylist(0), reply_markup=markup
#.nextback)
#                 await message.edit_text("ТЕКСТ")
#                 db.users_set(message.from_id, 'status', 'waiting for date')
#             elif message.text == 'Мой профиль':
#                 key = db.users_get(message.from_id, 'key')[0]
#                 name = db.keys_get(key, 'name')[0]
#                 room = db.keys_get(key, 'room')[0]
#                 expires = db.keys_get(key, 'expires')[0]
#                 await message.answer(f'<b>Твой ключ:</b> {key}\n<b>На имя:</b> {name}\n<b>Твоя комната:</b> {room}\n<b>Твой ключ истекает:</b> {expires}', parse_mode="HTML")
#             elif message.text == 'Сменить ключ':
#                 db.users_set(message.from_id, 'status', 'enternewkey') 
#                 await message.answer('Пришли мне новый ключ:', reply_markup=markup
#.cancel)

#         if status == 'waiting for date':
#             if message.text == 'Далее':
#                 vars.flag += 1
#                 await message.edit_text("ТЕКСТ")

#         if status == 'enternewkey':
#             if message.text == 'Отмена':
#                 db.users_set(message.from_id, 'status', 'signed')
#                 await message.answer('Хорошо, не переживай, твой старый ключ ещё привязан.', reply_markup=markup
#.user_main)
#             else:
#                 vars.key = message.text
#                 if not len(db.keys_get(vars.key, '*')):
#                     await message.answer('Такого ключа не существует :(\nПовторите ввод:')
#                 elif db.keys_get(vars.key, 'status')[0] != 'not_signed':
#                     await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
#                 elif db.keys_get(vars.key, 'expiration_status')[0] == 'expired':
#                     await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
#                 else:
#                     name = db.keys_get(vars.key, 'name')[0]
#                     room = db.keys_get(vars.key, 'room')[0]
#                     await message.answer(f'Ключ на имя <b>{name}</b>, комната <b>{room}</b>. Привязать?', reply_markup=markup
#.yesno, parse_mode="HTML")
#                     db.users_set(message.from_id, 'status', 'key_yesno_wait_2')

#         if status == 'key_yesno_wait_2':
#             if message.text == 'Да':
#                 db.users_set(message.from_id, 'key', vars.key)
#                 db.keys_set(vars.key, 'status', 'signed')
#                 db.keys_set(key, 'status', 'not_signed')
#                 db.keys_set(vars.key, 'user_id', message.from_id)
#                 db.keys_set(vars.key, 'nickname', message.from_user.username)
#                 await message.answer('Ты успешно сменил(-а) ключ! Теперь тебе снова доступны все функции Стиралка-бота ;)', reply_markup=markup
#.user_main)
#                 db.users_set(message.from_id, 'status', 'signed')
#             if message.text == 'Нет':
#                 await message.answer('Тогда обратись к администраторам (ссылки ниже) или введи другой ключ:', reply_markup=markup
#.cancel)
#                 await message.answer('https://t.me/MacSurmak', reply_markup=markup
#.cancel)
#                 await message.answer('https://t.me/xsyushaaa', reply_markup=markup
#.cancel)
#                 db.users_set(message.from_id, 'status', 'enternewkey')

async def everyday_expiration():
    """функция проверки срока ключа
    """
    people = await keygen.update_expiration_status()
    date_now = datetime.now().strftime('%Y%m%d')
    words = {7: 'истекает через 7 дней',
    6: 'истекает через 6 дней',
    5: 'истекает через 5 дней',
    4: 'истекает через 4 дня',
    3: 'истекает через 3 дня',
    2: 'истекает через 2 дня',
    1: 'истекает завтра',
    0: 'истёк'}
    if people:
        for i in people:
            key = i[1]
            expires = db.keys_get(key, 'expires')[0].split('.')
            date_exp = f'{expires[-1]}{expires[-2]}{expires[-3]}'
            diff = int(date_exp) - int(date_now)
            id = i[0]
            try:
                await bot.send_message(id, f'Срок действия твоего ключа {words[diff]}! Обратись к администратору, чтобы получить новый.')
            except Exception:
                pass

async def scheduler():
    aioschedule.every(1).days.at('11:00').do(everyday_expiration)
    aioschedule.every(1).days.at('01:00').do(asyncfuncs.make_days)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)

async def on_startup(_):
    asyncio.create_task(scheduler())
    await keygen.update_expiration_status()

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True, on_startup=on_startup)