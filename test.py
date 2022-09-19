import numpy

names = ["Danil", "Sychev"]

class vars:
    room = "1221",
    name = "Danil Sychev"

names = str(vars.name).split(' ')
random_integer_array = numpy.random.random_integers(0, 9, 6)
print(random_integer_array)
key2 = str(vars.room) + str(names[0]).lower() + str(names[1]).lower() + ''.join(str(x) for x in random_integer_array)
print(key2)