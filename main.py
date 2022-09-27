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
import functions
from database import Database
from config import token, admin
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.dispatcher.filters import Text
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from functions import vars, list_return, test_key, make_days
import aioschedule
import asyncio
from aiogram.utils.markdown import hspoiler
from datetime import date, datetime, timedelta
import asyncfuncs
import os
import locale


#####################################################
# Создание основных объектов программы
#####################################################
locale.setlocale(category=locale.LC_ALL, locale="Russian")
logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
dp = Dispatcher(bot, storage=MemoryStorage())
db = Database('database.db')

# @dp.callback_query_handler(lambda call: db.keys_get(db.users_get(call.message.chat.id, 'key')[0], 'status')[0] == 'expired', lambda call: db.users_get(call.message.chat.id, 'status')[0] != 'enternewkey')
# async def set_key_yes(call: types.CallbackQuery):
#     db.users_set(call.message.chat.id, 'status', 'enternewkey')
#     await call.message.edit_text("Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ: ", reply_markup=markups.admins_call_markup)
    

#####################################################
# Обработка команды /start и дальнейшего ввода ключа
#####################################################
@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    """ответ на хендлер start, по сути, старт приветствует юзера и предлагает ввести ключ

    Args:
        message (types.Message): message от пользователя
    """
    if db.users_get(message.from_id, '*'):
        if db.users_get(message.from_id, 'status')[0] == 'enterkey':
            await message.answer('Снова привет! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        else: 
            if not test_key(message.from_id):
                await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
            else:
                await message.answer('Ты уже привязал(-а) ключ! Все функции Стиралка-бота доступны ;)', reply_markup=markups.user_markup)
    elif not db.users_get(message.from_id, '*'):
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        db.users_add(message.from_id)       
        db.users_set(message.from_id, 'nickname', message.from_user)

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'enterkey')
async def status_startup(message: types.Message):
    """Хендлер активируется, только если у пользователя статус 'enterkey'

    Args:
        message (types.Message): message от пользователя
    """
    key = message.text
    if not len(db.keys_get(key, '*')):
        await message.answer('Такого ключа не существует :(\nПовторите ввод:')
    elif db.keys_get(key, 'status')[0] != 'not_signed':
        await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
    elif db.keys_get(key, 'expiration_status')[0] == 'expired':
        await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
    else:
        name = db.keys_get(key, 'name')[0]
        room = db.keys_get(key, 'room')[0]
        await message.answer(f'Ключ на имя {name}, комната {room}. Привязать?', reply_markup=markups.yesno_markup)
        db.users_set(message.from_id, 'key', key)

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enterkey', text='yes')
async def set_key_yes(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    key = db.users_get(call.message.chat.id, 'key')[0]
    db.keys_set(key, 'status', 'signed')
    db.keys_set(key, 'user_id', call.message.chat.id)
    db.keys_set(key, 'nickname', call.message.chat.username)
    await call.message.edit_text(text='Ты успешно авторизовался(-ась)! Теперь тебе доступны все функции Стиралка-бота ;)', reply_markup=markups.user_markup)

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enterkey', text='no')
async def set_key_no(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'key', None)
    await call.message.edit_text(text='Повтори ввод или свяжись с админами:', reply_markup=None)


#####################################################
# Обработка команды /admin и всех админских функций
#####################################################  
@dp.message_handler(commands=['admin'])
async def admin_command(message: types.Message):
    if not message.from_id in admin:
        await message.answer('Можешь считать себя крутым хацкером, но у тебя нет прав для использования этой команды :(')
    elif(db.users_get(message.from_id, 'access')[0] != 'admin'):
        db.users_set(message.from_id, 'access', 'admin')
        await message.answer("Активирован профиль администратора ;)", reply_markup=markups.admin_markup)
    else:
        await message.answer("Ты уже админ! Куда больше-то?", reply_markup=markups.admin_markup)

###### Выход из меню ######
@dp.callback_query_handler(text="exit")
async def exit(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'access', 'user')
    await call.message.edit_text('Теперь ты снова простой смертный :(', reply_markup=markups.user_markup)
    await call.answer()

###### Генерация ключа ######
@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', text="keygen")
async def generate_key(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'room')
    await call.message.edit_text('Введите номер комнаты', reply_markup=markups.cancel_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', text="cancel")
async def cancel(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    db.users_set(call.message.chat.id, 'saved_info', None)
    await call.message.edit_text("Отменил генерацию ключа", reply_markup=markups.admin_markup)

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'room')
async def room(message: types.Message):
    room = message.text
    try:
        room = int(room)
    except ValueError:
        await message.answer('Некорректно указан номер комнаты! Комната это цифры.')
    if (room < 200 or room >= 500) and room != 1221:
        await message.answer('Эта комната не принадлежит геофаку! Попробуй ещё раз!')
    else:
        db.users_set(message.from_id, 'saved_info', room)
        db.users_set(message.from_id, 'status', 'name')
        await message.answer('Введите фамилию и имя владельца ключа', reply_markup=markups.cancel_markup)

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'name')
async def name(message: types.Message):
    room = db.users_get(message.from_id, 'saved_info')[0]
    data = {'room': room, 'name': message.text}
    key = functions.generate(message.from_id, data)
    await message.answer(f'<tg-spoiler>{key}</tg-spoiler>', parse_mode="HTML", reply_markup=None)
    db.users_set(message.from_id, 'status', 'signed')
    db.users_set(message.from_id, 'saved_info', None)
    await message.answer(f'Был создан новый ключ для пользователя {data["name"]} из комнаты {data["room"]}', reply_markup=markups.admin_markup)

###### Список ключей ######
@dp.callback_query_handler(text="keys")
async def list_keys(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'keys_list')
    answer = list_return()
    vars.list_number = 0
    if 3*(vars.list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(vars.list_number+1)
    else:
        page_max = len(db.keys_get_all())
    await call.message.edit_text(text=f'{answer[vars.list_number]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_next_markup) #+ 
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="next")
async def list_next(call: types.CallbackQuery):
    answer = list_return()
    vars.list_number += 1
    if 3*(vars.list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(vars.list_number+1)
    else:
        page_max = len(db.keys_get_all())
    if (vars.list_number >= len(answer)-1):
        await call.message.edit_text(text=f'{answer[vars.list_number]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_back_markup)
    else:
        await call.message.edit_text(text=f'{answer[vars.list_number]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_back_next_markup) #+ "Ключи: {page_max}/{ + str(len(answer[1]))
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="back")
async def list_next(call: types.CallbackQuery):
    answer = list_return()
    vars.list_number -= 1
    if 3*(vars.list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(vars.list_number+1)
    else:
        page_max = len(db.keys_get_all())
    if (vars.list_number < 1):
        await call.message.edit_text(text=f'{answer[vars.list_number]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_next_markup)
    else:
        await call.message.edit_text(text=f'{answer[vars.list_number]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_back_next_markup) #+ "Ключи: {page_max}/{ + str(len(answer[1]))
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text='go_back')
async def admin_console(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    await call.message.edit_text("Что прикажешь делать дальше?", reply_markup=markups.admin_markup)
    await call.answer()


#####################################################
# Обработка пользовательского функционала (наконец-то)
#####################################################  

###### Вывод профиля ######
@dp.callback_query_handler(text='profile')
async def profile(call: types.CallbackQuery):
    key = db.users_get(call.message.chat.id, 'key')[0]
    name = db.keys_get(key, 'name')[0]
    room = db.keys_get(key, 'room')[0]
    expires = db.keys_get(key, 'expires')[0]
    remaining = db.users_get(call.message.chat.id, 'remaining')[0]
    await call.message.edit_text(f'<b>Осталось стирок:</b> {remaining}\n<b>Твой ключ:</b> <tg-spoiler>{key}</tg-spoiler>\n<b>На имя:</b> {name}\n<b>Твоя комната:</b> {room}\n<b>Твой ключ истекает:</b> {expires}', parse_mode="HTML", reply_markup=markups.user_markup)
    await call.answer()

###### Смена ключа ######
@dp.callback_query_handler(text='newkey')
async def new_key(call: types.CallbackQuery):
    await call.message.edit_text("Пришли мне новый ключ: ", reply_markup=markups.cancel_markup)
    db.users_set(call.message.chat.id, 'status', 'enternewkey')
    await call.answer()

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'enternewkey')
async def status_startup(message: types.Message):
    """Хендлер активируется, только если у пользователя статус 'enternewkey'

    Args:
        message (types.Message): message от пользователя
    """
    key = message.text
    old_key = db.users_get(message.from_id, 'key')[0]
    if not len(db.keys_get(key, '*')):
        await message.answer('Такого ключа не существует :(\nПовторите ввод:')
    elif db.keys_get(key, 'status')[0] != 'not_signed':
        await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
    elif db.keys_get(key, 'expiration_status')[0] == 'expired':
        await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
    else:
        name = db.keys_get(key, 'name')[0]
        room = db.keys_get(key, 'room')[0]
        await message.answer(f'Ключ на имя {name}, комната {room}. Привязать?', reply_markup=markups.yesno_markup)
        db.users_set(message.from_id, 'key', key)
        db.users_set(message.from_id, 'saved_info', old_key)

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enternewkey', text='yes')
async def set_key_yes(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    key = db.users_get(call.message.chat.id, 'key')[0]
    old_key = db.users_get(call.message.chat.id, 'saved_info')[0]
    db.users_set(call.message.chat.id, 'saved_info', None)
    db.keys_set(key, 'status', 'signed')
    db.keys_set(old_key, 'status', 'not_signed')
    db.keys_set(key, 'user_id', call.message.chat.id)
    db.keys_set(key, 'nickname', call.message.chat.username)
    await call.message.edit_text(text='Ты успешно сменил(-а) ключ! Теперь тебе снова доступны все функции Стиралка-бота ;)', reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enternewkey', text='no')
async def set_key_no(call: types.CallbackQuery):
    old_key = db.users_get(call.message.chat.id, 'key')[0]
    db.users_set(call.message.chat.id, 'key', old_key)    
    db.users_set(call.message.chat.id, 'saved_info', None)    
    await call.message.edit_text(text='Повтори ввод или свяжись с админами:', reply_markup=markups.cancel_markup)
    await call.answer()

@dp.callback_query_handler(text='cancel')
async def cancel(call: types.CallbackQuery):
    await call.message.edit_text('Окей, вернул в меню. Что прикажешь делать дальше?', reply_markup=markups.user_markup)
    await call.answer()

###### Связь с админами ######
@dp.callback_query_handler(text='admins')
async def admins(call: types.CallbackQuery):
    await call.message.edit_text("Ссылки на админов: ", reply_markup=markups.admins_call_markup)
    await call.answer()

@dp.callback_query_handler(text='go_back')
async def exit_to_user(call: types.CallbackQuery):
    await call.message.edit_text("Меню пользователя", reply_markup=markups.user_markup)
    await call.answer()

###### Запись на стирку ######
@dp.callback_query_handler(text='sign')
async def sign_up(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'sign_list')
    vars.list_number = 0
    await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_next_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text="next")
async def list_next(call: types.CallbackQuery):
    vars.list_number += 3
    if vars.list_number >= 12:
        vars.list_number = 12
        # vars.list_number_time = 12
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_back_markup)
    else:
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_back_next_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text="back")
async def list_next(call: types.CallbackQuery):
    vars.list_number -= 3
    if vars.list_number <= 0:
        vars.list_number = 0
        # vars.list_number_time = 0
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_next_markup)
    else:
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_back_next_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='go_back')
async def list_back(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    await call.message.edit_text("Что прикажешь делать дальше?", reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='first_day')
async def list_first_day(call: types.CallbackQuery):
    await call.message.edit_text(f"{functions.daylist(vars.list_number)}", reply_markup=markups.list_time_return)
    await call.answer()
    
@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='second_day')
async def list_second_day(call: types.CallbackQuery):
    await call.message.edit_text(f"{functions.daylist(vars.list_number+1)}", reply_markup=markups.list_time_return)
    vars.list_number += 1
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='third_day')
async def list_third_day(call: types.CallbackQuery):
    await call.message.edit_text(f"{functions.daylist(vars.list_number+2)}", reply_markup=markups.list_time_return)
    vars.list_number += 2
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='return')
async def list_return_day(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'sign_list')
    if vars.list_number <= 0:
        vars.list_number = 0
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_next_markup)
    elif vars.list_number >= 12:
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_back_markup)
    else:
        await call.message.edit_text(f'1 день\n{functions.daylist(vars.list_number)}\n2 день\n{functions.daylist(vars.list_number+1)}\n3 день\n{functions.daylist(vars.list_number+2)}\n', reply_markup=markups.list_back_next_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='7-9')
async def one_time(call: types.CallbackQuery):
    date_today = (date.today() + timedelta(days=vars.list_number)).strftime("%Y-%m-%d")
    if db.get_anything(date_today + ' ' + functions.times[0].strftime('%H:%M:%S'), 'flag')[0]:
        await call.answer('Время занято')
    else:
        db.set_anything(date_today + ' ' + functions.times[0].strftime('%H:%M:%S'), True)
        await call.message.edit_text("Запись...", reply_markup=markups.list_time_return)
    await call.answer()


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
    people = await functions.update_expiration_status()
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
    aioschedule.every(1).days.at('01:00').do(make_days)
    aioschedule.every(1).days.at('07:00').do(make_days)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)

async def on_startup(_):
    asyncio.create_task(scheduler())
    await functions.update_expiration_status()
    await make_days()

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True, on_startup=on_startup)