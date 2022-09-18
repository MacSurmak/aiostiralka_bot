from genericpath import isfile
import config
import logging
from aiogram import Bot, Dispatcher, executor, types
import os
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
import funcs
import aioschedule
import asyncio

bot = Bot(token=config.token)
dp = Dispatcher(bot)
logging.basicConfig(level=logging.INFO)

@dp.message_handler(commands="time")
async def cmd_test1(message: types.Message):
    tm = funcs.curtime()
    await message.answer(tm)

async def send_info():
    info = funcs.curtime()
    await bot.send_message(391102946, info)

async def scheduler():
    aioschedule.every().hour.do(send_info)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)

async def on_startup(_):
    asyncio.create_task(scheduler())

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True, on_startup=on_startup)