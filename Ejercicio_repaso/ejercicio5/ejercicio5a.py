import socket


def cliente_tcp_robusto():
    direccion_servidor = ('127.0.0.1', 5000)
    mensajes = ["hola", "redes", "adios"]

    # Manejo de errores de conexión inicial
    try:
        cliente = socket.create_connection(direccion_servidor)
    except socket.gaierror:
        print("Error: No se pudo resolver la IP del servidor.")
        return
    except ConnectionRefusedError:
        print("Error: El servidor está apagado o no acepta conexiones.")
        return

    # Manejo de errores durante la conversación
    try:
        for msg in mensajes:
            print(f"Enviando: {msg}")
            cliente.sendall((msg + '\n').encode('utf-8'))

            respuesta = cliente.recv(1024).decode('utf-8')
            if not respuesta:
                print("El servidor cerró la conexión sin responder.")
                break
            print(f"Respuesta del servidor: {respuesta.strip()}")

    except ConnectionResetError:
        print("Error: El servidor se desconectó abruptamente a media conversación.")
    finally:
        print("Cerrando la conexión local.")
        cliente.close()


if __name__ == "__main__":
    cliente_tcp_robusto()