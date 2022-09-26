from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, \
    InlineKeyboardMarkup, InlineKeyboardButton

btnKeygen = InlineKeyboardButton('Сгенерировать ключ', callback_data='keygen')
btnKeys = InlineKeyboardButton('Список ключей', callback_data='keys')
btnExitInUser = InlineKeyboardButton('Выход', callback_data='exit')
btnExit = InlineKeyboardButton("Выход", callback_data='go_back')
btnSign = InlineKeyboardButton('Записаться на стирку', callback_data='sign')
btnProfile = InlineKeyboardButton('Мой профиль', callback_data='profile')
btnYes = InlineKeyboardButton('Да', callback_data='yes')
btnNo = InlineKeyboardButton('Нет', callback_data='no')
btnNewkey = InlineKeyboardButton('Сменить ключ', callback_data='newkey')
btnCancel = InlineKeyboardButton('Отмена', callback_data='cancel')
btnNext = InlineKeyboardButton('Далее >>', callback_data='next')
btnBack = InlineKeyboardButton('<< Назад', callback_data='back')
btnOk = InlineKeyboardButton('Выбрать', callback_data='ok')
btnCallBack = InlineKeyboardButton("Отзывы и предложения", callback_data='callback')
btnAdmins = InlineKeyboardButton("Связь с админами", callback_data="admins")
btnAdmin_Makar = InlineKeyboardButton("Макар Сурков", url="https://t.me/MacSurmak")
btnAdmin_Kseniy = InlineKeyboardButton("Ксения Мартыненко", url="https://t.me/xsyushaaa")
btnCancelClassic = KeyboardButton('Отмена')

# user_main = ReplyKeyboardMarkup(resize_keyboard=True)
# user_main.add(btnSign, btnProfile, btnNewkey)

# admin_main = ReplyKeyboardMarkup(resize_keyboard=True)
# admin_main.add(btnKeygen, btnKeys, btnExit)

# yesno = ReplyKeyboardMarkup(resize_keyboard=True)
# yesno.add(btnYes, btnNo)

cancel = ReplyKeyboardMarkup(resize_keyboard=True)
cancel.add(btnCancelClassic)

# nextback = ReplyKeyboardMarkup(resize_keyboard=True)
# nextback.add(btnBack, btnOk, btnNext)
admin_markup = InlineKeyboardMarkup(row_width=2).add(btnKeygen).row(btnKeys, btnExitInUser)
user_markup = InlineKeyboardMarkup(row_width=1).add(btnSign).row(btnProfile, btnNewkey).row(btnCallBack).row(btnAdmins)
admins_call_markup = InlineKeyboardMarkup(row_width=1).add(btnAdmin_Makar, btnAdmin_Kseniy)
cancel_markup = InlineKeyboardMarkup(row_width=1).add(btnCancel)
list_back_next_markup = InlineKeyboardMarkup(row_width=2).add(btnBack, btnNext).row(btnExit)
list_next_markup = InlineKeyboardMarkup(row_width=2).add(btnNext).row(btnExit)
list_back_markup = InlineKeyboardMarkup(row_width=2).add(btnBack).row(btnExit)
yesno_markup = InlineKeyboardMarkup(row_width=2).add(btnYes, btnNo)