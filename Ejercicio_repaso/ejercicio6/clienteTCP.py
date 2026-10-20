import socket


def pedir_turno(apodo):
    direccion_servidor = ('127.0.0.1', 5000)
    try:
        cliente = socket.create_connection(direccion_servidor)
        mensaje = f"TURNO>{apodo}\n"
        print(f"Enviando: {mensaje.strip()}")
        cliente.sendall(mensaje.encode('utf-8'))

        respuesta = cliente.recv(1024).decode('utf-8')
        print(f"El servidor respondió: {respuesta.strip()}")
    except Exception as e:
        print(f"Error de conexión TCP: {e}")
    finally:
        cliente.close()


if __name__ == "__main__":
    # Puedes cambiar el apodo para probar con distintos nombres
    pedir_turno("Estudiante1")