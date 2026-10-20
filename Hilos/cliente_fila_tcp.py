import socket

def main():
    ip_servidor = "192.168.12.1"
    puerto = 5000

    with socket.create_connection((ip_servidor, puerto)) as conexion:
        mensaje = "TURNO>TilinTactico\n"
        conexion.sendall(mensaje.encode("utf-8"))

        respuesta = conexion.recv(1024).decode("utf-8").strip()
        print(f"Servidor TCP responde: {respuesta}")

if __name__ == "__main__":
    main()