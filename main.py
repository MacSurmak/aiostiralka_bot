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
    if bool(db.users_get(message.from_id, '*')):        
        status = db.users_get(message.from_id, 'status')[0]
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
        db.users_set(message.from_id, 'access', 'admin')
        db.users_set(message.from_id, 'status', 'signed')
        await message.answer('Активирован профиль администратора ;)', reply_markup=nav.admin_main)

@dp.message_handler()
async def logic(message: types.Message):
    """функция обработки любого сообщения от пользователя

    Args:
        message (types.Message): message от пользователя
    """

    status = db.users_get(message.from_id, 'status')[0]
    access = db.users_get(message.from_id, 'access')[0]
    key = db.users_get(message.from_id, 'key')[0]


    if access == 'admin':
        
        if message.text == 'Сгенерировать ключ':
            db.users_set(message.from_id, 'status', 'waiting for room')
            await message.answer('Введите номер комнаты')
        elif message.text == 'Список ключей':
            result = db.keys_get('*', 'key, name, room, status, expires, expiration_status')
            for i in range(len(result)):
                words = {'signed': 'привязан', 'not_signed': 'не привязан'}
                expires = result[i][4]
                key_status = {'expired': 'истёк', 'new': f'истекает {expires}'}
                answer = f'{result[i][0]}\nНа имя: {result[i][1]}\nИз комнаты: {result[i][2]}\nСтатус: {words[result[i][3]]}, {key_status[result[i][5]]}'
                await message.answer(answer)
        elif message.text == 'Выход':
            db.users_set(message.from_id, 'access', 'user')
            db.users_set(message.from_id, 'status', 'signed')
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
                db.users_set(message.from_id, 'status', 'waiting for name')
                await message.answer('Введите фамилию и имя владельца ключа')

        if status == 'waiting for name':
            name = message.text
            vars.name = name
            db.users_set(message.from_id, 'status', 'signed')
            key = keygen.generate(message.from_id)
            await message.answer(f'Создан новый ключ для пользователя {vars.name} из комнаты {vars.room}')
            await message.answer(key)


    elif access == 'user':

        # if db.get_key_expiration_status(key) == 'expired' and status != 'enterkey':
        #     await message.answer('Срок действия твоего ключа истёк! Свяжись с администратором или пришли мне новый ключ:')
        #     db.set_status(message.from_id, 'enterkey')
        #     status = ''

        if status == 'enterkey':
            vars.key = message.text
            if not len(db.keys_get(vars.key, '*')):
                await message.answer('Такого ключа не существует :(\nПовторите ввод:')
            elif db.keys_get(vars.key, 'status')[0] != 'not_signed':
                await message.answer('Этот ключ уже используется :(\nПовторите ввод:')
            elif db.keys_get(vars.key, 'expiration_status')[0] == 'expired':
                await message.answer('Срок действия этого ключа истёк :(\nПовторите ввод:')
            else:
                name = db.keys_get(vars.key, 'name')[0]
                room = db.keys_get(vars.key, 'room')[0]
                await message.answer(f'Ключ на имя {name}, комната {room}. Привязать?', reply_markup=nav.yesno)
                db.users_set(message.from_id, 'status', 'yesno_wait')

        if status == 'yesno_wait':
            if message.text == 'Да':
                db.users_set(message.from_id, 'nickname', message.from_user.username)
                db.users_set(message.from_id, 'key', vars.key)
                db.keys_set(vars.key, 'status', 'signed')
                await message.answer('Ты успешно авторизовался(-ась)! Теперь тебе доступны все функции Стиралка-бота ;)', reply_markup=nav.user_main)
                db.users_set(message.from_id, 'status', 'signed')
            if message.text == 'Нет':
                await message.answer('Тогда обратись к администратору или введи другой ключ:')
                db.users_set(message.from_id, 'status', 'enterkey')                

        if status == 'signed':
            if message.text == 'Записаться на стирку':
                await message.answer('Скоро можно будет записываться')
            elif message.text == 'Мой профиль':
                key = db.users_get(message.from_id, 'key')[0]
                name = db.keys_get(key, 'name')[0]
                room = db.keys_get(key, 'room')[0]
                expires = db.keys_get(key, 'expires')[0]
                await message.answer(f'Твой ключ: {key}\nНа имя: {name}\nТвоя комната: {room}\nТвой ключ истекает: {expires}')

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