import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('10.50.29.75', 8080))
server_socket.listen(1)

print("Servidor encendido. Esperando conexiones...")

# BUCLE EXTERNO: Mantiene al servidor vivo para siempre, aceptando cliente tras cliente.
while True:
    print("\nEsperando conexión de un nuevo cliente... (BLOQUEADO EN ACCEPT)")

    # El servidor se bloquea aquí hasta que el cliente actual se vaya y entre el siguiente
    conexion, direccion = server_socket.accept()
    print(f"¡Cliente conectado desde {direccion}!\n")

    # BUCLE INTERNO: Mantiene la comunicación con el cliente actual
    while True:
        try:
            # El servidor se bloquea aquí esperando los textos del cliente actual
            datos = conexion.recv(1024)

            if not datos:
                print("\nEl cliente cerró la conexión.")
                break

            print(f"-> Mensaje recibido: {datos.decode('utf-8')}")

        except ConnectionResetError:
            # Esto evita que el servidor crashee si cierras el cliente a la fuerza (con la X)
            print("\nEl cliente se desconectó de forma abrupta.")
            break

    # Cerramos la conexión del cliente que se fue,
    # y el ciclo externo vuelve a iniciar el accept() para el Cliente 2
    conexion.close()

    # El socket del servidor nunca se cierra porque el ciclo while True externo es infinito.