import random 
import string

longitud = int(input("Longitud de la contraseña: "))
caracteres = string.ascii_letters + string.digits + string.punctuation
contraseña = '' .join (random.choice(caracteres) for _ in range(longitud))
print("Tu contraseña es:", contraseña)