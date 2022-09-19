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
import aioschedule
import asyncio


logging.basicConfig(level=logging.INFO)
bot = Bot(token=token)
dp = Dispatcher(bot)

db = Database('database.db')

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    """ответ на хендлер start 

    Args:
        message (types.Message): message от пользователя
    """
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
    """функция обработки любого сообщения от пользователя

    Args:
        message (types.Message): message от пользователя
    """

    status = db.get_status(message.from_id)
    access = db.get_access(message.from_id)
    key = db.get_user_key(message.from_id)


    if access == 'admin':
        
        if message.text == 'Сгенерировать ключ':
            db.set_status(message.from_id, 'waiting for room')
            await message.answer('Введите номер комнаты')
        elif message.text == 'Список ключей':
            result = db.get_key_list()
            for i in range(len(result)):
                words = {'signed': 'привязан', 'not_signed': 'не привязан'}
                expires = result[i][4]
                key_status = {'expired': 'истёк', 'new': f'истекает {expires}'}
                answer = f'{result[i][0]}\nНа имя: {result[i][1]}\nИз комнаты: {result[i][2]}\nСтатус: {words[result[i][3]]}, {key_status[result[i][5]]}'
                await message.answer(answer)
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

        # if db.get_key_expiration_status(key) == 'expired' and status != 'enterkey':
        #     await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
        #     db.set_status(message.from_id, 'enterkey')
        #     status = ''

        if status == 'enterkey':
            key = message.text
            uid = message.from_id
            nick = message.from_user.username
            if not db.key_exists(key):
                await message.answer('Такого ключа не существует :(\nПовторите ввод:')
            elif not db.key_not_used(key):
                await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
            elif db.get_key_expiration_status(key) == 'expired':
                await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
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
                nick = db.get_nickname(uid)
                name = db.get_name(key)
                key = db.get_key(uid)
                room = db.get_room(key)
                expires = db.get_key_expires(key)
                await message.answer(f'Твоё имя по ключу: {name}\nТвоя комната: {room}\nТвой ключ: {key}\nТвой ключ истекает: {expires}')

async def scheduler():
    aioschedule.every(1).days.at('00:00').do(keygen.update_expiration_status)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)

async def on_startup(_):
    asyncio.create_task(scheduler())
    await keygen.update_expiration_status()

if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True, on_startup=on_startup)