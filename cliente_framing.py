#!/usr/bin/env python3
import socket
cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
cliente.connect(("localhost", 5061))
cliente.send("primer mensaje\nsegundo mensaje\nTercerMensaje\n".encode("utf-8"))
cliente.close()
