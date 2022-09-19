from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

btnKeygen = KeyboardButton('Сгенерировать ключ')
btnKeys = KeyboardButton('Список ключей')
btnExit = KeyboardButton('Выход')

admin_main = ReplyKeyboardMarkup(resize_keyboard=True)
admin_main.add(btnKeygen, btnKeys, btnExit)


btnSign = KeyboardButton('Записаться на стирку')
btnProfile = KeyboardButton('Мой профиль')
btnYes = KeyboardButton('Да')
btnNo = KeyboardButton('Нет')

user_main = ReplyKeyboardMarkup(resize_keyboard=True)
user_main.add(btnSign, btnProfile)

yesno = ReplyKeyboardMarkup(resize_keyboard=True)
yesno.add(btnYes, btnNo)