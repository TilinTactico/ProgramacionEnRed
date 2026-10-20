import socket


def consultar_total():
    direccion_servidor = ('127.0.0.1', 5001)
    cliente = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cliente.settimeout(3)

    try:
        mensaje = "CUANTOS"
        print(f"Consultando por UDP: {mensaje}")
        cliente.sendto(mensaje.encode('utf-8'), direccion_servidor)

        datos, _ = cliente.recvfrom(1024)
        print(f"El servidor respondió: {datos.decode('utf-8').strip()}")
    except socket.timeout:
        print("Error: El servidor UDP tardó más de 3 segundos.")
    except Exception as e:
        print(f"Error UDP: {e}")
    finally:
        cliente.close()


if __name__ == "__main__":
    consultar_total()