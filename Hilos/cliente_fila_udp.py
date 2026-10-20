import socket


def main():
    ip_servidor = "192.168.12.1"
    puerto = 5001

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
        cliente.settimeout(3)

        try:
            mensaje = "CUANTOS\n"
            cliente.sendto(mensaje.encode("utf-8"), (ip_servidor, puerto))

            datos, _ = cliente.recvfrom(1024)
            print(f"Servidor UDP responde: {datos.decode('utf-8').strip()}")

        except TimeoutError:
            print("Error: El servidor tardó demasiado en responder o el datagrama se perdió.")


if __name__ == "__main__":
    main()