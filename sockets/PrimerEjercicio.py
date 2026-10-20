import re

mi_ip = "10.50.29.56"
mi_puerto = 5000

print(f"{mi_ip}:{mi_puerto}")

def es_puerto_valido(puerto):
    return (puerto > 0) & (puerto < 65535)

result = es_puerto_valido(mi_puerto)
print(result)

texto = "Ana>luis: nos vemos a las 3"
texto_dividio = re.split(f"[>:]", texto)
print(texto_dividio)





