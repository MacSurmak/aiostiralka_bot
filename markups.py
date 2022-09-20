from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, \
    InlineKeyboardMarkup, InlineKeyboardButton

btnKeygen = InlineKeyboardButton('Сгенерировать ключ', callback_data='keygen')
btnKeys = InlineKeyboardButton('Список ключей', callback_data='keys')
btnExit = InlineKeyboardButton('Выход', callback_data='exit')
btnSign = InlineKeyboardButton('Записаться на стирку', callback_data='sign')
btnProfile = InlineKeyboardButton('Мой профиль', callback_data='profile')
btnYes = InlineKeyboardButton('Да', callback_data='yes')
btnNo = InlineKeyboardButton('Нет', callback_data='no')
btnNewkey = InlineKeyboardButton('Сменить ключ', callback_data='newkey')
btnCancel = InlineKeyboardButton('Отмена', callback_data='cancel')
btnNext = InlineKeyboardButton('Далее', callback_data='next')
btnBack = InlineKeyboardButton('Назад', callback_data='back')
btnOk = InlineKeyboardButton('Выбрать', callback_data='ok')

# user_main = ReplyKeyboardMarkup(resize_keyboard=True)
# user_main.add(btnSign, btnProfile, btnNewkey)

# admin_main = ReplyKeyboardMarkup(resize_keyboard=True)
# admin_main.add(btnKeygen, btnKeys, btnExit)

# yesno = ReplyKeyboardMarkup(resize_keyboard=True)
# yesno.add(btnYes, btnNo)

# cancel = ReplyKeyboardMarkup(resize_keyboard=True)
# cancel.add(btnCancel)

# nextback = ReplyKeyboardMarkup(resize_keyboard=True)
# nextback.add(btnBack, btnOk, btnNext)
admin_markup = InlineKeyboardMarkup(row_width=2).add(btnKeygen).row(btnKeys, btnExit)