import random

nombre = input("¿Como te llamas? ")
estado = random.choice(["feliz 😄" , "triste 😢" , "enojado 😡" , "relajado 😌" , "cansado 😪" , "serio 😐" , "enfermo 🤒" , "asustado 😨" , "con frio 🥶" , "enamorado 😍"])
print(f"Hola{nombre}, tu estado de animo hoy es: {estado}")