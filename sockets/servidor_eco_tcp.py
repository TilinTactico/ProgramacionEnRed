#!/usr/bin/env python3
# ============================================================
import socket

def armar_eco(mensaje, contador):
 return f"ECO {contador}> " + mensaje

PUERTO = 5050
servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind(("0.0.0.0", PUERTO))
servidor.listen(1)
print("Servidor eco escuchando en el puerto", PUERTO, "...")

conexion, direccion = servidor.accept()
print("Cliente conectado desde", direccion)
contador = 1
while True:
    datos = conexion.recv(1024)
    if not datos:
        break
    mensaje = datos.decode("utf-8")
    print("Me llego:", mensaje)
    eco = armar_eco(mensaje, contador)
    conexion.send(eco.encode("utf-8"))
    contador += 1
conexion.close()
servidor.close()
print("Servidor eco terminado.")
