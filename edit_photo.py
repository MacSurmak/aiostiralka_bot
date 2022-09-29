import enum
from turtle import width
from PIL import Image, ImageDraw, ImageFont
import random
import os

def add_text(puth, photo_name):
    if os.path.isfile("import_photo/save1.png"):
                os.remove("import_photo/save1.png")
    im = Image.open(puth + "/" + photo_name)    #Открытие файла

    width = im.width    #Ширина
    height = im.height  #Высота

    min_side = min(width, height)
    text_size = int(min_side/6)

    print(str(width) + " "+ str(height))    #Вывод в консоль

    x_shift = random.uniform(0.05, 0.35) * width
    y_shift = random.uniform(0.5, 0.7) * height

    draw_text = ImageDraw.Draw(im)  #Открытие фото в редакторе
    draw_text.text((x_shift, y_shift),   
    "пиздец",
    stroke_width=5,
    stroke_fill=('#ffffff'),
    fill=('#1C0606'),
    font=ImageFont.truetype('BitterPro-ExtraBold.ttf',
    size=text_size)) #Размещение текста по центру внизу

    im.save(puth + "/save1.png", format="png")  #Сохранение фотографии
    im.close()  #Закрытие файла
    return