from asyncio import constants
from cgitb import text
from codecs import ignore_errors
from email import message
import logging
import re
from re import S
from tkinter.messagebox import NO
from unittest import result
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from numpy import var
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
import locale
import random
from random_dickpic import rdm
from edit_photo import add_text
import database

###### Список задач ######
#Сделать редактирование ключей для админа (при неполной странице заблокировать кнопку)
#Уведомления о начале и конце стирки
#Автоматизация дат сгнивших ключей
"""#Кнопка отзывы и предложения +"""
#Невозможность записатсья на время, которое прошло
#Удаление записи
#Рассылка всем пользователям админами
#Спрашивать об уведомлениях 
"""#Фикс бага с беседами +"""
"""#Выводить в профиль сколько времени до новых записей"""
"""#Баг фикс с неправильным листанием, локальные переменные"""
#Запустить beta тест


#####################################################
# Создание основных объектов программы
#####################################################
PUTH = "database.db"
locale.setlocale(category=locale.LC_ALL, locale="ru_RU.UTF-8")
logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
database.create_connection(PUTH)
dp = Dispatcher(bot, storage=MemoryStorage())
db = Database('database.db')

@dp.message_handler(lambda message: message.chat.id < 0)
async def error_(message: types.Message):
    if(message.chat.id != admin[0]):
        await message.answer(f"Используте бота в личных сообщениях, здесь он не работает\n<a href='https://t.me/stiralka_msu_bot'>Ссылка на личные сообщения со мной</a>", parse_mode="HTML")
        await bot.leave_chat(message.chat.id)

@dp.callback_query_handler(lambda call: (db.keys_get(db.users_get(call.message.chat.id, 'key')[0], 'expiration_status')[0] == 'expired'), lambda call: db.users_get(call.message.chat.id, 'status')[0] != 'enternewkey', lambda call: call.data == 'sign', lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'user')
async def set_key_yes(call: types.CallbackQuery):
    emoji_num = db.users_get(call.message.chat.id, "emoji_num")[0]
    await call.message.edit_text(f"Срок действия твоего ключа истёк! Свяжись с администратором и замени ключ. {vars.EMOJI[emoji_num]}", reply_markup=markups.user_markup)
    emoji_num += 1
    if emoji_num == len(vars.EMOJI):
        emoji_num = 0
    db.users_set(call.message.chat.id, "emoji_num", emoji_num)
    await call.answer()

@dp.callback_query_handler(lambda call: (db.keys_get(db.users_get(call.message.chat.id, 'key')[0], 'expiration_status')[0] == 'удалён'), lambda call: db.users_get(call.message.chat.id, 'status')[0] != 'enternewkey', lambda call: call.data == 'sign', lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'user')
async def error_del_key(call: types.CallbackQuery):
    emoji_num = db.users_get(call.message.chat.id, "emoji_num")[0]
    await call.message.edit_text(f'Твой ключ удалили, напиши админу {vars.EMOJI[emoji_num]}', reply_markup=markups.admins_call_markup)
    emoji_num += 1
    if emoji_num == len(vars.EMOJI):
        emoji_num = 0
    db.users_set(call.message.chat.id, "emoji_num", emoji_num)
    await call.answer()

##### Пасхалка ######
@dp.message_handler(commands=['пиздец', 'pizdec'])
async def start(message: types.Message):
    await message.answer("Пиздец, ты как додумался? Сейчас, подожди.")
    word = rdm()
    add_text('import_photo', '000001.jpg')
    await bot.send_photo(message.from_id, photo=open('import_photo/save1.png', 'rb'))
    await message.answer(f"Твой пиздец готов, по запросу: {word}", reply_markup=markups.pizdec_cansel)
    await bot.send_photo(admin[0], photo=open('import_photo/save1.png', 'rb'), caption=f'Пользователь {message.chat.full_name} {message.chat.mention} нашёл поскахлу!\nЗапрос: {word}')
    

###### Вызов меню ######
@dp.message_handler(commands=['menu'])
async def start(message: types.Message):
    await message.answer("Меню пользователя", reply_markup=markups.user_markup)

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
            await message.answer('Ты уже привязал(-а) ключ! Все функции Стиралка-бота доступны ;)', reply_markup=markups.user_markup)
        db.users_set(message.from_id, 'nickname', message.chat.full_name)
    elif not db.users_get(message.from_id, '*'):
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)', reply_markup=markups.faq)
        db.users_add(message.from_id)
        db.users_set(message.from_id, 'nickname', message.chat.full_name)

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enterkey', text='FAQ')
async def faq(call: types.CallbackQuery):
    await call.message.edit_text("Как пользоваться ботом:\nДля записи на стирку тебе нужно получить ключ у одного из админов бота, после чего отправить ключ мне. Я тебя зарегестрирую и дам возможность записаться на свободное время. \n\nЧасто задаваемые вопросы:\n*\n*\n\nПосле прочтения просто пришли мне ключ, который тебе передал админ", reply_markup=markups.admins_call_enterkey)
    await call.answer()

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'enterkey', lambda message: message.text != '/admin')
async def status_startup(message: types.Message):
    """Хендлер активируется, только если у пользователя статус 'enterkey'

    Args:
        message (types.Message): message от пользователя
    """
    key = message.text
    if db.keys_get(key, '*')[0] == "удалён":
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
    db.keys_set(key, 'nickname', call.message.chat.full_name)
    await call.message.edit_text(text='Ты успешно авторизовался(-ась)! Теперь тебе доступны все функции Стиралка-бота ;)', reply_markup=markups.user_markup)

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enterkey', text='no')
async def set_key_no(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'key', None)
    await call.message.edit_text(text='Повтори ввод или свяжись с админами:', reply_markup=None)


#####################################################
# Обработка команды /admin и всех админских функций #
#####################################################  
# try:
@dp.message_handler(commands=['admin'])
async def admin_command(message: types.Message):
    # bot.edit_message_reply_markup(message_id=message.from_id, reply_markup=None)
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

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'room', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'name', text="cancel")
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
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    list_number = 0
    list_number_key = 0
    if 3*(list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(list_number+1)
    else:
        page_max = len(db.keys_get_all())
    await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.keys_next_markup(answer[list_number][1])) #+ 
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_key", list_number_key)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="next")
async def list_next(call: types.CallbackQuery):
    answer = list_return()
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    list_number += 1
    list_number_key += 3
    if 3*(list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(list_number+1)
    else:
        page_max = len(db.keys_get_all())
    if (list_number >= len(answer)-1):
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.keys_back_markup(answer[list_number][1]))
    else:
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.keys_back_next_markup(answer[list_number][1])) #+ "Ключи: {page_max}/{ + str(len(answer[1]))
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_key", list_number_key)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="back")
async def list_next(call: types.CallbackQuery):
    answer = list_return()
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    list_number -= 1
    list_number_key -= 3
    if 3*(list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(list_number+1)
    else:
        page_max = len(db.keys_get_all())
    if (list_number < 1):
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.keys_next_markup(answer[list_number][1]))
    else:
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.keys_back_next_markup(answer[list_number][1])) #+ "Ключи: {page_max}/{ + str(len(answer[1]))
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_key", list_number_key)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', lambda call: re.findall(r'_key', call.data) == ["_key"])
async def first_key(call: types.CallbackQuery):
    
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    db.users_set(call.message.chat.id, 'status', 'first_key')
    answer = functions.list_edit(list_number_key)[1]
    key = functions.list_edit(list_number_key)[0]
    db.users_set(call.message.chat.id, 'saved_info', key)
    list_number_count = list_number_key
    await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
    db.users_set(call.message.chat.id, "list_number_key", list_number_key)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="second_key")
async def second_key(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    try:
        db.users_set(call.message.chat.id, 'status', 'second_key')
        answer = functions.list_edit(list_number_key+1)[1]
        key = functions.list_edit(list_number_key+1)[0]
        db.users_set(call.message.chat.id, 'saved_info', key)
        await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
        list_number_count = list_number_key + 1
        db.users_set(call.message.chat.id, "list_number_key", list_number_key)
        db.users_set(call.message.chat.id, "list_number_count", list_number_count)
        await call.answer()
    except:
        db.users_set(call.message.chat.id, 'status', 'keys_list')
        await call.answer("Второго ключа на этой странице нет!", show_alert=True)
        await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text="third_key")
async def third_key(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    try:
        db.users_set(call.message.chat.id, 'status', 'third_key')
        answer = functions.list_edit(list_number_key+2)[1]
        key = functions.list_edit(list_number_key+2)[0]
        db.users_set(call.message.chat.id, 'saved_info', key)
        await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
        list_number_count = list_number_key + 2        
        db.users_set(call.message.chat.id, "list_number_key", list_number_key)
        db.users_set(call.message.chat.id, "list_number_count", list_number_count)
        await call.answer()
    except:
        db.users_set(call.message.chat.id, 'status', 'keys_list')
        await call.answer("Третьего ключа на этой странице нет!", show_alert=True)
        await call.answer()


@dp.callback_query_handler(text="edit_name")
async def edit_name(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    if list_number_count == 0:
        db.users_set(call.message.chat.id, 'status', 'first_keys_name')
    elif list_number_count == 1:
        db.users_set(call.message.chat.id, 'status', 'second_keys_name')
    elif list_number_count == 2:
        db.users_set(call.message.chat.id, 'status', 'third_key_keys_name')
    await call.message.edit_text(f'Введите новое имя: ', reply_markup=markups.cancel_markup)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'first_keys_name' or db.users_get(message.from_id, "status")[0] == "second_keys_name" or db.users_get(message.from_id, "status")[0] == "third_keys_name")
async def edit_name(message: types.Message):
    key = db.users_get(message.from_id, "saved_info")[0]
    list_number_key = db.users_get(message.from_id, "list_number_key")[0]
    db.keys_set(key, "name", message.text)
    nums = {
        "first": 0,
        "second": 1,
        "third": 2,
    }
    num_w = db.users_get(message.from_id, 'status')[0].split("_", 1)[0]
    num = nums[num_w]
    answer = functions.list_edit(list_number_key+num)[1]
    await message.answer(answer, parse_mode='HTML', reply_markup=markups.edit_list)
    db.users_set(message.from_id, "status", f"{num_w}_key")

@dp.callback_query_handler(text="edit_room")
async def edit_name(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    if list_number_count == 0:
        db.users_set(call.message.chat.id, 'status', 'first_keys_room')
    elif list_number_count == 1:
        db.users_set(call.message.chat.id, 'status', 'second_keys_romm')
    elif list_number_count == 2:
        db.users_set(call.message.chat.id, 'status', 'third_key_keys_room')
    await call.message.edit_text(f'Введите новую комнату: ', reply_markup=markups.cancel_markup)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.callback_query_handler(text="edit_key")
async def edit_name(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    if list_number_count == 0:
        db.users_set(call.message.chat.id, 'status', 'first_keys_key')
    elif list_number_count == 1:
        db.users_set(call.message.chat.id, 'status', 'second_keys_key')
    elif list_number_count == 2:
        db.users_set(call.message.chat.id, 'status', 'third_key_keys_key')
    await call.message.edit_text(f'Введите новый ключ: ', reply_markup=markups.cancel_markup)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.callback_query_handler(text="edit_date")
async def edit_name(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    if list_number_count == 0:
        db.users_set(call.message.chat.id, 'status', 'first_keys_date')
    elif list_number_count == 1:
        db.users_set(call.message.chat.id, 'status', 'second_keys_date')
    elif list_number_count == 2:
        db.users_set(call.message.chat.id, 'status', 'second_key_keys_date')
    await call.message.edit_text(f'Введите новое время окончание ключа: ', reply_markup=markups.cancel_markup)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'first_keys_name' or db.users_get(call.message.chat.id, 'status')[0] == 'first_keys_room' or db.users_get(call.message.chat.id, 'status')[0] == 'first_keys_key' or db.users_get(call.message.chat.id, 'status')[0] == 'first_keys_date', text='cancel')
async def admin_console(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    db.users_set(call.message.chat.id, 'status', 'first_key')
    answer = functions.list_edit(list_number_key)[1]
    list_number_count = list_number_key
    await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
    db.users_set(call.message.chat.id, "list_number_key", list_number_key)
    db.users_set(call.message.chat.id, "list_number_count", list_number_count)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'second_keys_name' or db.users_get(call.message.chat.id, 'status')[0] == 'second_keys_room' or db.users_get(call.message.chat.id, 'status')[0] == 'second_keys_key' or db.users_get(call.message.chat.id, 'status')[0] == 'second_keys_date', text='cancel')
async def admin_console(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    try:
        db.users_set(call.message.chat.id, 'status', 'second_key')
        answer = functions.list_edit(list_number_key+1)[1]
        await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
        list_number_count = list_number_key + 1
        db.users_set(call.message.chat.id, "list_number_key", list_number_key)
        db.users_set(call.message.chat.id, "list_number_count", list_number_count)
        await call.answer()
    except:
        db.users_set(call.message.chat.id, 'status', 'keys_list')
        await call.answer("Второго ключа на этой странице нет!", show_alert=True)
        await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'third_keys_name' or db.users_get(call.message.chat.id, 'status')[0] == 'third_keys_room' or db.users_get(call.message.chat.id, 'status')[0] == 'third_keys_key' or db.users_get(call.message.chat.id, 'status')[0] == 'third_keys_date', text='cancel')
async def admin_console(call: types.CallbackQuery):
    list_number_count = db.users_get(call.message.chat.id, "list_number_count")[0]
    list_number_key = db.users_get(call.message.chat.id, "list_number_key")[0]
    try:
        db.users_set(call.message.chat.id, 'status', 'third_key')
        answer = functions.list_edit(list_number_key+2)[1]
        await call.message.edit_text(f"{answer}", parse_mode='HTML', reply_markup=markups.edit_list)
        list_number_count = list_number_key + 2
        db.users_set(call.message.chat.id, "list_number_key", list_number_key)
        db.users_set(call.message.chat.id, "list_number_count", list_number_count)
        await call.answer()
    except:
        db.users_set(call.message.chat.id, 'status', 'keys_list')
        await call.answer("Третьего ключа на этой странице нет!", show_alert=True)
        await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'admin', lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'first_key' or db.users_get(call.message.chat.id, 'status')[0] == 'second_key' or db.users_get(call.message.chat.id, 'status')[0] == 'third_key', text='cancel')
async def admin_console(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'keys_list')
    answer = list_return()
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    if 3*(list_number+1) <= len(db.keys_get_all()):
        page_max = 3*(list_number+1)
    else:
        page_max = len(db.keys_get_all())
    if (list_number <= 0):
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_next_markup)
    elif (list_number >= len(answer)-1):
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_back_markup) #+ "Ключи: {page_max}/{ + str(len(answer[1]))
    else:
        await call.message.edit_text(text=f'{answer[list_number][0]}Ключи: {page_max}/{len(db.keys_get_all())}', parse_mode="HTML", reply_markup=markups.list_back_next_markup)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'keys_list', text='go_back')
async def admin_console(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    await call.message.edit_text("Что прикажешь делать дальше?", reply_markup=markups.admin_markup)
    await call.answer()
# except:
#     bot.send_message(admin[0], "Ошибка в панели админа")

########################################################
# Обработка пользовательского функционала (наконец-то) #
######################################################## 

###### Вывод профиля ######
@dp.callback_query_handler(text='profile')
async def profile(call: types.CallbackQuery):
    key = db.users_get(call.message.chat.id, 'key')[0]
    name = db.keys_get(key, 'name')[0]
    room = db.keys_get(key, 'room')[0]
    expires = db.keys_get(key, 'expires')[0]
    remaining = db.users_get(call.message.chat.id, 'remaining')[0]
    delta_time = timedelta(days=2)
    try:
        first_sign = datetime.strptime(db.users_get(call.message.chat.id, 'first_sign')[0], '%Y-%m-%d %H:%M:%S.%f')
        times = first_sign + delta_time
        time_left = times - datetime.now()
        times = times.strftime('%d %b, %H:%M')
        try:
            await call.message.edit_text(f'<b>Осталось стирок:</b> {remaining}\n<b>Новые появятся:</b> {times}\n<b>(осталось </b>{time_left.days} {"дней" if time_left.days > 4 else "день" if time_left.days == 1 else "дня"} {time_left.seconds//3600} {"часа" if time_left.seconds//3600 > 4 else "час" if time_left.seconds//3600 == 1 else "часов"} {(time_left.seconds//60)%60} {"минут" if (time_left.seconds//60)%60 > 4 else "минута" if (time_left.seconds//60)%60 == 1 else "минуты"})\n\n<b>Твой ключ:</b> <tg-spoiler>{key}</tg-spoiler>\n<b>На имя:</b> {name}\n<b>Твоя комната:</b> {room}\n<b>Твой ключ истекает:</b> {expires}\n<b>Статус ключа:</b> {"Действующий" if db.keys_get(key, "expiration_status")[0] else "Истёк"}', parse_mode="HTML", reply_markup=markups.user_markup)
            await call.answer()
        except:
            await call.answer()
    except:
        try:
            await call.message.edit_text(f'<b>Осталось стирок:</b> {remaining}\n<b>Ты еще ни разу не записывался(-ась)</b>\n\n<b>Твой ключ:</b> <tg-spoiler>{key}</tg-spoiler>\n<b>На имя:</b> {name}\n<b>Твоя комната:</b> {room}\n<b>Твой ключ истекает:</b> {expires}\n<b>Статус ключа:</b> {"Действующий" if db.keys_get(key, "expiration_status")[0] else "Истёк"}', parse_mode="HTML", reply_markup=markups.user_markup)
            await call.answer()
        except:
            await call.answer()

###### Смена ключа ######
@dp.callback_query_handler(text='newkey')
async def new_key(call: types.CallbackQuery):
    try:
        await call.message.edit_text("Пришли мне новый ключ: ", reply_markup=markups.cancel_markup)
        db.users_set(call.message.chat.id, 'status', 'enternewkey')
        await call.answer()
    except:
        await call.answer()

@dp.message_handler(lambda message: db.users_get(message.from_id, 'status')[0] == 'enternewkey')
async def status_startup(message: types.Message):
    key = message.text
    old_key = db.users_get(message.from_id, 'key')[0]
    if db.keys_get(key, '*')[0] == 'удалён':
        await message.answer('Такого ключа не существует :(\nПовторите ввод:', reply_markup=markups.cancel_markup)
    elif db.keys_get(key, 'status')[0] != 'not_signed':
        await message.answer('Этот ключ уже используется :(\nПовторите ввод:', reply_markup=markups.cancel_markup)
    elif db.keys_get(key, 'expiration_status')[0] == 'expired':
        await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:', reply_markup=markups.cancel_markup)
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
    db.keys_set(key, 'nickname', call.message.chat.full_name)
    await call.message.edit_text(text='Ты успешно сменил(-а) ключ! Теперь тебе снова доступны все функции Стиралка-бота ;)', reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'enternewkey', text='no')
async def set_key_no(call: types.CallbackQuery):
    old_key = db.users_get(call.message.chat.id, 'key')[0]
    db.users_set(call.message.chat.id, 'key', old_key)    
    db.users_set(call.message.chat.id, 'saved_info', None)
    try:
        await call.message.edit_text(text='Повтори ввод или свяжись с админами:', reply_markup=markups.cancel_markup)
        await call.answer()
    except:
        await call.answer()
    

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'user', text='cancel')
async def cancel(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed') 
    await call.message.edit_text('Окей, вернул в меню. Что прикажешь делать дальше?', reply_markup=markups.user_markup)
    await call.answer()

###### Мои записи ######
@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'user', text='my_sign')
async def my_sign(call: types.CallbackQuery):
    message = db.get_sign_user_id("datetime_start", call.message.chat.id)
    try:
        if len(message) == 2:
            await call.message.edit_text(f"Ваши записи:\n{datetime.strftime(datetime.strptime(message[0], '%Y-%m-%d %H:%M:%S'), '%d %b, %H:%M, %A')}\n{datetime.strftime(datetime.strptime(message[1], '%Y-%m-%d %H:%M:%S'), '%d %b, %H:%M, %A')}", reply_markup=markups.user_markup)
        elif len(message) == 1:
            await call.message.edit_text(f"Ваша запись:\n{datetime.strftime(datetime.strptime(message[0], '%Y-%m-%d %H:%M:%S'), '%d %b, %H:%M, %A')}\n", reply_markup=markups.user_markup)
        else:
            await call.message.edit_text(f"У тебя нет записей на эти две недели, скорее записывайся, пока всё не забрали!", reply_markup=markups.user_markup)
    except:
        await call.answer()
    await call.answer()

###### Связь с разработчиками ######

@dp.callback_query_handler(text='callback')
async def callback_user(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'callback')
    try:
        await call.message.edit_text("Связь с разработчиками.\nПросто пришли одно сообщение боту с отзывом, предложением или отчём об ошибке\nЕсли возникли ошибки - опиши проблему,  если можешь - пришли скриншот. Разработчики постараются как можно быстрее просмотреть обращение.\nСсылки на разработчиков для личной связи: ", reply_markup=markups.developers)
        await call.answer()
    except:
        await call.answer()
    
@dp.message_handler(lambda message: db.users_get(message.chat.id, 'status')[0] == 'callback', content_types=['text', 'photo'])
async def list_next(message: types.Message):
    date_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if len(message.photo) != 0:
        await message.answer("Обращение или отзыв принято, админы или разработчики свяжутся с вами. Спасибо, что прикрепил фото", reply_markup=markups.user_markup)
        await bot.send_photo(admin[0], caption=f"Пользователь {message.chat.id} - {message.chat.mention} в {date_time}\nоставил отзыв/предложение или репорт об ошибке: \n\'{message.caption}\'\nТак же он прикрепил фото", photo=message.photo[-1].file_id)
    else:
        await message.answer("Обращение или отзыв принято, админы или разработчики свяжутся с вами", reply_markup=markups.user_markup)
        await bot.send_message(admin[0], f"Пользователь {message.chat.id} - {message.chat.mention} в {date_time}\nоставил отзыв/предложение или репорт об ошибке: \n{message.text}")
    
###### Админы ######
@dp.callback_query_handler(text='admins')
async def admins(call: types.CallbackQuery):
    try:
        await call.message.edit_text("Ссылки на админов для выдачи ключей: ", reply_markup=markups.admins_call_markup)
        await call.answer()
    except:
        await call.answer()

###### Запись на стирку ######
@dp.callback_query_handler(text='sign')
async def sign_up(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    db.users_set(call.message.chat.id, 'status', 'sign_list')
    list_number = 0
    await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text="next")
async def list_next(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number += 3
    if list_number >= 12:
        list_number = 12
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    else:
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text="back")
async def list_next(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number -= 3
    if list_number <= 0:
        list_number = 0
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    else:
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'access')[0] == 'user', text='go_back')
async def list_back(call: types.CallbackQuery):
    db.users_set(call.message.chat.id, 'status', 'signed')
    await call.message.edit_text("Что прикажешь делать дальше?", reply_markup=markups.user_markup)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='first_day')
async def list_first_day(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = list_number 
    await call.message.edit_text(f"{functions.daylist(list_number_time)}", parse_mode="HTML", reply_markup=markups.list_time_return)
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_time", list_number_time)
    await call.answer()
    
@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='second_day')
async def list_second_day(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = list_number + 1
    await call.message.edit_text(f"{functions.daylist(list_number_time)}", parse_mode="HTML", reply_markup=markups.list_time_return)
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_time", list_number_time)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='third_day')
async def list_third_day(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = db.users_get(call.message.chat.id, "list_number")[0]
    list_number_time = list_number + 2
    await call.message.edit_text(f"{functions.daylist(list_number_time)}", parse_mode="HTML", reply_markup=markups.list_time_return)
    db.users_set(call.message.chat.id, "list_number", list_number)
    db.users_set(call.message.chat.id, "list_number_time", list_number_time)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='return')
async def list_return_day(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    db.users_set(call.message.chat.id, 'status', 'sign_list')
    if list_number <= 0:
        list_number = 0
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    elif list_number >= 12:
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    else:
        await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='7-9')
async def one_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(0, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
        
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='9:3-11:3')
async def two_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(1, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='12-14')
async def three_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(2, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='14:3-16:3')
async def four_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(3, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='17-19')
async def five_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(4, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='19:3-21:3')
async def six_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(5, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()

@dp.callback_query_handler(lambda call: db.users_get(call.message.chat.id, 'status')[0] == 'sign_list', text='21:45-23:45')
async def seven_time(call: types.CallbackQuery):
    list_number = db.users_get(call.message.chat.id, "list_number")[0]
    status = functions.sign_up(6, call.message.chat.id)
    if status == "успешно":
        if list_number <= 0:
            list_number = 0
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        elif list_number >= 12:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        else:
            await call.message.edit_text(f'{functions.daylist(list_number)}\n{functions.daylist(list_number+1)}\n{functions.daylist(list_number+2)}\n', parse_mode="HTML", reply_markup=markups.back_next_markup(functions.daylist_for_buttons(list_number), functions.daylist_for_buttons(list_number+1), functions.daylist_for_buttons(list_number+2)))
        await call.answer("Запись успешна", show_alert=True)
    elif status == "время":
        await call.answer('Время занято', show_alert=True)
    elif status == "лимит":
        await call.answer("Вы исчерпали лимит записей", show_alert=True)
    db.users_set(call.message.chat.id, "list_number", list_number)
    await call.answer()



@dp.message_handler(content_types=['sticker'])
async def sticker(message: types.Message):
    await bot.send_message(admin[0], f'Пользователь {message.chat.full_name} отправил стикер, а именно')
    await bot.send_sticker(admin[0], sticker=message.sticker.file_id)
    await message.answer('Хорошо, спасибо за стикер, но зачем он мне?', reply_markup=markups.user_markup)

@dp.message_handler(content_types='text')  
async def other(message: types.Message):
    await bot.send_message(admin[0], f'Пользователь {message.chat.full_name} ввёл хуйню, а именно\n({message.text})')
    await message.answer("Я для кого кнопки делал? Куда ты жмаешь?", reply_markup=markups.user_markup)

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

async def update_remaining():
    result = db.users_get_all()
    for i in range(len(result)):
        user_id = result[i]['user_id'][0]
        try:
            first_sign = datetime.strptime(result[i]['first_sign'][0], "%Y-%m-%d %H:%M:%S.%f")
        except:
            continue
        date_now = datetime.now()
        if date_now >= first_sign + timedelta(days=2): #перед редлизом изменить на 2 недели!!!
            db.users_set(user_id, 'first_sign', None)
            db.users_set(user_id, 'remaining', '2')
            try:
                await bot.send_message(user_id, f'У тебя обновился лимит записей! Скорее записывайся на стирку :)', reply_markup=markups.user_markup)
            except Exception:
                pass

async def scheduler():
    aioschedule.every(1).days.at('11:00').do(everyday_expiration)
    aioschedule.every(1).days.at('01:00').do(make_days)
    aioschedule.every(1).days.at('07:00').do(make_days)
    aioschedule.every(30).minutes.do(update_remaining)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)

async def on_startup(_):
    asyncio.create_task(scheduler())
    await functions.update_expiration_status()
    await functions.make_days()
    await update_remaining()
    await make_days()

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=False, on_startup=on_startup)