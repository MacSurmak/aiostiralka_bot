from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

btnKeygen = KeyboardButton('Сгенерировать ключ')
btnKeys = KeyboardButton('Список ключей')
btnExit = KeyboardButton('Выход')
btnSign = KeyboardButton('Записаться на стирку')
btnProfile = KeyboardButton('Мой профиль')
btnYes = KeyboardButton('Да')
btnNo = KeyboardButton('Нет')
btnNewkey = KeyboardButton('Сменить ключ')
btnCancel = KeyboardButton('Отмена')
btnNext = KeyboardButton('Далее')
btnBack = KeyboardButton('Назад')
btnOk = KeyboardButton('Выбрать')

user_main = ReplyKeyboardMarkup(resize_keyboard=True)
user_main.add(btnSign, btnProfile, btnNewkey)

admin_main = ReplyKeyboardMarkup(resize_keyboard=True)
admin_main.add(btnKeygen, btnKeys, btnExit)

yesno = ReplyKeyboardMarkup(resize_keyboard=True)
yesno.add(btnYes, btnNo)

cancel = ReplyKeyboardMarkup(resize_keyboard=True)
cancel.add(btnCancel)

nextback = ReplyKeyboardMarkup(resize_keyboard=True)
nextback.add(btnBack, btnOk, btnNext)
