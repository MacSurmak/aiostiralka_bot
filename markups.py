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
btnOne = InlineKeyboardButton("1 день", callback_data='first_day')
btnTwo = InlineKeyboardButton("2 день", callback_data='second_day')
btnThree = InlineKeyboardButton("3 день", callback_data='third_day')
btnOne_time = InlineKeyboardButton("07:00 - 09:00", callback_data='7-9')
btnTwo_time = InlineKeyboardButton("09:30 - 11:30", callback_data='9:3-11:3')
btnThree_time = InlineKeyboardButton("12:00 - 14:00", callback_data='12-14')
btnFour_time = InlineKeyboardButton("14:30 - 16:30", callback_data='14:3-16:3')
btnFive_time = InlineKeyboardButton("17:00 - 19:00", callback_data='17-19')
btnSix_time = InlineKeyboardButton("19:30 - 21:30", callback_data='19:3-21:3')
btnSeven_time = InlineKeyboardButton("21:45 - 23:45", callback_data='21:45-23:45')
btnReturn_to_list_date = InlineKeyboardButton("Назад к выбору дат", callback_data='return')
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
admins_call_markup = InlineKeyboardMarkup(row_width=1).add(btnAdmin_Makar, btnAdmin_Kseniy, btnExit)
cancel_markup = InlineKeyboardMarkup(row_width=1).add(btnCancel)
list_back_next_markup = InlineKeyboardMarkup(row_width=2).add(btnBack, btnNext).row(btnOne, btnTwo, btnThree).row(btnExit)
list_next_markup = InlineKeyboardMarkup(row_width=1).add(btnNext).row(btnOne, btnTwo, btnThree).row(btnExit)
list_back_markup = InlineKeyboardMarkup(row_width=1).add(btnBack).row(btnOne, btnTwo, btnThree).row(btnExit)
list_time_return = InlineKeyboardMarkup(row_width=2).add(btnOne_time, btnTwo_time, btnThree_time, btnFour_time ,btnFive_time, btnSix_time, btnSeven_time).row(btnReturn_to_list_date)
yesno_markup = InlineKeyboardMarkup(row_width=2).add(btnYes, btnNo)

def next_markup(date_1, date_2, date_3):
    btnOne = InlineKeyboardButton(f"{date_1}", callback_data='first_day')
    btnTwo = InlineKeyboardButton(f"{date_2}", callback_data='second_day')
    btnThree = InlineKeyboardButton(f"{date_3}", callback_data='third_day')
    return InlineKeyboardMarkup(row_width=1).add(btnNext).row(btnOne, btnTwo, btnThree).row(btnExit)

def back_next_markup(date_1, date_2, date_3):
    btnOne = InlineKeyboardButton(f"{date_1}", callback_data='first_day')
    btnTwo = InlineKeyboardButton(f"{date_2}", callback_data='second_day')
    btnThree = InlineKeyboardButton(f"{date_3}", callback_data='third_day')
    return InlineKeyboardMarkup(row_width=2).add(btnBack, btnNext).row(btnOne, btnTwo, btnThree).row(btnExit)

def back_markup(date_1, date_2, date_3):
    btnOne = InlineKeyboardButton(f"{date_1}", callback_data='first_day')
    btnTwo = InlineKeyboardButton(f"{date_2}", callback_data='second_day')
    btnThree = InlineKeyboardButton(f"{date_3}", callback_data='third_day')
    return InlineKeyboardMarkup(row_width=1).add(btnBack).row(btnOne, btnTwo, btnThree).row(btnExit)