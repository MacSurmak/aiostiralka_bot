import aioschedule
import asyncio
import datetime
# from datetime import datetime
import asyncfuncs
import functions
from database import Database
import datetime

db = Database('database.db')

times = [
    datetime.time(7, 0),
    datetime.time(9, 30),
    datetime.time(12, 0),
    datetime.time(14, 30),
    datetime.time(17, 0),
    datetime.time(19, 30),
    datetime.time(21, 45)
]

weekdays = {
    1: 'понедельник',
    2: 'вторник',
    3: 'среда',
    4: 'четверг',
    5: 'пятница',
    6: 'суббота',
    7: 'воскресенье'
}

async def make_days():
    today = datetime.datetime.today()
    if today.time().hour > 7:
        today = datetime.datetime(today.year, today.month, today.day, 0, 0)
        delta = datetime.timedelta(days=1)
        today = today + delta
    else:
        today = datetime.datetime(today.year, today.month, today.day, 0, 0)
    num = len(db.times_get_all('*', today))
    needed_rows = 98 - num
    needed_days = int(needed_rows / 7)

    for day in range(needed_days, 0, -1):    
        day_shift = 14 - day
        delta = datetime.timedelta(days = day_shift)    
        out_day = today + delta
        weekday = weekdays[out_day.isoweekday()]
        for i in times:
            delta_time = datetime.timedelta(hours=i.hour, minutes=i.minute)
            time = out_day + delta_time
            delta_time_end = datetime.timedelta(hours=2)
            time_end = time + delta_time_end
            db.add_times_start(time)
            db.times_set(time, 'datetime_end', time_end)
            db.times_set(time, 'weekday', weekday)