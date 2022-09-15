import logging
from aiogram import Bot, Dispatcher, executor, types
import markups as nav
import keygen
from database import Database
from config import token, admin
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.contrib.fsm_storage.memory import MemoryStorage


logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
dp = Dispatcher(bot)

db = Database('database.db')

# class Status(StatesGroup):
#     waiting_for_key = State()

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    if db.user_exists(message.from_id):        
        status = db.get_status(message.from_id)
        if status == 'enterkey':
            await message.answer('Снова привет! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        else:
            await message.answer('Вы уже привязали ключ! Все функции Стиралка-бота доступны ;)')
    else:
        await message.answer('Привет, это тестовая версия Стиралка-бота! Для начала работы необходимо авторизоваться с выданным тебе ключом. Пришли мне его скорее :)')
        db.add_user(message.from_id)

@dp.message_handler(commands=['keygen'])
async def start(message: types.Message):
    if not message.from_id in admin:
        await message.answer('Можешь считать себя крутым хацкером, но у тебя нет прав для использования этой команды :(')
    else:
        key = keygen.generate(message.from_id)
        await message.answer('Создан новый ключ!')
        await message.answer(key)

@dp.message_handler()
async def get_key(message: types.Message):
    status = db.get_status(message.from_id)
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
            await message.answer('Вы успешно авторизовались! Теперь вам доступны все функции Стиралка-бота ;)', reply_markup=nav.mainMenu)
            db.set_status(uid, 'signed')

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)