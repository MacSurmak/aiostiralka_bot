import logging
from aiogram import Bot, Dispatcher, executor, types
import markups as nav
import keygen
from database import Database
from config import token, admin
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from keygen import vars


logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
dp = Dispatcher(bot)

db = Database('database.db')

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    if db.user_exists(message.from_id):        
        status = db.get_status(message.from_id)
        if status == 'enterkey':
            await message.answer('Снова привет! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        else:
            await message.answer('Ты уже привязал(-а) ключ! Все функции Стиралка-бота доступны ;)')
    else:
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        db.add_user(message.from_id)

@dp.message_handler(commands=['admin'])
async def start(message: types.Message):
    if not message.from_id in admin:
        await message.answer('Можешь считать себя крутым хацкером, но у тебя нет прав для использования этой команды :(')
    else:
        db.set_access(message.from_id, 'admin')
        db.set_status(message.from_id, 'signed')
        await message.answer('Активирован профиль администратора ;)', reply_markup=nav.admin_main)

@dp.message_handler()
async def logic(message: types.Message):

    status = db.get_status(message.from_id)
    access = db.get_access(message.from_id)

    if access == 'admin':
        
        if message.text == 'Сгенерировать ключ':
            db.set_status(message.from_id, 'waiting for room')
            await message.answer('Введите номер комнаты')
        elif message.text == 'Список ключей':
            pass
        elif message.text == 'Выход':
            db.set_access(message.from_id, 'user')
            db.set_status(message.from_id, 'signed')
            await message.answer('Ты снова простой смертный ;(', reply_markup=nav.user_main)

        if status == 'waiting for room':
            room = message.text
            try:
                room = int(room)
            except ValueError:
                await message.answer('Некорректно указан номер комнаты!')
            if (room < 200 or room >= 500) and room != 1221:
                await message.answer('Эта комната не принадлежит геофаку!')
            else:
                vars.room = room
                db.set_status(message.from_id, 'waiting for name')
                await message.answer('Введите фамилию и имя владельца ключа')

        if status == 'waiting for name':
            name = message.text
            vars.name = name
            db.set_status(message.from_id, 'signed')
            key = keygen.generate(message.from_id)
            await message.answer(f'Создан новый ключ для пользователя {vars.name} из комнаты {vars.room}')
            await message.answer(key)


    elif access == 'user':

        if status == 'enterkey':
            key = message.text
            uid = message.from_id
            nick = message.from_user.username
            if not db.key_exists(key):
                await message.answer('Такого ключа не существует :(\nПовторите ввод:')
            elif not db.key_not_used(key):
                await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
            else:
                db.set_nickname(uid, nick)
                db.set_key(uid, key)
                db.set_key_status(key, 'signed')
                await message.answer('Вы успешно авторизовались! Теперь вам доступны все функции Стиралка-бота ;)', reply_markup=nav.user_main)
                db.set_status(uid, 'signed')

        if status == 'signed':
            uid = message.from_id
            if message.text == 'Записаться на стирку':
                await message.answer('Скоро можно будет записываться')
            elif message.text == 'Мой профиль':
                key = db.get_key(uid)
                nick = db.get_nickname(uid)
                await message.answer(f'Твой ник: {nick}\nТвой ключ: {key}')
            

    

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)